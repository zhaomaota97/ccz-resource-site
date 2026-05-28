# -*- coding: utf-8 -*-
import struct, sys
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

start_va = int(sys.argv[1],16) if len(sys.argv)>1 else 0x478b30
end_va   = int(sys.argv[2],16) if len(sys.argv)>2 else 0x478c50
off = start_va - tstart
for ins in md.disasm(code[off:off+(end_va-start_va)], start_va):
    p(f'{ins.address:#010x}: {ins.mnemonic:7s} {ins.op_str}')
