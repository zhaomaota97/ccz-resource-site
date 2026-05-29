# -*- coding: utf-8 -*-
"""抓 UI 渲染逻辑(无门控+去重): 记录所有唯一的 CreateSolidBrush(精确色)/CreatePen/
   FillRect(矩形+刷色)/PatBlt, 并钩 ImageList_Draw 确认菜单在渲染。
   用户打开命令菜单 -> 其背景填充/边框操作会作为新出现的唯一项被记录。
   流程: 启动 -> 游戏里反复 开/关命令菜单几次 -> 看 drawtrace.log 找菜单那次操作。
"""
import os, sys, time, frida
LOG=os.path.join(os.path.dirname(os.path.abspath(__file__)),'drawtrace.log')
JS=r"""
var g=Process.getModuleByName('GDI32.dll'), u=Process.getModuleByName('USER32.dll');
var comctl=Process.getModuleByName('COMCTL32.dll');
var GetObjectA=new NativeFunction(g.getExportByName('GetObjectA'),'int',['pointer','int','pointer']);
var _lb=Memory.alloc(16);
function brushColor(hbr){            // 当场查活画刷的颜色
  var n=GetObjectA(ptr(hbr),12,_lb); if(n<12) return null;
  return _lb.add(4).readU32()>>>0;   // LOGBRUSH.lbColor
}
var brushes={}, seen={};
function rgb(c){ c=c>>>0; var r=c&0xff,gg=(c>>8)&0xff,b=(c>>16)&0xff;
  return 'rgb('+r+','+gg+','+b+') #'+('000000'+(r<<16|gg<<8|b).toString(16)).slice(-6); }
function once(k){ if(seen[k])return false; seen[k]=1; return true; }
function H(mod,name,fn){ try{Interceptor.attach(mod.getExportByName(name),fn);}catch(e){send({t:'hf',n:name,e:e.message});} }
H(g,'CreateSolidBrush',{ onEnter:function(){this.c=this.context.esp.add(4).readU32()>>>0;},
  onLeave:function(ret){ brushes[ret.toString()]=this.c; if(once('brush'+this.c)) send({t:'brush',color:rgb(this.c)}); }});
H(g,'CreatePen',{ onEnter:function(){var sp=this.context.esp; var c=sp.add(12).readU32()>>>0;
  if(once('pen'+c+sp.add(8).readU32())) send({t:'pen',width:sp.add(8).readU32()>>>0,color:rgb(c)});}});
H(u,'FillRect',{ onEnter:function(){var sp=this.context.esp;
  var rc=ptr(sp.add(8).readU32()>>>0), hbr=(sp.add(12).readU32()>>>0).toString();
  var L=rc.readS32(),T=rc.add(4).readS32(),R=rc.add(8).readS32(),B=rc.add(12).readS32();
  var w=R-L,h=B-T; if(w<=0||h<=0||w>900||h>900)return;       // 只看窗体级小矩形
  var c=brushColor(hbr);
  var col = c!==null ? rgb(c) : ('刷0x'+hbr+'(查不到)');
  if(once('fill'+L+','+T+','+R+','+B+col)) send({t:'fill',rect:[L,T,R,B],wh:[w,h],color:col});}});
H(g,'PatBlt',{ onEnter:function(){var sp=this.context.esp;
  var x=sp.add(8).readS32(),y=sp.add(12).readS32(),w=sp.add(16).readS32(),h=sp.add(20).readS32();
  if(w<=0||h<=0||w>900||h>900)return;
  if(once('pat'+x+y+w+h)) send({t:'pat',x:x,y:y,w:w,h:h,rop:'0x'+(sp.add(24).readU32()>>>0).toString(16)});}});
H(comctl,'ImageList_Draw',{ onEnter:function(){var sp=this.context.esp;
  send({t:'il', himl:'0x'+(sp.add(4).readU32()>>>0).toString(16), i:sp.add(8).readS32()|0, x:sp.add(0x10).readS32(), y:sp.add(0x14).readS32()});}});
send({t:'ready'});
"""
def main():
    fh=open(LOG,'w',encoding='utf-8')
    def w(s): print(s); fh.write(s+'\n'); fh.flush()
    dev=frida.get_local_device(); sess=None
    while sess is None:
        pids=sorted([p.pid for p in dev.enumerate_processes() if p.name.lower()=='ekd5.exe'],reverse=True)
        for pp in pids:
            try: sess=dev.attach(pp); w('[attached] '+str(pp)); break
            except Exception: continue
        if sess is None: time.sleep(1.5)
    il=[0]
    def on_msg(msg,data):
        if msg.get('type')=='error': w('[JS-ERR] '+msg.get('description','')); return
        p=msg.get('payload',{}); t=p.get('t')
        if t=='ready': w('[ready] 无门控记录唯一绘制操作。请在游戏里开/关命令菜单几次。')
        elif t=='hf': w(f'[hookfail] {p["n"]}: {p["e"]}')
        elif t=='brush': w(f'  [刷] CreateSolidBrush {p["color"]}')
        elif t=='pen': w(f'  [笔] CreatePen w={p["width"]} {p["color"]}')
        elif t=='fill': w(f'  [填] FillRect {p["wh"][0]}x{p["wh"][1]} @{p["rect"][:2]} 色={p["color"]}')
        elif t=='pat': w(f'  [Pat] {p["w"]}x{p["h"]} @({p["x"]},{p["y"]}) rop={p["rop"]}')
        elif t=='il': il[0]+=1
    scr=sess.create_script(JS); scr.on('message',on_msg); scr.load()
    while True:
        time.sleep(4)
        try:
            if sess.is_detached: break
        except Exception: break
if __name__=='__main__': main()
