# -*- coding: utf-8 -*-
"""Frida 动态调试曹操传 AI。用户只管玩游戏，本脚本自动 attach + 记录断点处的
   寄存器/栈参数/调用栈/目标单位记录到日志。

   用法:
     python frida_ai.py probe [pid]      # 探模块基址(可选指定 pid)
     python frida_ai.py trace [pid]      # 挂钩 AI 攻击/决策点, 持续记录到 ai_trace.log
   设计为可后台运行: 自动重试 attach, 游戏在跑就连上。
   地址按基址 0x400000 写; 运行时自动按真实基址重定位。
"""
import sys, os, time, threading, frida

ANCHORS = {
    0x438308: "atkcore",   # 攻击核心(执行/预览一次攻击) 6 参
    0x44e851: "atkexec",   # 攻击执行入口(AI 经此)
    0x43ad1c: "atkorch",   # 攻击演出编排
}
LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ai_trace.log')

JS_TEMPLATE = r"""
var BASE0 = 0x400000;
var mod = Process.findModuleByName('Ekd5.exe');
var slide = mod.base.sub(BASE0);
var UNIT_ARR = mod.base.add(0x4a1b68 - BASE0);
send({tag:'init', base: mod.base.toString(16), size: mod.size, arch: Process.arch});

var ANCHORS = ANCHORS_JSON;

function hexs(p, n){  // 内存 -> hex 字符串
  try { var b=new Uint8Array(Memory.readByteArray(p,n)); var s='';
    for (var i=0;i<b.length;i++){ s+=('0'+b[i].toString(16)).slice(-2); } return s;
  } catch(e){ return null; }
}
// 名册数组快照: 读各单位 HP(+0x1c,u16) / 兵种force(+0x2b) / 一些坐标候选字节
function roster(n){
  var out=[];
  for (var i=0;i<n;i++){
    var rec = UNIT_ARR.add(i*0x48);
    try {
      out.push({i:i, hp:rec.add(0x1c).readU16(), mp:rec.add(0x20).readU8()&0xff,
                force:rec.add(0x2b).readU8()&0xff,
                b: hexs(rec, 0x30)});  // 前0x30字节, 离线找坐标
    } catch(e){ break; }
  }
  return out;
}

var rosterSent = false;
Object.keys(ANCHORS).forEach(function(off){
  var name = ANCHORS[off];
  var addr = mod.base.add(parseInt(off) - BASE0);
  try {
    Interceptor.attach(addr, {
      onEnter: function(args){
        var sp = this.context.esp;
        var ctx = this.context;
        var stack = [];
        for (var i=0;i<8;i++){ try{ stack.push(sp.add(i*4).readU32()>>>0); }catch(e){ stack.push(0);} }
        var bt = [];
        try {
          Thread.backtrace(ctx, Backtracer.FUZZY).slice(0,16).forEach(function(a){
            var rel = a.sub(mod.base);
            if (rel.compare(ptr(mod.size)) < 0) bt.push('0x'+(parseInt(rel.toString(16),16)+BASE0).toString(16));
          });
        } catch(e){}
        // mode = arg3 = [esp+0x0c]
        var mode = stack[3];
        this.is_m8 = (name === 'atkcore' && mode === 8);
        send({tag:'hit', fn:name, off:off, mode:mode,
              ecx: ctx.ecx>>>0, edx: ctx.edx>>>0, eax: ctx.eax>>>0,
              esi: ctx.esi>>>0, edi: ctx.edi>>>0, esp: sp>>>0,
              stack: stack, bt: bt});
        if (this.is_m8){
          // 行动单位记录(ecx, 战斗结构 0x40 字节) + 名册快照(首次)
          send({tag:'m8enter', ecx: ctx.ecx>>>0, actor: hexs(ptr(ctx.ecx>>>0), 0x40),
                arg1: stack[1], arg2: stack[2]});
          if (!rosterSent){ rosterSent = true; send({tag:'roster', units: roster(60)}); }
        }
      },
      onLeave: function(ret){
        if (this.is_m8){
          send({tag:'m8ret', eax: ret.toInt32()>>>0, low: ret.toInt32() & 0xff});
        }
      }
    });
    send({tag:'hooked', fn:name, at: addr.toString(16)});
  } catch(e){
    send({tag:'hookfail', fn:name, err: e.message});
  }
});
"""

import json as _json
def build_js():
    return JS_TEMPLATE.replace('ANCHORS_JSON', _json.dumps({str(k): v for k, v in ANCHORS.items()}))

def log(line, fh=None):
    print(line)
    if fh: fh.write(line+'\n'); fh.flush()

def on_message(msg, data, fh=None):
    if msg.get('type') == 'error':
        log('[JS-ERROR] ' + msg.get('description', str(msg)), fh); return
    p = msg.get('payload', {})
    t = p.get('tag')
    if t == 'init':
        log(f"[init] base=0x{p['base']} size={p['size']} arch={p['arch']}", fh)
    elif t == 'hooked':
        log(f"[hooked] {p['fn']} @ 0x{p['at']}", fh)
    elif t == 'hookfail':
        log(f"[hookfail] {p['fn']}: {p['err']}", fh)
    elif t == 'hit':
        st = ' '.join(f'{x:08x}' for x in p['stack'])
        log(f"\n=== HIT {p['fn']} (off={p['off']}) mode={p.get('mode')} ===", fh)
        log(f"  ecx={p['ecx']:08x} edx={p['edx']:08x} eax={p['eax']:08x} esi={p['esi']:08x} edi={p['edi']:08x} esp={p['esp']:08x}", fh)
        log(f"  stack[esp..+0x1c]: {st}", fh)
        log(f"  backtrace: {' -> '.join(p['bt'])}", fh)
    elif t == 'm8enter':
        log(f"  [M8-选目标] 行动单位 ecx={p['ecx']:08x} arg1={p['arg1']:08x} arg2={p['arg2']:08x}", fh)
        log(f"      actor[0x40]: {p['actor']}", fh)
    elif t == 'm8ret':
        log(f"  [M8-返回] eax={p['eax']:08x} 选中目标(低字节)={p['low']}  ({'无目标' if p['low']==255 else '目标#'+str(p['low'])})", fh)
    elif t == 'roster':
        log("  [名册快照] i: HP MP force", fh)
        for u in p['units']:
            if u['hp'] or u['force']:
                log(f"     #{u['i']:>2}: HP={u['hp']:>4} MP={u['mp']:>3} force={u['force']:>3}  bytes={u['b']}", fh)

def attach_pid(pid):
    dev = frida.get_local_device()
    return dev.attach(pid)

def pick_pid():
    dev = frida.get_local_device()
    cands = [p.pid for p in dev.enumerate_processes() if p.name.lower() == 'ekd5.exe']
    return cands

def cmd_probe(pid=None):
    pids = [pid] if pid else pick_pid()
    for pp in pids:
        ev = threading.Event(); box = {}
        try:
            s = attach_pid(pp)
            scr = s.create_script(build_js())
            scr.on('message', lambda m, d: (box.update(payload=m.get('payload')), ev.set()))
            scr.load()
            ev.wait(4)
            pl = box.get('payload')
            print(f"pid {pp}: {pl}")
            s.detach()
        except Exception as e:
            print(f"pid {pp}: ERROR {type(e).__name__}: {e}")
    sys.stdout.flush(); sys.stderr.flush()
    os._exit(0)

def cmd_trace(pid=None):
    fh = open(LOG, 'w', encoding='utf-8')
    log(f"[harness] 持久守护启动, 等待游戏 ... (log -> {LOG})", fh)
    attached_pids = set()
    seen_dead = set()
    # 持久守护: 进程消失就重连最新进程, 永不退出(后台无 stdin)
    while True:
        # 已 attach 且仍存活的进程集合
        live = {p.pid for p in frida.get_local_device().enumerate_processes() if p.name.lower() == 'ekd5.exe'}
        # 清理已死的记录
        attached_pids &= live
        candidates = [pid] if pid else sorted(live - attached_pids, reverse=True)  # 新进程优先
        for pp in candidates:
            try:
                sess = attach_pid(pp)
            except Exception as e:
                if pp not in seen_dead:
                    log(f"[harness] pid {pp} 跳过: {e}", fh)
                    seen_dead.add(pp)
                continue
            try:
                scr = sess.create_script(build_js())
                scr.on('message', lambda m, d: on_message(m, d, fh))
                scr.load()
                attached_pids.add(pp)
                log(f"[harness] attached pid {pp}, 钩子已挂。请走到【敌方回合】让 AI 出手。", fh)
            except Exception as e:
                log(f"[harness] pid {pp} 脚本注入失败: {e}", fh)
        time.sleep(2)

if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'probe'
    pid = int(sys.argv[2]) if len(sys.argv) > 2 else None
    {'probe': cmd_probe, 'trace': cmd_trace}[cmd](pid)
