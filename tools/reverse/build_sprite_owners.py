# -*- coding: utf-8 -*-
# 生成 sprite编号 -> 归属(兵种/具名武将各转职阶段) 反查表 -> data/sprite_owners.json
import struct, json, io, sys
from capstone import *
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8')
EXE=r'C:\Users\Ning\Desktop\caocaozhuan\CCZ-master\Ekd5.exe'
ROOT=r'C:\Users\Ning\Desktop\ccz-resource-site'
d=open(EXE,'rb').read()
pe=struct.unpack('<I',d[0x3c:0x40])[0]; opt=pe+24
optsize=struct.unpack('<H',d[pe+20:pe+22])[0]; nsec=struct.unpack('<H',d[pe+6:pe+8])[0]
imgbase=struct.unpack('<I',d[opt+28:opt+32])[0]; so=opt+optsize
secs=[]
for i in range(nsec):
    o=so+i*40
    secs.append((struct.unpack('<I',d[o+12:o+16])[0],struct.unpack('<I',d[o+20:o+24])[0],struct.unpack('<I',d[o+16:o+20])[0]))
def va2fo(va):
    for vva,rp,rs in secs:
        if imgbase+vva<=va<imgbase+vva+rs: return rp+(va-imgbase-vva)
tva,trp,trs=secs[0]; code=d[trp:trp+trs]; tstart=imgbase+tva
md=Cs(CS_ARCH_X86,CS_MODE_32)
forceTable=[5,5,5,0,1,2,6,7,8,3,4,5,9,10,11,18,19,20,12,13,14,15,16,17,21,22,23,24,25,26,27,28,29,23,23,23,14,14,14,33,34,32,31,30,23,23,39,35,36,37,38,68,69]
JT=0x406c5d; NJ=(0x406cd9-JT)//4
jt=[struct.unpack('<I',d[va2fo(JT)+i*4:va2fo(JT)+i*4+4])[0] for i in range(NJ)]
CT=0x406cd9; ct=d[va2fo(CT):va2fo(CT)+200]
def parse_handler(va):
    off=va-tstart; add=const=mask=None; cond=False
    for ins in md.disasm(code[off:off+48],va):
        op=ins.op_str
        if ins.mnemonic=='add' and op.startswith('edx,'): add=int(op.split(',')[1],16)
        if ins.mnemonic=='and' and op.startswith('edx,'): mask=int(op.split(',')[1],16)&0xff; cond=True
        if ins.mnemonic=='mov' and 'byte ptr [ebp - 8],' in op:
            v=op.split(',')[1].strip()
            if v!='dl':
                try: const=int(v,16)
                except: pass
        if ins.mnemonic=='jmp': break
    return {'add':add,'const':const,'mask':mask,'cond':cond}
handlers=[parse_handler(va) for va in jt]
DEFAULT_CASE=NJ-1  # case30 -> default 0xff
def K_for(case,force):
    h=handlers[case]; tier=force%3
    if h['const'] is not None: return h['const']
    if h['add'] is not None and h['cond']: return h['add']+(h['mask'] if tier!=0 else 0)
    if h['add'] is not None: return tier+h['add']
    return None  # default
def sprite_list(K):
    return [K*3,K*3+1,K*3+2] if K<34 else [K+68]

D=json.load(open(ROOT+r'\data\data.json',encoding='utf-8'))
forces=['群雄','英雄','霸王','轻步兵','重步兵','近卫兵','弓兵','弩兵','连弩兵','轻骑兵','重骑兵','亲卫队','弓骑兵','弩骑兵','连弩骑兵','轻炮车','重炮车','霹雳车','武术家','拳士','拳圣','贼兵','义贼','豪杰','策士','参谋','军师','风水士','方术士','仙术士','道士','幻术士','妖术士','骑马策士','骑马参谋','骑马军师','舞娘','舞姬','巫女','西凉骑兵','黄巾军','海盗','驯熊师','驯虎师','都督','咒术士','仙人','辎重队','粮草队','木人','土偶','皇帝','百姓']

forces_at = {}   # sprite -> set 兵种名
heroes_at = {}   # sprite -> set "武将(阶段兵种)"
# 1) generic 兵种
for fid in range(53):
    K=forceTable[fid]
    for s in sprite_list(K):
        forces_at.setdefault(s,set()).add(forces[fid])
# 2) named overrides: each unit (id<=173) with a non-default case, over its 3 转职阶
import re
def basename(n): return re.sub(r'\d+$','',n)  # 诸葛亮1 -> 诸葛亮
for u in D['units']:
    uid=u['id']
    if uid>0xad: continue                  # exe: unitId>173 -> 无专属(走兵种)
    case=ct[uid]
    if case>=NJ or case==DEFAULT_CASE: continue
    grp=(u['force']//3)*3
    for tier in range(3):
        K=K_for(case,grp+tier)
        if K is None: continue
        for s in sprite_list(K):
            heroes_at.setdefault(s,set()).add(basename(u['name']))

owners={}
for s in range(151):
    h=sorted(heroes_at.get(s,[])); f=sorted(forces_at.get(s,[]))
    label=''
    if h: label='武将: '+ '、'.join(h)
    elif f:
        c=s%3 if s<102 else None
        label='兵种: '+ '、'.join(f) + ('' if c is None else f' · 配色{c}')
    owners[s]={'label':label,'heroes':h,'forces':f}
json.dump(owners, open(ROOT+r'\data\sprite_owners.json','w',encoding='utf-8'), ensure_ascii=False, indent=0)
print('saved data/sprite_owners.json')
for s in [0,2,15,108,109,110,117,124,125,134,144,102,99]:
    print(f'  {s}: {owners[s]["label"]}')
