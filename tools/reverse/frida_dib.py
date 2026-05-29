# -*- coding: utf-8 -*-
"""定论办法: 持久守护, 钩 CreateDIBSection 抓游戏离屏渲染缓冲(整屏虚拟画面)的内存指针,
   捕获后每 5s 把整屏 dump 成 frame_N.png(共若干张)。用户在此期间进战斗+开命令菜单,
   即可从某张 frame 直接读菜单背景的精确 RGB。
   流程: 启动本脚本 -> 重启游戏 -> 进一场战斗 -> 打开命令菜单(保持)。
"""
import os, sys, time, threading, frida
OUT=os.path.dirname(os.path.abspath(__file__))
JS=r"""
var g=Process.getModuleByName('GDI32.dll');
var fn=g.getExportByName('CreateDIBSection');
var gBits=null,gW=0,gH=0,gBpp=0,gPal=[],gTop=false,bestArea=0;
Interceptor.attach(fn,{
  onEnter:function(a){ this.pbmi=a[1]; this.ppv=a[3]; },
  onLeave:function(ret){
    try{
      if(this.pbmi.isNull()||this.ppv.isNull())return;
      var w=this.pbmi.add(4).readS32(), h=this.pbmi.add(8).readS32(), bpp=this.pbmi.add(14).readU16();
      var aw=Math.abs(w), ah=Math.abs(h);
      if(aw<300||ah<200)return;            // 只要整屏级
      var area=aw*ah; if(area<=bestArea)return; bestArea=area;
      gBits=this.ppv.readPointer(); gW=aw; gH=ah; gBpp=bpp; gTop=(h<0);
      gPal=[];
      if(bpp<=8){ var nclr=1<<bpp; var po=this.pbmi.add(40); for(var i=0;i<nclr;i++) gPal.push(po.add(i*4).readU32()>>>0); }
      send({tag:'dib', w:aw, h:ah, bpp:bpp, ptr:gBits.toString(16)});
    }catch(e){ send({tag:'note',msg:'onLeave '+e.message}); }
  }
});
function dump(){
  if(!gBits)return;
  var stride=((gW*gBpp+31)>>5)<<2;
  send({tag:'frame', w:gW, h:gH, bpp:gBpp, stride:stride, topdown:gTop, pal:gPal}, Memory.readByteArray(gBits, stride*gH));
}
recv('dump', function rec(){ dump(); recv('dump',rec); });
send({tag:'ready'});
"""
def save(p,data,idx):
    from PIL import Image
    w,h,bpp,stride,topdown,pal=p['w'],p['h'],p['bpp'],p['stride'],p['topdown'],p.get('pal',[])
    img=Image.new('RGB',(w,h)); px=img.load()
    for y in range(h):
        row=y if topdown else (h-1-y); base=row*stride
        for x in range(w):
            if bpp==8:
                c=pal[data[base+x]] if data[base+x]<len(pal) else 0
                px[x,y]=((c>>16)&0xff,(c>>8)&0xff,c&0xff)
            elif bpp==16:
                v=data[base+x*2]|(data[base+x*2+1]<<8)
                px[x,y]=(((v>>10)&0x1f)<<3,((v>>5)&0x1f)<<3,(v&0x1f)<<3)
            elif bpp==24:
                o=base+x*3; px[x,y]=(data[o+2],data[o+1],data[o])
            elif bpp==32:
                o=base+x*4; px[x,y]=(data[o+2],data[o+1],data[o])
    fn=os.path.join(OUT,f'frame_{idx}.png'); img.save(fn); print('  saved',fn,f'({w}x{h} bpp{bpp})'); sys.stdout.flush()

def main():
    for f in os.listdir(OUT):
        if f.startswith('frame_'): os.remove(os.path.join(OUT,f))
    dev=frida.get_local_device(); sess=None; seen=set()
    print('[harness] 等游戏进程... 现在可以重启游戏'); sys.stdout.flush()
    while sess is None:
        pids=sorted([p.pid for p in dev.enumerate_processes() if p.name.lower()=='ekd5.exe'],reverse=True)
        for pp in pids:
            try: sess=dev.attach(pp); print('[attached]',pp); sys.stdout.flush(); break
            except Exception: continue
        if sess is None: time.sleep(1.5)
    state={'cap':False,'idx':0}
    def on_msg(m,data):
        if m.get('type')=='error': print('[JS-ERR]',m.get('description')); return
        p=m.get('payload',{})
        t=p.get('tag')
        if t=='ready': print('[ready] 钩 CreateDIBSection。进战斗后会自动捕获离屏缓冲。'); sys.stdout.flush()
        elif t=='note': print('  NOTE',p['msg']); sys.stdout.flush()
        elif t=='dib': print(f"[captured] 离屏缓冲 {p['w']}x{p['h']} bpp{p['bpp']} @0x{p['ptr']}  — 现在打开命令菜单!"); sys.stdout.flush(); state['cap']=True
        elif t=='frame': state['idx']+=1; save(p,data,state['idx'])
    scr=sess.create_script(JS); scr.on('message',on_msg); scr.load()
    # 等捕获, 然后每5s dump一次共6次(用户进战斗+开菜单)
    t0=time.time()
    while not state['cap'] and time.time()-t0<120: time.sleep(1)
    if not state['cap']: print('[超时] 没捕获到离屏缓冲(没进战斗?)'); os._exit(0)
    for i in range(6):
        time.sleep(5)
        try: scr.post({'type':'dump'})
        except Exception as e: print('post err',e)
    time.sleep(2); print('[done] dump 完毕, 看 frame_*.png'); sys.stdout.flush(); os._exit(0)
if __name__=='__main__': main()
