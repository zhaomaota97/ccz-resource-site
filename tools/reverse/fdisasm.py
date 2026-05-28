# -*- coding: utf-8 -*-
"""带注释的函数级反汇编(capstone)。angr 反编译失败(如 SEH)时用它。
   注释: call 目标 / 单位数组 0x4a1b68 引用 / cmp 立即数 / 循环回边。
   用法: python fdisasm.py 0x44ac28 [0x800]   # 起始VA [最大字节]
   读 ../caocaozhuan/CCZ-master/Ekd5.exe。只打印"骨架"(call/cmp/test/jcc/数组引用),全量存 decomp/dis_<addr>.txt。"""
import os, sys, struct
from capstone import *

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
EXE = os.path.join(ROOT, '..', 'caocaozhuan', 'CCZ-master', 'Ekd5.exe')
OUTDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'decomp')
os.makedirs(OUTDIR, exist_ok=True)
UNIT_ARR = 0x4a1b68

d = open(EXE, 'rb').read()
pe = struct.unpack('<I', d[0x3c:0x40])[0]
optsize = struct.unpack('<H', d[pe+20:pe+22])[0]
opt = pe+24
imgbase = struct.unpack('<I', d[opt+28:opt+32])[0]
nsec = struct.unpack('<H', d[pe+6:pe+8])[0]
so = opt+optsize
secs = []
for i in range(nsec):
    o = so+i*40
    secs.append((d[o:o+8].rstrip(b'\0').decode('latin1', 'replace'),
        struct.unpack('<I', d[o+12:o+16])[0], struct.unpack('<I', d[o+8:o+12])[0],
        struct.unpack('<I', d[o+20:o+24])[0], struct.unpack('<I', d[o+16:o+20])[0]))
tn, tva, tvs, trp, trs = next(s for s in secs if s[0] == '.text')
code = d[trp:trp+trs]
tstart = imgbase+tva
md = Cs(CS_ARCH_X86, CS_MODE_32); md.detail = True

def ann(ins):
    a = []
    for op in ins.operands:
        if op.type == CS_OP_IMM:
            v = op.imm & 0xffffffff
            if v == UNIT_ARR: a.append('<单位数组@4a1b68>')
            elif 0x4a0000 <= v <= 0x4c0000: a.append(f'<global {v:#x}>')
        if op.type == CS_OP_MEM and op.mem.disp:
            dp = op.mem.disp & 0xffffffff
            if dp == UNIT_ARR: a.append('<单位数组@4a1b68>')
    if ins.mnemonic == 'call':
        try: a.append(f'-> {hex(int(ins.op_str,16))}')
        except: pass
    return '  '.join(a)

def main():
    start = int(sys.argv[1], 16)
    maxb = int(sys.argv[2], 16) if len(sys.argv) > 2 else 0x800
    off = start - tstart
    buf = code[off:off+maxb]
    full = []; skel = []; addrs = []
    end = None
    for ins in md.disasm(buf, start):
        addrs.append(ins.address)
        line = f'{ins.address:#x}: {ins.mnemonic} {ins.op_str}'
        a = ann(ins)
        if a: line += '   ; '+a
        full.append(line)
        m = ins.mnemonic
        if m in ('call', 'cmp', 'test', 'sub', 'add') or m.startswith('j') or '4a1b68' in line or '单位数组' in line:
            skel.append(line)
        if m == 'ret' and end is None:
            end = ins.address
    # 标循环回边: 跳转目标 < 当前地址 且 在范围内
    out = os.path.join(OUTDIR, f'dis_{start:x}.txt')
    open(out, 'w', encoding='utf-8').write('\n'.join(full))
    print(f'[+] 全量 {len(full)} 条 -> {out}  (首个 ret @ {hex(end) if end else "?"})')
    print('--- 骨架(call/cmp/test/jcc/数组引用) ---')
    for s in skel:
        print(s)

if __name__ == '__main__':
    main()
