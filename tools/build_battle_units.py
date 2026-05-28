# -*- coding: utf-8 -*-
"""逆向 S_*.eex 布阵：单位记录是「类型-值」属性流，type0x02=单位id，type0x04双值=坐标(x,y)。
   用固定属性序列 (2b..3e..45..07) 作为每条记录的锚点，提取每关单位编制 -> 合并进 scripts.json。"""
import json, re, struct, os
io = open(1, 'w', encoding='utf-8')
def p(*a): print(*a, file=io)

D = json.load(open('ccz-resource-site/data/data.json',encoding='utf-8'))
uname = {u['id']:u['name'] for u in D['units']}
# 单位记录模板: 02 00 <id> (26 00 ..){1,2} 04 00 <x> 00 00 04 00 <y> 00 00 2b.. 3e.. 45.. 07..
# 末尾 2b/3e/45/07 为单位的其它属性（语义未完全确认，原始值一并保留供研究）
UNIT = re.compile(rb'\x02\x00(..)(?:\x26\x00..){1,2}\x04\x00(..)\x00\x00\x04\x00(..)\x00\x00'
                  rb'\x2b\x00(..)\x3e\x00(..)\x45\x00(..)\x07\x00(..)', re.S)

def _v(b):
    v = struct.unpack('<H', b)[0]
    return None if v == 0xffff else v

def parse_units(path):
    d = open(path,'rb').read()
    raw = []
    for m in UNIT.finditer(d):
        uid = struct.unpack('<H', m.group(1))[0]
        if uid == 0xffff: continue          # 空槽
        x = struct.unpack('<H', m.group(2))[0]
        y = struct.unpack('<H', m.group(3))[0]
        attrs = {"a2b":_v(m.group(4)), "a3e":_v(m.group(5)), "a45":_v(m.group(6)), "a07":_v(m.group(7))}
        raw.append((m.start(), uid, x, y, attrs))
    raw.sort()
    # 按记录间大间隙(>150B)分组 = 敌我阵营段
    units = []; grp = 0; prev = None
    for addr, uid, x, y, attrs in raw:
        if prev is not None and addr - prev > 150: grp += 1
        units.append({"id":uid, "name":uname.get(uid, f'#{uid}'), "x":x, "y":y, "side":grp, "attrs":attrs})
        prev = addr
    return units

# 合并进已有 scripts.json
scripts = json.load(open('ccz-resource-site/data/scripts.json',encoding='utf-8'))
total = 0
for b in scripts['battles']:
    f = f'CCZ-master/S_{b["id"]:02d}.eex'
    if os.path.exists(f):
        b['units'] = parse_units(f)
        total += len(b['units'])
json.dump(scripts, open('ccz-resource-site/data/scripts.json','w',encoding='utf-8'), ensure_ascii=False)

# 验证 S_00
p('S_00 颍川之战 单位编制:')
for u in scripts['battles'][0]['units']:
    p(f'  id={u["id"]:3d} {u["name"]:8s} ({u["x"]},{u["y"]})')
p(f'\n全部战斗单位记录总计: {total}')
