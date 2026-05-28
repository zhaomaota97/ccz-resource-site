# -*- coding: utf-8 -*-
"""解析 Ekd5.exe 战斗状态机(108状态)，深挖每个状态功能 → data/states.json"""
import struct, bisect, json
from capstone import Cs, CS_ARCH_X86, CS_MODE_32
d = open('CCZ-master/Ekd5.exe','rb').read()
pe = struct.unpack('<I', d[0x3c:0x40])[0]
optsize = struct.unpack('<H', d[pe+20:pe+22])[0]
opt = pe+24; imgbase = struct.unpack('<I', d[opt+28:opt+32])[0]
nsec = struct.unpack('<H', d[pe+6:pe+8])[0]
secs=[]; so=opt+optsize
for i in range(nsec):
    o=so+i*40
    secs.append((d[o:o+8].rstrip(b'\0').decode('latin1','replace'),
        struct.unpack('<I',d[o+12:o+16])[0], struct.unpack('<I',d[o+8:o+12])[0],
        struct.unpack('<I',d[o+20:o+24])[0], struct.unpack('<I',d[o+16:o+20])[0]))
tn,tva,tvs,trp,trs = next(s for s in secs if s[0]=='.text')
code=d[trp:trp+trs]; tstart=imgbase+tva
def voff(va): return va-tstart
md = Cs(CS_ARCH_X86, CS_MODE_32)

starts=[]; i=0
while i<len(code)-2:
    if code[i]==0x55 and code[i+1]==0x8b and code[i+2]==0xec: starts.append(tstart+i)
    i+=1
starts.append(tstart+trs)
def fend(fa):
    j=bisect.bisect_right(starts,fa)
    return starts[j] if j<len(starts) else tstart+trs

# 字符串表
smap={}
for line in open('ccz-resource-site/tools/reverse/strings.txt',encoding='utf-8'):
    pr=line.rstrip('\n').split('\t')
    if len(pr)==3:
        try: smap[int(pr[0],16)]=pr[2]
        except: pass
def is_cn(s): return any('一'<=c<='鿿' for c in s)

# 已知函数 → 功能标注
KNOWN={0x438308:'攻击执行',0x43bc4b:'伤害计算',0x43bc4b:'伤害',0x434f84:'设置当前单位',
 0x4347ff:'自动命令序列',0x45965d:'发命令',0x45778f:'命令',0x459487:'命令',
 0x47fb32:'随机%100',0x47fae7:'随机',0x47fb13:'随机%n',0x410273:'EEX脚本解释',
 0x43c7d6:'状态异常判定',0x438d96:'伤害修正',0x433359:'单位行动序列',0x425af0:'读单位标志'}

def callees(fa):
    seg=code[voff(fa):voff(fend(fa))]; out=[]
    for k in range(len(seg)-5):
        if seg[k]==0xE8:
            rel=struct.unpack('<i',seg[k+1:k+5])[0]
            t=(fa+k+5+rel)&0xffffffff
            if tstart<=t<tstart+trs: out.append(t)
    return out
def strs_of(fa):
    seg=code[voff(fa):voff(fend(fa))]; out=[]
    for k in range(len(seg)-3):
        v=struct.unpack('<I',seg[k:k+4])[0]
        if v in smap and is_cn(smap[v]) and smap[v] not in out: out.append(smap[v])
    return out

def analyze(h):
    cn=list(strs_of(h)); kc=set()
    for c in callees(h):
        if c in KNOWN: kc.add(KNOWN[c])
        for c2 in callees(c)[:40]:        # 深第2层
            if c2 in KNOWN: kc.add(KNOWN[c2])
            for s in strs_of(c):
                if s not in cn: cn.append(s)
    return cn[:8], sorted(kc)

def thunk_target(thunk):
    for ins in md.disasm(code[voff(thunk):voff(thunk)+18], thunk):
        if ins.mnemonic=='call':
            try: return int(ins.op_str,16)
            except: return None
        if ins.mnemonic in ('jmp','ret'): return None
    return None

TBL=0x41112f; o=voff(TBL)
states=[]
for i in range(108):
    thunk=struct.unpack('<I',code[o+i*4:o+i*4+4])[0]
    h=thunk_target(thunk)
    if h is None:
        states.append({"id":i,"handler":None,"strings":[],"calls":[]}); continue
    cn,kc=analyze(h)
    states.append({"id":i,"handler":f'{h:#x}',"strings":cn,"calls":kc})
json.dump(states, open('ccz-resource-site/data/states.json','w',encoding='utf-8'), ensure_ascii=False, indent=0)
named=sum(1 for s in states if s['strings'] or s['calls'])
print(f'108 状态已解析 → data/states.json，其中 {named} 个有功能线索')
for s in states:
    if s['strings'] or s['calls']:
        print(f"  状态{s['id']:3d} {s['handler']}: {' | '.join(s['strings'][:3])} {s['calls']}")
