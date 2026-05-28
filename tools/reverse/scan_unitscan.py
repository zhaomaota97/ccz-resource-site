# -*- coding: utf-8 -*-
"""全 .text 扫描"遍历单位数组"的函数：统计每个函数里 imul r,r,0x48 (按 idx 取单位记录)
   的次数 + 是否引用 0x4a1b68 + 是否有循环回边。命中多且在循环里的 = AI 扫描/打分候选。"""
import os, struct
from capstone import *
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
EXE = os.path.join(ROOT, '..', 'caocaozhuan', 'CCZ-master', 'Ekd5.exe')
d = open(EXE, 'rb').read()
pe = struct.unpack('<I', d[0x3c:0x40])[0]; optsize = struct.unpack('<H', d[pe+20:pe+22])[0]; opt = pe+24
imgbase = struct.unpack('<I', d[opt+28:opt+32])[0]; nsec = struct.unpack('<H', d[pe+6:pe+8])[0]; so = opt+optsize
secs = []
for i in range(nsec):
    o = so+i*40
    secs.append((d[o:o+8].rstrip(b'\0').decode('latin1','replace'),
        struct.unpack('<I',d[o+12:o+16])[0], struct.unpack('<I',d[o+8:o+12])[0],
        struct.unpack('<I',d[o+20:o+24])[0], struct.unpack('<I',d[o+16:o+20])[0]))
tn,tva,tvs,trp,trs = next(s for s in secs if s[0]=='.text')
code = d[trp:trp+trs]; tstart = imgbase+tva
md = Cs(CS_ARCH_X86, CS_MODE_32); md.detail = True

# 线性反汇编全 .text，按 prologue(55 8B EC) 切函数
funcs = {}   # fstart -> dict(imul48, arr, backedge, addrs)
cur = tstart
insns = list(md.disasm(code, tstart))
# 预扫 prologue 起点
prologues = set()
for i in range(len(code)-2):
    if code[i]==0x55 and code[i+1]==0x8B and code[i+2]==0xEC:
        prologues.add(tstart+i)
def fstart_of(va):
    # 最近的 <= va 的 prologue
    import bisect
    arr = fstart_of.sorted
    j = bisect.bisect_right(arr, va)-1
    return arr[j] if j>=0 else None
fstart_of.sorted = sorted(prologues)

for ins in insns:
    fs = fstart_of(ins.address)
    if fs is None: continue
    e = funcs.setdefault(fs, {'imul48':0,'arr':0,'back':0})
    if ins.mnemonic=='imul' and ins.op_str.endswith('0x48'):
        e['imul48']+=1
    if '0x4a1b68' in ins.op_str:
        e['arr']+=1
    if ins.mnemonic.startswith('j') and ins.operands and ins.operands[0].type==CS_OP_IMM:
        if (ins.operands[0].imm & 0xffffffff) < ins.address:
            e['back']+=1

cand = [(v['imul48'], k, v) for k,v in funcs.items() if v['imul48']>=2]
cand.sort(reverse=True)
print(f'{"func":>10} imul48 arrRef backEdge')
for n,k,v in cand[:25]:
    print(f'{k:#10x}   {v["imul48"]:>3}   {v["arr"]:>3}    {v["back"]:>3}')
