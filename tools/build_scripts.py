# -*- coding: utf-8 -*-
"""从 S_*.eex(战斗) / R_*.eex(剧情) 提取剧本文本序列 -> data/scripts.json。
   eex 是 EEX 专有格式；文本以 gbk 存储，段标签带 'HEX' 前缀。
   此版提取全部可读文本（事件标签/说话者/台词），保留出现顺序。"""
import os, re, json, glob
io = open(1, 'w', encoding='utf-8')
def p(*a): print(*a, file=io)

def scan_gbk(d):
    """扫描字节流中的 gbk 文本段，返回 [(offset, 是否HEX前缀, 文本)]"""
    out=[]; i=0; n=len(d)
    while i < n-1:
        # 检测可选的 ASCII 'HEX' 前缀（段标签标记）
        hexpref = (d[i:i+3]==b'HEX')
        j = i+3 if hexpref else i
        start = j
        while j < n-1 and 0x81<=d[j]<=0xfe and (0x40<=d[j+1]<=0x7e or 0x80<=d[j+1]<=0xfe):
            j += 2
        if j-start >= 4:
            try:
                s = d[start:j].decode('gbk')
                if s.strip(): out.append((i, hexpref, s))
            except: pass
            i = j
        else:
            i += 1
    return out

# 文本分类用的名字集合
_FORCES = ['群雄','英雄','霸王','轻步兵','重步兵','近卫兵','弓兵','弩兵','连弩兵','轻骑兵','重骑兵','亲卫队','弓骑兵','弩骑兵','连弩骑兵','轻炮车','重炮车','霹雳车','武术家','拳士','拳圣','贼兵','义贼','豪杰','策士','参谋','军师','风水士','方术士','仙术士','道士','幻术士','妖术士','骑马策士','骑马参谋','骑马军师','舞娘','舞姬','巫女','西凉骑兵','黄巾军','海盗','驯熊师','驯虎师','都督','咒术士','仙人','辎重队','粮草队','木人','土偶','皇帝','百姓']
try:
    _UNAMES = {u['name'] for u in json.load(open('ccz-resource-site/data/data.json',encoding='utf-8'))['units']}
except: _UNAMES = set()
_NAMES = set(_FORCES) | _UNAMES | {'黄巾军','官军','曹操军','旁白','士兵','敌兵','村民','商人'}
import re as _re
def classify(label, t):
    if len(t)<=10 and _re.search('设定|图片|设置|图像|数据', t): return 'datalabel'
    if _re.search('胜利条件|失败条件', t): return 'condition'
    no_punct = not _re.search('[。！？…，、]', t)
    if label or (no_punct and len(t)<=10 and _re.search('放火|召回|起火|混乱|出场|登场|对话|检查|检测|增援|撤退|事件|场面|死亡|登陆|指导|到达|全灭', t)): return 'event'
    if len(t)<=6 and no_punct and t in _NAMES: return 'speaker'
    return 'line'

def extract(path):
    d = open(path,'rb').read()
    items = scan_gbk(d)
    # \n 在脚本里是字面 '\n'，统一换成真换行
    out = []
    for (o,h,s) in items:
        t = s.replace('\\n','\n')
        out.append({"label":h, "t":t, "type":classify(h, s)})
    return out

# 关卡名（来自已结构化的 text.json）
try:
    stage_names = json.load(open('ccz-resource-site/data/text.json',encoding='utf-8')).get('stage_names',[])
except: stage_names = []

def collect(prefix, n):
    arr=[]
    for i in range(n):
        f = f'CCZ-master/{prefix}_{i:02d}.eex'
        if not os.path.exists(f): continue
        texts = extract(f)
        arr.append({"id":i, "file":os.path.basename(f), "texts":texts})
    return arr

battles = collect('S', 58)
story   = collect('R', 59)
# 给战斗挂上关卡名
for b in battles:
    b["name"] = stage_names[b["id"]] if b["id"] < len(stage_names) else f'战斗 {b["id"]}'

json.dump({"battles":battles, "story":story}, open('ccz-resource-site/data/scripts.json','w',encoding='utf-8'), ensure_ascii=False)

p(f'战斗脚本 S_: {len(battles)} 个，剧情脚本 R_: {len(story)} 个')
p(f'\n样本 S_00 ({battles[0]["name"]}) 前 12 条:')
for x in battles[0]["texts"][:12]:
    p(f'  {"[标签]" if x["label"] else "      "} {x["t"][:30]!r}')
tot = sum(len(b["texts"]) for b in battles)+sum(len(s["texts"]) for s in story)
p(f'\n文本条目总计: {tot}')
import os as _o
p(f'scripts.json 大小: {_o.path.getsize("ccz-resource-site/data/scripts.json")/1024:.0f} KB')
