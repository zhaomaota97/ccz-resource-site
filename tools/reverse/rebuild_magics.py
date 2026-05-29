# -*- coding: utf-8 -*-
"""补全法术数据: Data.e5 实际有 68 个法术(0-67), 站点 data.json 只收录了 44。
   重新解析全部 68 条 -> 更新 data/data.json 的 magics, 并重建 data/magic_anim_map.json。
   (68-72 为'空白'占位, 73+为终端, 不收录。)
   动画映射表 @0x4866c0 (EXE): 值<100=MEFF特效, >=100=Mcall(值-100)大型召唤。"""
import json, os, struct

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA_E5 = os.path.join(ROOT, '..', 'caocaozhuan', 'CCZ-master-decompressed', 'Data.e5')
EXE = os.path.join(ROOT, '..', 'caocaozhuan', 'CCZ-master', 'Ekd5.exe')
DJSON = os.path.join(ROOT, 'data', 'data.json')
ANIM_OUT = os.path.join(ROOT, 'data', 'magic_anim_map.json')

MAGIC_OFFSET = 0x5FC7; MAGIC_LEN = 0x46; MAGIC_COUNT = 68  # 0-67 全部真实法术

def read_name(rec):
    nb = rec[:10]; z = nb.find(b'\x00')
    if z >= 0: nb = nb[:z]
    try: return nb.decode('gbk')
    except: return nb.hex()

def parse_magics(data):
    out = []
    for i in range(MAGIC_COUNT):
        r = data[MAGIC_OFFSET + i*MAGIC_LEN: MAGIC_OFFSET + i*MAGIC_LEN + MAGIC_LEN]
        if all(b == 0 for b in r[:10]):
            continue
        out.append({
            "id": i, "name": read_name(r),
            "unknown_10": r[10], "type": r[11], "target": r[12], "hitarea": r[13],
            "effarea": r[14], "mp_cost": r[15], "icon": r[16],
            "learn_levels": list(r[17:MAGIC_LEN]),
        })
    return out

def anim_table(exe):
    pe = struct.unpack('<I', exe[0x3c:0x40])[0]; optsz = struct.unpack('<H', exe[pe+20:pe+22])[0]; opt = pe+24
    imgbase = struct.unpack('<I', exe[opt+28:opt+32])[0]; nsec = struct.unpack('<H', exe[pe+6:pe+8])[0]; so = opt+optsz
    secs = []
    for i in range(nsec):
        o = so+i*40
        secs.append((struct.unpack('<I', exe[o+12:o+16])[0], struct.unpack('<I', exe[o+8:o+12])[0],
                     struct.unpack('<I', exe[o+20:o+24])[0], struct.unpack('<I', exe[o+16:o+20])[0]))
    def va2fo(va):
        r = va-imgbase
        for vva, vs, rp, rs in secs:
            if vva <= r < vva+vs: return rp+(r-vva)
    fo = va2fo(0x4866c0)
    return exe[fo:fo+128]

def main():
    data = open(DATA_E5, 'rb').read()
    magics = parse_magics(data)
    tbl = anim_table(open(EXE, 'rb').read())
    # 更新 data.json
    D = json.load(open(DJSON, encoding='utf-8'))
    D['magics'] = magics
    json.dump(D, open(DJSON, 'w', encoding='utf-8'), ensure_ascii=False)
    # 重建 anim map
    anim = []
    for m in magics:
        b = tbl[m['id']]
        kind = 'none' if b == 0xff else ('mcall' if b >= 100 else 'meff')
        anim.append({'id': m['id'], 'name': m['name'], 'type': m['type'], 'icon': m['icon'],
                     'effarea': m['effarea'], 'anim_kind': kind, 'anim_index': b})
    json.dump(anim, open(ANIM_OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'magics: {len(magics)} 条 (含四圣兽 64-67)')
    print('四圣兽动画:')
    for m in anim:
        if m['id'] in (64, 65, 66, 67):
            print(f"  {m['id']} {m['name']} -> Mcall{m['anim_index']-100:02d}")

if __name__ == '__main__':
    main()
