# -*- coding: utf-8 -*-
"""钩 ImageList_Draw 抓 UI 图标绘制(命令菜单/状态窗的图标索引+坐标)。
   ImageList_Draw(HIMAGELIST himl, int i, HDC hdc, int x, int y, UINT fStyle)
   用户打开命令菜单时, 每个图标的 i/x/y 被记录 -> 得到菜单布局。
   用法: python frida_ui.py  (后台, 日志 ui_trace.log)
"""
import os, time, frida
LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ui_trace.log')
JS = r"""
var c = Process.getModuleByName('COMCTL32.dll');
var f = c.getExportByName('ImageList_Draw');
Interceptor.attach(f, {
  onEnter: function(a){
    // stdcall: [esp+4]=himl [esp+8]=i [esp+c]=hdc [esp+10]=x [esp+14]=y [esp+18]=fStyle
    var sp = this.context.esp;
    send({ himl: sp.add(4).readU32()>>>0, i: sp.add(8).readU32()|0,
           x: sp.add(0x10).readS32(), y: sp.add(0x14).readS32(),
           style: sp.add(0x18).readU32()>>>0 });
  }
});
send({tag:'ready'});
"""
def on_msg(m,d,fh):
    p=m.get('payload',{}) if isinstance(m,dict) else {}
    if m.get('type')=='error': line='[JS-ERR] '+m.get('description','')
    elif p.get('tag')=='ready': line='[ready] 钩 ImageList_Draw。请在游戏里选单位、打开命令菜单。'
    else: line=f"ImageList_Draw himl=0x{p['himl']:x} icon={p['i']} @({p['x']},{p['y']}) style=0x{p['style']:x}"
    print(line); fh.write(line+'\n'); fh.flush()
def main():
    fh=open(LOG,'w',encoding='utf-8'); dev=frida.get_local_device(); sess=None
    while sess is None:
        pids=sorted([p.pid for p in dev.enumerate_processes() if p.name.lower()=='ekd5.exe'],reverse=True)
        for pp in pids:
            try: sess=dev.attach(pp); fh.write(f'[attached] {pp}\n'); fh.flush(); break
            except Exception: continue
        if sess is None: time.sleep(2)
    scr=sess.create_script(JS); scr.on('message',lambda m,d:on_msg(m,d,fh)); scr.load()
    while True:
        time.sleep(3)
        try:
            if sess.is_detached: break
        except Exception: break
if __name__=='__main__': main()
