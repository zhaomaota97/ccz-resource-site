# -*- coding: utf-8 -*-
"""Data.e5 -> data.json (v2: 修正 count、补全遗漏字节、保留并标注全部字段)"""
import struct, json, sys
io = open(1, 'w', encoding='utf-8')
def p(*a): print(*a, file=io)

SRC = 'CCZ-master-decompressed/Data.e5'
OUT = 'ccz-resource-site/data/data.json'
data = open(SRC, 'rb').read()
p('Data.e5 解压后大小:', len(data))

UNIT_OFFSET=0x18C;   UNIT_LEN=0x20;   UNIT_COUNT=200
ITEM_OFFSET=0x418C;  ITEM_LEN=0x19;   ITEM_COUNT=68
SHOP_OFFSET=0x4BB4;  SHOP_LEN=0x24
FORCE_OFFSET=0x53DC; FORCE_LEN=0x1B
TERRAIN_OFFSET=0x5973; TERRAIN_LEN=0x3C
MAGIC_OFFSET=0x5FC7; MAGIC_LEN=0x46;  MAGIC_COUNT=44

# 用区块边界动态推算 count（自文档化，避免越界垃圾）
SHOP_COUNT    = (FORCE_OFFSET   - SHOP_OFFSET)    // SHOP_LEN      # 应=58
FORCE_COUNT   = (TERRAIN_OFFSET - FORCE_OFFSET)   // FORCE_LEN     # 应=53
TERRAIN_COUNT = (MAGIC_OFFSET   - TERRAIN_OFFSET) // TERRAIN_LEN   # 应=27
p(f'推算 count: shops={SHOP_COUNT} forces={FORCE_COUNT} terrains={TERRAIN_COUNT}')

forces = ['群雄','英雄','霸王','轻步兵','重步兵','近卫兵','弓兵','弩兵','连弩兵',
          '轻骑兵','重骑兵','亲卫队','弓骑兵','弩骑兵','连弩骑兵','轻炮车','重炮车','霹雳车',
          '武术家','拳士','拳圣','贼兵','义贼','豪杰','策士','参谋','军师',
          '风水士','方术士','仙术士','道士','幻术士','妖术士','骑马策士','骑马参谋','骑马军师',
          '舞娘','舞姬','巫女','西凉骑兵','黄巾军','海盗','驯熊师','驯虎师','都督',
          '咒术士','仙人','辎重队','粮草队','木人','土偶','皇帝','百姓']

def read_name(off, maxlen):
    nb = data[off:off+maxlen]
    z = nb.find(b'\x00')
    if z >= 0: nb = nb[:z]
    try: return nb.decode('gbk')
    except: return nb.hex()

result = {}

# ---- Units (32B) ----
units = []
for i in range(UNIT_COUNT):
    off = UNIT_OFFSET + i*UNIT_LEN
    rec = data[off:off+UNIT_LEN]
    name = read_name(off, 12)
    if not name or all(b==0 for b in rec[0:12]): continue
    fi = rec[26]
    units.append({
        "id": i, "name": name,
        "unknown_12": rec[12],                      # 未解析字节
        "face": struct.unpack('<H', rec[13:15])[0],
        "pmapobj": rec[15], "critical": rec[16], "camp": rec[17],
        "str": rec[18], "vit": rec[19], "int": rec[20], "agi": rec[21], "luk": rec[22],
        "hp": struct.unpack('<H', rec[23:25])[0], "mp": rec[25],
        "force": fi, "force_name": forces[fi] if fi < len(forces) else f"?{fi}",
        "level": rec[27],
        "unknown_28": rec[28],                      # 未解析字节
        "weapon": rec[29], "armor": rec[30], "accessory": rec[31],
    })
result["units"] = units

# ---- Items (25B) ----
items = []
for i in range(ITEM_COUNT):
    off = ITEM_OFFSET + i*ITEM_LEN
    rec = data[off:off+ITEM_LEN]
    name = read_name(off, 16)
    if not name or all(b==0 for b in rec[0:16]): continue
    items.append({
        "id": i, "name": name,
        "unknown_16": rec[16],                      # 未解析字节
        "type": rec[17], "special_effect": rec[18], "price": rec[19],
        "icon": rec[20], "value": rec[21], "special_value": rec[22],
        "upgrade": rec[23], "illustration": rec[24],
    })
result["items"] = items

# ---- Forces (27B) ----
force_list = []
for i in range(FORCE_COUNT):
    off = FORCE_OFFSET + i*FORCE_LEN
    rec = data[off:off+FORCE_LEN]
    force_list.append({
        "id": i, "name": forces[i] if i < len(forces) else f"?{i}",
        "move": rec[0], "hitarea": rec[1], "attack": rec[2], "defense": rec[3],
        "magic_attack": rec[4], "critical": rec[5], "morale": rec[6],
        "hp_base": rec[7], "mp_base": rec[8],
        "equip_flags": list(rec[9:27]),             # 18类装备能否装备
    })
result["forces"] = force_list

# ---- Magic (70B) ----
magics = []
for i in range(MAGIC_COUNT):
    off = MAGIC_OFFSET + i*MAGIC_LEN
    rec = data[off:off+MAGIC_LEN]
    name = read_name(off, 10)
    if not name or all(b==0 for b in rec[0:10]): continue
    magics.append({
        "id": i, "name": name,
        "unknown_10": rec[10],                      # 未解析字节
        "type": rec[11], "target": rec[12], "hitarea": rec[13], "effarea": rec[14],
        "mp_cost": rec[15], "icon": rec[16],
        "learn_levels": list(rec[17:MAGIC_LEN]),    # 53兵种各自学会该法术的等级(0=不可学)
    })
result["magics"] = magics

# ---- Terrain (60B) ----
terrains = []
for i in range(TERRAIN_COUNT):
    off = TERRAIN_OFFSET + i*TERRAIN_LEN
    rec = data[off:off+TERRAIN_LEN]
    terrains.append({
        "id": i,
        "defense_mods": list(rec[0:30]),            # 30兵种防御修正
        "movecost_mods": list(rec[30:60]),          # 30兵种移动消耗(255=不可通行)
    })
result["terrains"] = terrains

# ---- Shops (36B) ----
shops = []
for i in range(SHOP_COUNT):
    off = SHOP_OFFSET + i*SHOP_LEN
    rec = data[off:off+SHOP_LEN]
    shops.append({
        "id": i,
        "storage_unit": struct.unpack('<H', rec[0:2])[0],
        "business_unit": struct.unpack('<H', rec[2:4])[0],
        "equipment": [rec[4+j] for j in range(16)],
        "consumables": [rec[20+j] for j in range(16)],
    })
result["shops"] = shops

json.dump(result, open(OUT,'w',encoding='utf-8'), ensure_ascii=False, indent=1)
p(f'已写入 {OUT}')
p(f'units={len(units)} items={len(items)} forces={len(force_list)} magics={len(magics)} terrains={len(terrains)} shops={len(shops)}')
