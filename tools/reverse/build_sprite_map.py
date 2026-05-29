# -*- coding: utf-8 -*-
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
    off=va-tstart; seq=list(md.disasm(code[off:off+48],va))
    add=None; const=None; andmask=None; cond=False
    for ins in seq:
        op=ins.op_str
        if ins.mnemonic=='add' and op.startswith('edx,'): add=int(op.split(',')[1],16)
        if ins.mnemonic=='and' and op.startswith('edx,'): andmask=int(op.split(',')[1],16)&0xff; cond=True
        if ins.mnemonic=='mov' and 'byte ptr [ebp - 8],' in op:
            v=op.split(',')[1].strip()
            if v!='dl':
                try: const=int(v,16)
                except: pass
        if ins.mnemonic=='jmp': break
    return {'add':add,'const':const,'mask':andmask,'cond':cond}
handlers=[parse_handler(va) for va in jt]

def K_of(unitId, force):
    case=ct[unitId] if unitId<len(ct) else NJ-1
    h=handlers[case] if case<len(handlers) else {'add':None,'const':None,'mask':None,'cond':False}
    tier=force%3
    if h['const'] is not None: K=h['const']
    elif h['add'] is not None and h['cond']: K=h['add'] + (h['mask'] if tier!=0 else 0)
    elif h['add'] is not None: K=tier + h['add']
    else: K=0xff
    if K==0xff: K=forceTable[force] if force<53 else 0x45
    return K,case
def sprite_of(K):
    if K<34: return {'type':'兵种三色','sprites':[K*3,K*3+1,K*3+2]}
    else: return {'type':'专属单图','sprites':[K+68]}

D=json.load(open(ROOT+r'\data\data.json',encoding='utf-8'))
out=[]
for u in D['units']:
    K,case=K_of(u['id'],u['force'])
    sp=sprite_of(K)
    out.append({'id':u['id'],'name':u['name'],'force':u['force'],'force_name':u['force_name'],
                'case':case,'K':K,'sprite_type':sp['type'],'sprites':sp['sprites']})
json.dump({'note':'sprite=K<34?K*3+阵营色(0/1/2):K+68 ; K=具名case表 否则兵种表forceTable[force]',
           'forceTable':forceTable,'units':out},
          open(ROOT+r'\data\battle_sprite_map.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)

# 兵种 -> sprite (generic, no char override)
print('=== 兵种(force) -> 战斗 sprite (杂兵; 三色取阵营) ===')
forces=D['forces']
for f in forces:
    K=forceTable[f['id']]
    sp=sprite_of(K)
    ss='/'.join(map(str,sp['sprites']))
    print(f"  {f['id']:2d} {f['name']:<8} K={K:2d} -> {ss}")
print(f"\n已存 data/battle_sprite_map.json ({len(out)} 武将)")
# spot-check a few named heroes
print('\n抽查:')
for nm in ['曹操','关羽','张飞','赵云','诸葛亮','吕布','貂蝉','马超','孙策','袁绍','董卓','华雄']:
    for r in out:
        if r['name']==nm: print(f"  {nm}: case{r['case']} K={r['K']} {r['sprite_type']} -> {r['sprites']}"); break
