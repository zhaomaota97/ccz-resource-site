# -*- coding: utf-8 -*-
"""采集游戏 BitBlt 用到的所有不同源位图(GetDIBits 24bpp) -> bmp_<hbmp>.png。
   菜单背景必在其中某张; 逐张看即可找到并读精确 RGB。
   用法: 启动本脚本后, 在游戏里开着命令菜单并持续晃鼠标 ~12s。
"""
import os, sys, time, threading, frida
OUT=os.path.dirname(os.path.abspath(__file__))
JS=r"""
var g=Process.getModuleByName('GDI32.dll');
var GetCurrentObject=new NativeFunction(g.getExportByName('GetCurrentObject'),'pointer',['pointer','uint']);
var GetObjectA=new NativeFunction(g.getExportByName('GetObjectA'),'int',['pointer','int','pointer']);
var GetDIBits=new NativeFunction(g.getExportByName('GetDIBits'),'int',['pointer','pointer','uint','uint','pointer','pointer','uint']);
var seen={}, count=0;
Interceptor.attach(g.getExportByName('BitBlt'),{
  onEnter:function(){
   try{
    if(count>=16)return;
    var sp=this.context.esp;
    var hdcSrc=ptr(sp.add(4+5*4).readU32()>>>0); if(hdcSrc.isNull())return;
    var hbmp=GetCurrentObject(hdcSrc,7); if(hbmp.isNull())return;
    var key=hbmp.toString(); if(seen[key])return;
    var bm=Memory.alloc(32); if(GetObjectA(hbmp,24,bm)<24)return;
    var w=bm.add(4).readS32(), h=bm.add(8).readS32();
    if(w<16||h<16||w>2000||h>2000)return;
    seen[key]=1; count++;
    var bmi=Memory.alloc(44);
    bmi.writeU32(40); bmi.add(4).writeS32(w); bmi.add(8).writeS32(-h);
    bmi.add(12).writeU16(1); bmi.add(14).writeU16(24); bmi.add(16).writeU32(0);
    var stride=((w*24+31)>>5)<<2; var buf=Memory.alloc(stride*h);
    var r=GetDIBits(hdcSrc,hbmp,0,h,buf,bmi,0);
    if(r<=0)return;
    send({tag:'bmp', hbmp:key, w:w, h:h, stride:stride}, Memory.readByteArray(buf,stride*h));
   }catch(e){ if(count<1){count=1; send({tag:'note', msg:'onEnter错误: '+e.message+' @ '+e.stack}); } }
  }
});
send({tag:'ready'});
"""
def save(p,data,OUT):
    from PIL import Image
    w,h,stride=p['w'],p['h'],p['stride']
    img=Image.new('RGB',(w,h)); px=img.load()
    for y in range(h):
        base=y*stride
        for x in range(w):
            o=base+x*3; px[x,y]=(data[o+2],data[o+1],data[o])
    name=f"bmp_{int(p['hbmp']):x}_{w}x{h}.png"
    img.save(os.path.join(OUT,name)); print('  saved',name)
def main():
    dev=frida.get_local_device()
    pids=sorted([p.pid for p in dev.enumerate_processes() if p.name.lower()=='ekd5.exe'],reverse=True)
    if not pids: print('游戏没开'); return
    # 清旧
    for f in os.listdir(OUT):
        if f.startswith('bmp_'): os.remove(os.path.join(OUT,f))
    sess=dev.attach(pids[0]); n=[0]
    def on_msg(m,data):
        if m.get('type')=='error': print('[JS-ERR]',m.get('description')); return
        p=m.get('payload',{})
        if p.get('tag')=='ready': print('[ready] 采集源位图; 现在请在游戏里开菜单+持续晃鼠标 ~12s'); sys.stdout.flush(); return
        if p.get('tag')=='note': print('  NOTE:',p['msg']); return
        if p.get('tag')=='bmp': n[0]+=1; save(p,data,OUT)
    scr=sess.create_script(JS); scr.on('message',on_msg); scr.load()
    time.sleep(20)
    print(f'采集 {n[0]} 张不同源位图'); sys.stdout.flush(); os._exit(0)
if __name__=='__main__': main()
