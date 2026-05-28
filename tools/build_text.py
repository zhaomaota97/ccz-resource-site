# -*- coding: utf-8 -*-
"""用 Imsg.e5 内置的英文段标记分割 9 类文本，结构化为 data/text.json。"""
import json
io = open(1, 'w', encoding='utf-8')
def p(*a): print(*a, file=io)

d = open('CCZ-master-decompressed/Imsg.e5','rb').read()
REC = 200
N = len(d)//REC
def rec(i):
    b = d[i*REC:(i+1)*REC]
    z = b.find(b'\x00')
    if z>=0: b=b[:z]
    try: return b.decode('gbk')
    except: return ''

rows = [rec(i) for i in range(N)]

# 定位英文段标记所在条号
def find(sub):
    for i,s in enumerate(rows):
        if sub in s: return i
    return None
m_magic    = find('Magic Message Start')
m_stage    = find('Hex Battle Name Start')
m_force    = find('Unit Message Start')
m_unit     = find('Inported From San5')
m_retire   = find('Retire Message Start')
m_critical = find('Critical Attack Message Start')
m_staff    = find('Staff Roll Start')

def seg(start, end):
    """取 [start,end) 内有效文本（去掉 终端/标记/空）"""
    out=[]
    for i in range(start, end):
        s = rows[i].strip()
        if not s or s=='终端' or s=='なし': continue
        if 'Message Start' in s or 'Name Start' in s or 'Roll Start' in s or 'Inported From' in s: continue
        out.append(s)
    return out

text = {
    "item_desc":     seg(0, m_magic),              # 物品说明（按图标号顺序）
    "magic_desc":    seg(m_magic, m_stage),        # 法术说明
    "stage_names":   seg(m_stage, m_force),        # 关卡名
    "force_desc":    seg(m_force, m_unit),         # 兵种说明
    "unit_bio":      seg(m_unit, m_retire),        # 武将列传
    "retire_lines":  seg(m_retire, m_critical),    # 撤退台词
    "critical_lines":seg(m_critical, m_staff),     # 暴击/危急台词
    "staff":         seg(m_staff, N),              # 制作名单
}
json.dump(text, open('ccz-resource-site/data/text.json','w',encoding='utf-8'), ensure_ascii=False, indent=1)

p('标记条号:', dict(magic=m_magic, stage=m_stage, force=m_force, unit=m_unit, retire=m_retire, critical=m_critical, staff=m_staff))
p('\n各段条数 + 前3条样本:')
for k,v in text.items():
    p(f'  {k:14s} {len(v):4d} 条 | {v[:3]}')
