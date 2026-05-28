# -*- coding: utf-8 -*-
"""逆向 S_NN.eex 布阵：type0x02=单位id，type0x04 双值=坐标(x,y)，
   用固定属性序列 (2b/3e/45/07) 作锚点，提取每关单位编制，合并进 data/scripts.json。
   按记录间大间隙(>150B)分组为敌我阵营段(side)。"""
import json, os, re, struct

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
GAME = os.path.join(ROOT, '..', 'caocaozhuan', 'CCZ-master')
DATA = os.path.join(ROOT, 'data', 'data.json')
SCRIPTS = os.path.join(ROOT, 'data', 'scripts.json')

D = json.load(open(DATA, encoding='utf-8'))
uname = {u['id']: u['name'] for u in D['units']}

UNIT = re.compile(rb'\x02\x00(..)(?:\x26\x00..){1,2}\x04\x00(..)\x00\x00\x04\x00(..)\x00\x00'
                  rb'\x2b\x00(..)\x3e\x00(..)\x45\x00(..)\x07\x00(..)', re.S)

def _v(b):
    v = struct.unpack('<H', b)[0]
    return None if v == 0xffff else v

def parse_units(path):
    d = open(path, 'rb').read()
    raw = []
    for m in UNIT.finditer(d):
        uid = struct.unpack('<H', m.group(1))[0]
        if uid == 0xffff:
            continue
        x = struct.unpack('<H', m.group(2))[0]
        y = struct.unpack('<H', m.group(3))[0]
        attrs = {"a2b": _v(m.group(4)), "a3e": _v(m.group(5)), "a45": _v(m.group(6)), "a07": _v(m.group(7))}
        raw.append((m.start(), uid, x, y, attrs))
    raw.sort()
    units, grp, prev = [], 0, None
    for addr, uid, x, y, attrs in raw:
        if prev is not None and addr - prev > 150:
            grp += 1
        units.append({"id": uid, "name": uname.get(uid, f'#{uid}'), "x": x, "y": y, "side": grp, "attrs": attrs})
        prev = addr
    return units

scripts = json.load(open(SCRIPTS, encoding='utf-8'))
total = 0
for b in scripts['battles']:
    f = os.path.join(GAME, f'S_{b["id"]:02d}.eex')
    if os.path.exists(f):
        b['units'] = parse_units(f)
        total += len(b['units'])
json.dump(scripts, open(SCRIPTS, 'w', encoding='utf-8'), ensure_ascii=False)
print(f'合并单位完成，总计 {total}；battle 0 单位数 = {len(scripts["battles"][0].get("units", []))}')
