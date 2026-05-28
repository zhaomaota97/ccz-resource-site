# -*- coding: utf-8 -*-
"""曹操传 Ekd5.exe AI 逻辑逆向辅助：angr CFG 调用图测绘 + 批量反编译。
   用法:
     python angr_ai.py map 0x43bd2c 0x438308 0x43ad1c 0x4109ef     # 打印这些函数的 callers/callees
     python angr_ai.py callers 0x43bd2c                            # 仅列调用者
     python angr_ai.py decomp 0x43ad1c 0x44e851 ...                # 反编译到 decomp/sub_<addr>.c
   读取兄弟目录 ../caocaozhuan/CCZ-master/Ekd5.exe。"""
import os, sys, time, logging
logging.getLogger('angr').setLevel(logging.ERROR)
logging.getLogger('cle').setLevel(logging.ERROR)
logging.getLogger('pyvex').setLevel(logging.ERROR)
import angr

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
EXE = os.path.join(ROOT, '..', 'caocaozhuan', 'CCZ-master', 'Ekd5.exe')
OUTDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'decomp')
os.makedirs(OUTDIR, exist_ok=True)

_proj = None; _cfg = None
def cfg():
    global _proj, _cfg
    if _cfg is None:
        t = time.time()
        _proj = angr.Project(EXE, auto_load_libs=False)
        _cfg = _proj.analyses.CFGFast(normalize=True, data_references=True)
        print(f'[+] CFG: {len(_cfg.functions)} funcs ({time.time()-t:.1f}s)', file=sys.stderr)
    return _proj, _cfg

def fname(c, a):
    f = c.functions.function(addr=a)
    return f.name if f else hex(a)

def cmd_map(addrs):
    p, c = cfg()
    cg = c.functions.callgraph
    for a in addrs:
        f = c.functions.function(addr=a)
        if not f:
            print(f'\n{hex(a)}: <not a function>'); continue
        callers = sorted(cg.predecessors(a)) if a in cg else []
        callees = sorted(cg.successors(a)) if a in cg else []
        print(f'\n=== {hex(a)} size~{f.size} ===')
        print('  callers:', [hex(x) for x in callers])
        print('  callees:', [hex(x) for x in callees])

def cmd_callers(addrs):
    p, c = cfg(); cg = c.functions.callgraph
    for a in addrs:
        callers = sorted(cg.predecessors(a)) if a in cg else []
        print(f'{hex(a)} callers ({len(callers)}):', [hex(x) for x in callers])

def cmd_decomp(addrs):
    p, c = cfg()
    for a in addrs:
        f = c.functions.function(addr=a)
        if not f:
            print(f'[-] {hex(a)} not a function'); continue
        try:
            dec = p.analyses.Decompiler(f, cfg=c.model)
            txt = dec.codegen.text if dec.codegen else None
        except Exception as e:
            txt = f'// decompile failed: {type(e).__name__}: {e}'
        out = os.path.join(OUTDIR, f'sub_{a:x}.c')
        open(out, 'w', encoding='utf-8').write(txt or '// (empty)')
        print(f'[+] {hex(a)} -> {out} ({len(txt or "")} chars)')

if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'map'
    addrs = [int(x, 16) for x in sys.argv[2:]]
    {'map': cmd_map, 'callers': cmd_callers, 'decomp': cmd_decomp}[cmd](addrs)
