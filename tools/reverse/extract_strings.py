# -*- coding: utf-8 -*-
"""Ekd5.exe 字符串提取 + 交叉引用，定位关键函数锚点。"""
import struct, re, os
io = open(1, 'w', encoding='utf-8')
def p(*a): print(*a, file=io)

d = open('CCZ-master/Ekd5.exe','rb').read()
pe = struct.unpack('<I', d[0x3c:0x40])[0]
nsec = struct.unpack('<H', d[pe+6:pe+8])[0]
optsize = struct.unpack('<H', d[pe+20:pe+22])[0]
opt = pe+24
imgbase = struct.unpack('<I', d[opt+28:opt+32])[0]
secs=[]; so=opt+optsize
for i in range(nsec):
    o=so+i*40
    name=d[o:o+8].rstrip(b'\0').decode('latin1','replace')
    secs.append((name,
        struct.unpack('<I',d[o+12:o+16])[0],  # vaddr/RVA
        struct.unpack('<I',d[o+8:o+12])[0],    # vsize
        struct.unpack('<I',d[o+20:o+24])[0],   # rawptr
        struct.unpack('<I',d[o+16:o+20])[0]))  # rawsize
def off2va(off):
    for n,va,vs,rp,rs in secs:
        if rp<=off<rp+rs: return imgbase+va+(off-rp)
    return None
def sec(name): return next(s for s in secs if s[0]==name)

# 提取字符串(VA, text) —— 在 .rdata/.data 段
strings=[]  # (va, text, is_cn)
for sn in ['.rdata','.data']:
    n,va,vs,rp,rs = sec(sn)
    blob = d[rp:rp+rs]
    i=0
    while i < len(blob):
        # ascii run
        j=i
        while j<len(blob) and 0x20<=blob[j]<0x7f: j+=1
        if j-i>=4:
            strings.append((imgbase+va+i, blob[i:j].decode('latin1'), False)); i=j; continue
        # gbk run (中文)
        j=i
        while j<len(blob)-1 and 0x81<=blob[j]<=0xfe and 0x40<=blob[j+1]<=0xfe: j+=2
        if j-i>=4:
            try: strings.append((imgbase+va+i, blob[i:j].decode('gbk'), True))
            except: pass
            i=j; continue
        i+=1
p(f'提取字符串 {len(strings)} 条 (ascii+gbk)')

# 保存全部字符串
outdir='ccz-resource-site/tools/reverse'; os.makedirs(outdir,exist_ok=True)
with open(f'{outdir}/strings.txt','w',encoding='utf-8') as f:
    for va,s,cn in strings: f.write(f'{va:#010x}\t{"CN" if cn else "  "}\t{s}\n')
p(f'已保存 -> {outdir}/strings.txt')

# 关键锚点：文件名 + 战斗相关中文
p('\n=== 文件名字符串(数据加载锚点) ===')
for va,s,cn in strings:
    if re.search(r'\.(e5|eex|avi|wav|dat|ini)$', s, re.I) or s in ('Data','Imsg') or '.e5' in s.lower():
        p(f'  {va:#x}: {s!r}')

p('\n=== 中文字符串样本(前30条，看是否含战斗/系统提示) ===')
cn=[x for x in strings if x[2]]
p(f'  中文串共 {len(cn)} 条')
for va,s,_ in cn[:30]: p(f'  {va:#x}: {s!r}')
