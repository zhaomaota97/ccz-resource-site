# -*- coding: utf-8 -*-
import struct
from capstone import *
io = open(1, 'w', encoding='utf-8')
def p(*a): print(*a, file=io)
d = open('CCZ-master/Ekd5.exe','rb').read()
pe = struct.unpack('<I', d[0x3c:0x40])[0]
optsize = struct.unpack('<H', d[pe+20:pe+22])[0]
opt = pe+24
imgbase = struct.unpack('<I', d[opt+28:opt+32])[0]
nsec = struct.unpack('<H', d[pe+6:pe+8])[0]
secs=[]; so=opt+optsize
for i in range(nsec):
    o=so+i*40
    secs.append((d[o:o+8].rstrip(b'\0').decode('latin1','replace'),
        struct.unpack('<I',d[o+12:o+16])[0], struct.unpack('<I',d[o+8:o+12])[0],
        struct.unpack('<I',d[o+20:o+24])[0], struct.unpack('<I',d[o+16:o+20])[0]))
tn,tva,tvs,trp,trs = next(s for s in secs if s[0]=='.text')
code = d[trp:trp+trs]
tstart = imgbase+tva
md = Cs(CS_ARCH_X86, CS_MODE_32)

def xrefs(va):
    pat = struct.pack('<I', va); res=[]; i=0
    while True:
        j = code.find(pat, i)
        if j<0: break
        res.append(j); i=j+1
    return res

def disasm_at(ref_off, back=12, fwd=8):
    """反汇编包含 ref_off 操作数的指令"""
    start = max(0, ref_off-back)
    ref_va = tstart+ref_off
    for ins in md.disasm(code[start:ref_off+fwd], tstart+start):
        if ins.address <= ref_va < ins.address+ins.size:
            return f'@{ins.address:#x}: {ins.mnemonic} {ins.op_str}'
    return None

for label,va in [('攻击力',0x486ae0),('精神力',0x486af0),('防御力',0x486b00),('爆发力',0x486b10),('士气',0x486b20),('DATA.E5',0x48bb60)]:
    refs = xrefs(va)
    p(f'\n{label} ({va:#x}): {len(refs)} 处引用')
    for off in refs[:4]:
        ins = disasm_at(off)
        p(f'  {ins}')
