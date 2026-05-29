# -*- coding: utf-8 -*-
"""钩 0x41c330 (= return 法术记录[+0x10] = icon字段), 实机读取每个法术真实的图标索引。
   法术记录在内存表 0x4af4c0, 步长 0x46 -> spell_id = (ecx-0x4af4c0)/0x46。
   用户开法术菜单时, 每个法术触发一次 -> 得到实机 spell_id -> icon 映射。
   用法: python frida_icon.py  (后台, 日志 icon_trace.log)
"""
import os, time, frida

LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'icon_trace.log')
JS = r"""
var BASE0 = 0x400000;
var mod = Process.findModuleByName('Ekd5.exe');
var FN = mod.base.add(0x41c330 - BASE0);
var TBL = 0x4af4c0;   // 内存法术表基址(RVA与运行同, base=0x400000)
Interceptor.attach(FN, {
  onEnter: function(){
    var rec = this.context.ecx >>> 0;
    this.rec = rec;
    this.sid = ((rec - TBL) / 0x46) | 0;
    try { this.icon = Memory.readU8(ptr(rec).add(0x10)); } catch(e){ this.icon = -1; }
  },
  onLeave: function(ret){
    send({sid: this.sid, icon: this.icon, ret: (ret.toInt32() & 0xff), rec: this.rec});
  }
});
send({tag:'ready', fn: FN.toString(16)});
"""

def on_msg(m, d, fh):
    p = m.get('payload', {}) if isinstance(m, dict) else {}
    if m.get('type') == 'error':
        line = '[JS-ERR] ' + m.get('description', str(m))
    elif p.get('tag') == 'ready':
        line = f"[ready] 钩 0x41c330 @0x{p['fn']}. 请在游戏里打开法师的【法术】菜单。"
    else:
        sid = p.get('sid');
        valid = (0 <= sid < 60)
        line = f"spell_id={sid:>3} icon字段={p.get('icon'):>3} 返回={p.get('ret'):>3}  -> 资源 小图{100+2*p.get('ret')}/大图{101+2*p.get('ret')}" + ('' if valid else '  (sid越界,忽略)')
    print(line); fh.write(line+'\n'); fh.flush()

def main():
    fh = open(LOG, 'w', encoding='utf-8')
    dev = frida.get_local_device()
    sess = None
    while sess is None:
        pids = sorted([p.pid for p in dev.enumerate_processes() if p.name.lower()=='ekd5.exe'], reverse=True)
        for pp in pids:
            try: sess = dev.attach(pp); print(f'[attached] pid {pp}'); fh.write(f'[attached] pid {pp}\n'); fh.flush(); break
            except Exception: continue
        if sess is None: time.sleep(2)
    scr = sess.create_script(JS)
    scr.on('message', lambda m,d: on_msg(m,d,fh))
    scr.load()
    while True:
        time.sleep(3)
        try:
            if sess.is_detached: break
        except Exception: break

if __name__ == '__main__':
    main()
