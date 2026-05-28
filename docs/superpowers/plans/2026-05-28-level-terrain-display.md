# 关卡地图逐格地形显示 实现计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 在"关卡地图与布阵"标签页的布阵网格里，用真实战斗地图底图 + 半透明地形色块 + 网格线 + 单位圆点展示每关逐格地形，并修复 units 缺失。

**Architecture:** 离线 Python 工具从 `Hexzmap.e5` 解析每关 W×H 地形网格 → `data/terrain_map.json`；另一工具从 `S_NN.eex` 解析单位坐标合并进 `data/scripts.json`。前端 `index.html`（Vue3 via CDN，无构建步骤）加载这两份数据，把布阵 SVG 改成 scene 图底 + 地形色层 + 单位。

**Tech Stack:** Python 3（标准库 struct/json/re，无 pytest）、单文件 Vue3 + Tailwind CDN、`python -m http.server` 本地预览。

**关键事实（已逆向验证）：**
- 源：`<repo>/../caocaozhuan/CCZ-master-decompressed/Hexzmap.e5`（已 Ls12 解压，45264 B）。
- body 从偏移 `0x110` 起；索引 = 58×12B 大端 u32 三元组 `(size,size,_)`；索引后是按 size 紧排的 58 个地图块。
- 每块 = 2B 头 + W×H 地形字节（行主序）；**W=scene宽/48，H=scene高/48**，且 `W*H+2==size`。
- 单位源：`<repo>/../caocaozhuan/CCZ-master/S_NN.eex`（58 个，未压缩，magic `EEX\x00`）。
- 验证基准：battle 0 = 20×20，battle 3 = 28×20，battle 5 = 24×24，battle 7 = 32×28；S_00 解析出 25 个单位。

**测试约定：** 仓库无测试框架。提取类用"独立校验脚本（纯 `python` 运行，assert 驱动）"作为测试；前端用浏览器手动验证。

---

## 文件结构

- 新增 `tools/reverse/verify_terrain_map.py` — 校验 `data/terrain_map.json`（测试）。
- 新增 `tools/reverse/build_terrain_map.py` — 解析 Hexzmap → `data/terrain_map.json`。
- 新增 `tools/reverse/render_terrain.py` — ASCII 渲染单关，供视觉校验地形 id 语义。
- 新增 `tools/reverse/build_battle_units.py` — 解析 S_NN.eex 合并 units → `data/scripts.json`。
- 生成 `data/terrain_map.json`；更新 `data/scripts.json`。
- 修改 `index.html` — 数据加载、`grid()`/新增计算属性与方法、levels 布阵 SVG 模板、调色板常量。

---

## Task 1: 地形 JSON 校验脚本（测试先行）

**Files:**
- Create: `tools/reverse/verify_terrain_map.py`

- [ ] **Step 1: 写校验脚本**

```python
# -*- coding: utf-8 -*-
"""独立校验 data/terrain_map.json：键数=58、每关 W/H 与 scene 图尺寸÷48 一致、tiles 维度吻合。
   纯 python 运行（assert 驱动），作为 build_terrain_map.py 的测试。"""
import json, os, struct, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TM_PATH = os.path.join(ROOT, 'data', 'terrain_map.json')
SCENE_DIR = os.path.join(ROOT, 'assets', 'images', 'scene')
TILE = 48

def png_dims(path):
    with open(path, 'rb') as f:
        head = f.read(24)
    return struct.unpack('>II', head[16:24])  # (width, height)

def main():
    assert os.path.exists(TM_PATH), f'缺少 {TM_PATH}，请先跑 build_terrain_map.py'
    tm = json.load(open(TM_PATH, encoding='utf-8'))
    assert len(tm) == 58, f'期望 58 关，实得 {len(tm)}'
    hist = {}
    for k in sorted(tm, key=int):
        m = tm[k]
        scene = os.path.join(SCENE_DIR, f'{int(k):03d}.png')
        w_px, h_px = png_dims(scene)
        assert w_px % TILE == 0 and h_px % TILE == 0, f'关{k}: scene 尺寸 {w_px}x{h_px} 非 48 整除'
        W, H = w_px // TILE, h_px // TILE
        assert m['w'] == W and m['h'] == H, f"关{k}: json {m['w']}x{m['h']} != scene {W}x{H}"
        assert len(m['tiles']) == H, f"关{k}: 行数 {len(m['tiles'])} != {H}"
        assert all(len(r) == W for r in m['tiles']), f'关{k}: 存在行宽 != {W}'
        for r in m['tiles']:
            for v in r:
                hist[v] = hist.get(v, 0) + 1
    over = sorted(v for v in hist if v > 26)
    print('OK: 58 关全部通过维度校验')
    print('地形 id 直方图(前 30):', dict(sorted(hist.items())[:30]))
    print('出现的 >26 特殊值:', over)

if __name__ == '__main__':
    sys.exit(main())
```

- [ ] **Step 2: 运行，确认因缺 JSON 而失败**

Run: `python tools/reverse/verify_terrain_map.py`
Expected: AssertionError `缺少 .../data/terrain_map.json，请先跑 build_terrain_map.py`

- [ ] **Step 3: 提交**

```bash
git add tools/reverse/verify_terrain_map.py
git commit -m "test: 关卡地形 JSON 校验脚本"
```

---

## Task 2: 地形提取脚本

**Files:**
- Create: `tools/reverse/build_terrain_map.py`
- Test: `tools/reverse/verify_terrain_map.py`（Task 1）

- [ ] **Step 1: 写提取脚本**

```python
# -*- coding: utf-8 -*-
"""解析 Hexzmap.e5 -> data/terrain_map.json。
   结构: body@0x110 = 58*12B 大端 u32 三元组索引(size,size,_) + 紧排地图块；
   每块 = 2B 头 + W*H 地形字节(行主序)，W=scene宽/48，H=scene高/48。"""
import json, os, struct

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HEXZ = os.path.join(ROOT, '..', 'caocaozhuan', 'CCZ-master-decompressed', 'Hexzmap.e5')
SCENE_DIR = os.path.join(ROOT, 'assets', 'images', 'scene')
OUT = os.path.join(ROOT, 'data', 'terrain_map.json')
TILE = 48

def png_dims(path):
    with open(path, 'rb') as f:
        head = f.read(24)
    return struct.unpack('>II', head[16:24])

def main():
    data = open(HEXZ, 'rb').read()
    assert data[:3] == b'Ls1', f'Hexzmap 头异常: {data[:8]!r}（是否已解压?）'
    body = data[0x110:]
    # 索引: 连续的 (a,a,c) 大端 u32 三元组，直到 a!=b 或越界
    entries, i = [], 0
    while i + 12 <= len(body):
        a, b, _c = struct.unpack('>III', body[i:i+12])
        if a != b or a == 0 or a > 0x10000:
            break
        entries.append(a)
        i += 12
    assert len(entries) == 58, f'索引期望 58 条，实得 {len(entries)}'
    out, off = {}, i
    for n, size in enumerate(entries):
        blk = body[off:off+size]
        off += size
        w_px, h_px = png_dims(os.path.join(SCENE_DIR, f'{n:03d}.png'))
        W, H = w_px // TILE, h_px // TILE
        assert W * H + 2 == size, f'关{n}: W*H+2={W*H+2} != size={size}'
        g = blk[2:2 + W * H]
        out[str(n)] = {'w': W, 'h': H, 'tiles': [list(g[r*W:(r+1)*W]) for r in range(H)]}
    json.dump(out, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False)
    print(f'写出 {OUT}，{len(out)} 关')

if __name__ == '__main__':
    main()
```

- [ ] **Step 2: 运行提取**

Run: `python tools/reverse/build_terrain_map.py`
Expected: `写出 .../data/terrain_map.json，58 关`（任何 AssertionError 都要排查后再继续）

- [ ] **Step 3: 运行校验，确认通过**

Run: `python tools/reverse/verify_terrain_map.py`
Expected: `OK: 58 关全部通过维度校验`，并打印 id 直方图与 >26 特殊值列表

- [ ] **Step 4: 提交**

```bash
git add tools/reverse/build_terrain_map.py data/terrain_map.json
git commit -m "feat: 从 Hexzmap.e5 提取每关逐格地形 -> terrain_map.json"
```

---

## Task 3: 地形语义视觉校验（ASCII 渲染）

确认地形 id→名称（尤其 20–26）与 >26 特殊值含义。

**Files:**
- Create: `tools/reverse/render_terrain.py`

- [ ] **Step 1: 写渲染脚本**

```python
# -*- coding: utf-8 -*-
"""ASCII 渲染某关地形，供与 assets/images/scene/NNN.png 肉眼比对。
   用法: python tools/reverse/render_terrain.py 0"""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TM = json.load(open(os.path.join(ROOT, 'data', 'terrain_map.json'), encoding='utf-8'))
NAMES = ['平地','山地','树林','村庄','城池','鹿砦','兵营','宝物库','关隘','大殿','城墙','城门',
         '码头','水面','沙漠','沼泽','雪地','桥梁','栈道','悬崖']
GLYPH = {0:'.',1:'^',2:'T',3:'v',4:'C',10:'#',11:'D',12:'P',13:'~',14:'-',15:'m',16:'*',17:'=',18:'_',19:'l'}

def main():
    k = sys.argv[1] if len(sys.argv) > 1 else '0'
    m = TM[k]
    print(f"关 {k}: {m['w']}x{m['h']}  (对照 assets/images/scene/{int(k):03d}.png)")
    for row in m['tiles']:
        print(''.join(GLYPH.get(v, '?') for v in row))
    ids = sorted({v for row in m['tiles'] for v in row})
    print('出现地形 id:', [(i, NAMES[i] if i < len(NAMES) else f'#{i}') for i in ids])

if __name__ == '__main__':
    main()
```

- [ ] **Step 2: 渲染并比对若干关**

Run: `python tools/reverse/render_terrain.py 0`，再跑 `3`、`5`、`7`，并挑一关水战、一关攻城关。
对照同名 `assets/images/scene/NNN.png`：核对 `~`(水)/`#`(墙/城)/`.`(路/平地)/`=`(桥) 等区域是否与图中地貌吻合。

- [ ] **Step 3: 记录结论（仅文档，不改数据）**

把校验结论（20–26 的实际地形名、`?`/>26 特殊值的含义）追加到设计 spec 末尾
`docs/superpowers/specs/2026-05-28-level-terrain-display-design.md`（新增"§10 校验结论"小节）。
若发现某 id 名称可确定，则在 Task 5 的 `TERRAIN` 常量里补上（≤19 已有名，20–26 视结论补）。

- [ ] **Step 4: 提交**

```bash
git add tools/reverse/render_terrain.py docs/superpowers/specs/2026-05-28-level-terrain-display-design.md
git commit -m "chore: 地形 ASCII 渲染校验工具 + 校验结论"
```

---

## Task 4: 合并单位坐标到 scripts.json

**Files:**
- Create: `tools/reverse/build_battle_units.py`
- Modify(生成): `data/scripts.json`

- [ ] **Step 1: 写单位合并脚本（路径已对齐本仓库布局）**

```python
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
```

- [ ] **Step 2: 运行合并**

Run: `python tools/reverse/build_battle_units.py`
Expected: `合并单位完成，总计 <数百>；battle 0 单位数 = 25`

- [ ] **Step 3: 校验 scripts.json 已含 units**

Run:
```bash
python -c "import json;b=json.load(open('data/scripts.json',encoding='utf-8'))['battles'][0];print('keys',list(b.keys()));print('units0',b['units'][0])"
```
Expected: `keys` 含 `'units'`；`units0` 形如 `{'id':32,'name':...,'x':14,'y':1,'side':0,'attrs':{...}}`

- [ ] **Step 4: 提交**

```bash
git add tools/reverse/build_battle_units.py data/scripts.json
git commit -m "fix: 合并各关单位坐标(S_NN.eex)进 scripts.json"
```

---

## Task 5: 前端 — 加载地形数据 + 调色板/辅助方法

**Files:**
- Modify: `index.html:508`（TERRAIN 常量后加调色板）
- Modify: `index.html:525`（data 增加 terrainMap）
- Modify: `index.html:982`（fetch terrain_map.json）
- Modify: `index.html:762-766`（grid() 优先用地形维度 + 新增 curTerrain）
- Modify: `index.html` methods 区（新增 terrainColor/terrainName/terrainTip）与 computed 区（terrainLegend）

- [ ] **Step 1: 在 TERRAIN 常量后加调色板常量**

`index.html:508` 现为：
```javascript
const TERRAIN = ['平地','山地','树林','村庄','城池','鹿砦','兵营','宝物库','关隘','大殿','城墙','城门','码头','水面','沙漠','沼泽','雪地','桥梁','栈道','悬崖'];
```
在其下一行插入：
```javascript
// 27 个地形 id 的半透明配色（叠在 scene 图上）；20-26 暂用近似色，待 Task 3 校验微调
const TERRAIN_COLORS = [
  'rgba(120,180,90,.42)','rgba(150,120,80,.5)','rgba(40,110,55,.5)','rgba(205,170,95,.45)',
  'rgba(185,180,170,.5)','rgba(150,90,70,.5)','rgba(175,80,70,.5)','rgba(205,165,60,.5)',
  'rgba(140,120,100,.5)','rgba(195,185,150,.5)','rgba(110,110,122,.55)','rgba(135,110,85,.55)',
  'rgba(85,140,185,.5)','rgba(65,120,205,.48)','rgba(215,195,120,.42)','rgba(85,110,70,.5)',
  'rgba(228,232,242,.5)','rgba(150,120,90,.55)','rgba(165,135,95,.55)','rgba(120,100,85,.55)',
  'rgba(170,150,120,.45)','rgba(150,150,160,.45)','rgba(130,160,150,.45)','rgba(160,140,170,.45)',
  'rgba(140,170,130,.45)','rgba(170,160,130,.45)','rgba(150,140,150,.45)'
];
```

- [ ] **Step 2: data 增加 terrainMap**

`index.html:525` 现为：
```javascript
      scripts:{battles:[],story:[]}, scriptKind:'battles', scriptId:0, levelId:0, states:[], showOps:true, duels:{}, duelIndexOpen:false,
```
改为（行尾加 `terrainMap:{},`）：
```javascript
      scripts:{battles:[],story:[]}, scriptKind:'battles', scriptId:0, levelId:0, states:[], showOps:true, duels:{}, duelIndexOpen:false, terrainMap:{},
```

- [ ] **Step 3: fetch terrain_map.json**

`index.html:982` 现为：
```javascript
    fetch('data/scripts.json'+_v).then(r=>r.json()).then(s=>{ this.scripts=s; this.scriptId=s.battles[0]?.id||0; this.levelId=s.battles[0]?.id||0; });
```
在其下一行插入：
```javascript
    fetch('data/terrain_map.json'+_v).then(r=>r.json()).then(t=>{ this.terrainMap=t; }).catch(()=>{});
```

- [ ] **Step 4: grid() 优先用地形维度，并新增 curTerrain**

`index.html:762-766` 现为：
```javascript
    grid() {
      const us = this.curLevel.units||[];
      const nx = us.length ? Math.max(...us.map(u=>u.x))+2 : 16;
      const ny = us.length ? Math.max(...us.map(u=>u.y))+2 : 16;
      return {nx, ny};
    },
```
替换为：
```javascript
    grid() {
      const tm = this.terrainMap[this.levelId];
      if (tm) return { nx: tm.w, ny: tm.h };
      const us = this.curLevel.units||[];
      const nx = us.length ? Math.max(...us.map(u=>u.x))+2 : 16;
      const ny = us.length ? Math.max(...us.map(u=>u.y))+2 : 16;
      return {nx, ny};
    },
    curTerrain() { return this.terrainMap[this.levelId] || null; },
    terrainLegend() {
      const tm = this.curTerrain; if (!tm) return [];
      const seen = new Set();
      for (const row of tm.tiles) for (const id of row) seen.add(id);
      return [...seen].sort((a,b)=>a-b).map(id=>({ id, name:this.terrainName(id), color:this.terrainColor(id) }));
    },
```

- [ ] **Step 5: 新增三个方法（放在 methods 中 `sideColor` 之后，`index.html:841` 之下一行插入）**

`index.html:841` 现为：
```javascript
    sideColor(s){ return ['#3b82f6','#ef4444','#f59e0b','#10b981','#a855f7'][s] || '#94a3b8'; },
```
在其下一行插入：
```javascript
    terrainName(id){ return TERRAIN[id] || ('地形#'+id); },
    terrainColor(id){ return TERRAIN_COLORS[id] || 'rgba(230,80,200,.4)'; },
    terrainTip(id){
      const name = this.terrainName(id);
      const t = (this.D.terrains||[]).find(x=>x.id===id);
      if (!t) return name;
      const i = 3; // 轻步兵 作代表兵种
      const def = (t.defense_mods||[])[i];
      const mv = (t.movecost_mods||[])[i];
      const mvs = (mv===255 || mv===undefined) ? '不可通行' : mv;
      return `${name}（轻步兵 防御${def} 移动${mvs}）`;
    },
```

- [ ] **Step 6: 浏览器无报错自检**

Run: `python -m http.server 8000`（仓库根目录），浏览器开 `http://localhost:8000/`，打开控制台。
Expected: 无红色报错；控制台执行 `app` 不报错（沿用现有页面即可，本步只确认改动未破坏加载）。

- [ ] **Step 7: 提交**

```bash
git add index.html
git commit -m "feat: 前端加载 terrain_map + 地形调色板/名称/提示辅助"
```

---

## Task 6: 前端 — 重写布阵网格（scene 底图 + 地形色层 + 单位 + 图例）

**Files:**
- Modify: `index.html:320-331`（布阵网格 `<div>` 整块）

- [ ] **Step 1: 替换布阵网格模板**

`index.html:320-331` 现为：
```html
        <!-- 布阵网格 -->
        <div>
          <div class="text-slate-400 text-xs mb-1">布阵示意 ({{grid.nx}}×{{grid.ny}} 格，{{(curLevel.units||[]).length}} 单位)</div>
          <svg :width="grid.nx*22" :height="grid.ny*22" :viewBox="`0 0 ${grid.nx*22} ${grid.ny*22}`" class="bg-slate-950 rounded border border-slate-700">
            <g v-for="gx in grid.nx" :key="'vx'+gx"><line :x1="gx*22" y1="0" :x2="gx*22" :y2="grid.ny*22" stroke="#1e293b"/></g>
            <g v-for="gy in grid.ny" :key="'vy'+gy"><line x1="0" :y1="gy*22" :x2="grid.nx*22" :y2="gy*22" stroke="#1e293b"/></g>
            <g v-for="(u,i) in (curLevel.units||[])" :key="i">
              <circle :cx="u.x*22+11" :cy="u.y*22+11" r="9" :fill="sideColor(u.side)" stroke="#fff" stroke-width="1"/>
              <text :x="u.x*22+11" :y="u.y*22+15" text-anchor="middle" font-size="9" fill="#fff">{{u.id<200?u.name.slice(0,1):''}}</text>
            </g>
          </svg>
        </div>
```
替换为（CELL=28；scene 底图 + 地形 `<rect>` 带 `<title>` 悬停 + 网格 + 单位 + 图例）：
```html
        <!-- 布阵网格：真实地图底 + 地形色层 + 单位 -->
        <div>
          <div class="text-slate-400 text-xs mb-1">布阵示意 ({{grid.nx}}×{{grid.ny}} 格，{{(curLevel.units||[]).length}} 单位) · 悬停格子看地形</div>
          <svg :viewBox="`0 0 ${grid.nx*28} ${grid.ny*28}`" :width="grid.nx*28"
               style="width:auto;max-width:100%;height:auto;display:block"
               class="bg-slate-950 rounded border border-slate-700">
            <image v-if="curTerrain" :href="`assets/images/scene/${String(levelId).padStart(3,'0')}.png`"
                   x="0" y="0" :width="grid.nx*28" :height="grid.ny*28" preserveAspectRatio="none"/>
            <template v-if="curTerrain">
              <g v-for="(row,cy) in curTerrain.tiles" :key="'tr'+cy">
                <rect v-for="(id,cx) in row" :key="cx" :x="cx*28" :y="cy*28" width="28" height="28" :fill="terrainColor(id)">
                  <title>{{terrainTip(id)}}</title>
                </rect>
              </g>
            </template>
            <g v-for="gx in grid.nx" :key="'vx'+gx"><line :x1="gx*28" y1="0" :x2="gx*28" :y2="grid.ny*28" stroke="rgba(0,0,0,.35)"/></g>
            <g v-for="gy in grid.ny" :key="'vy'+gy"><line x1="0" :y1="gy*28" :x2="grid.nx*28" :y2="gy*28" stroke="rgba(0,0,0,.35)"/></g>
            <g v-for="(u,i) in (curLevel.units||[])" :key="i">
              <circle :cx="u.x*28+14" :cy="u.y*28+14" r="11" :fill="sideColor(u.side)" stroke="#fff" stroke-width="1.5"/>
              <text :x="u.x*28+14" :y="u.y*28+18" text-anchor="middle" font-size="11" fill="#fff">{{u.id<200?u.name.slice(0,1):''}}</text>
            </g>
          </svg>
          <div v-if="curTerrain" class="flex flex-wrap gap-x-3 gap-y-1 mt-2 text-xs text-slate-400" style="max-width:560px">
            <span v-for="t in terrainLegend" :key="t.id" class="inline-flex items-center gap-1">
              <i :style="{width:'11px',height:'11px',borderRadius:'2px',display:'inline-block',border:'1px solid rgba(0,0,0,.4)',background:t.color}"></i>{{t.name}}
            </span>
          </div>
        </div>
```

- [ ] **Step 2: 提交**

```bash
git add index.html
git commit -m "feat: 布阵网格改为真实地图底+地形色层+单位+图例"
```

---

## Task 7: 浏览器手动验证

**Files:** 无（验证）

- [ ] **Step 1: 起服务并打开**

Run: 仓库根 `python -m http.server 8000`；浏览器开 `http://localhost:8000/` → 点顶部"关卡地图"标签。

- [ ] **Step 2: 逐项核对（至少 3 关，含一关水战、一关攻城）**

逐项确认：
1. 左侧网格出现**真实战斗地图底图**，其上有半透明地形色块。
2. 地形色与底图地貌**对得上**（水域偏蓝、城/墙偏石灰、平地偏绿）。
3. 网格线清晰；**单位圆点**在最上层，落点与编制表里的 `(x,y)` 一致。
4. **悬停**某格出现原生 tooltip：`地形名（轻步兵 防御X 移动Y）`。
5. 下方**图例**只列出本关出现的地形。
6. 切换不同关：网格尺寸随地图变化（如 20×20 ↔ 28×20），底图/色层/单位同步刷新。

- [ ] **Step 3: 记录验证结果**

若全部通过：在对话中说明已验证（含具体关号）。
若发现地形错位（色块与底图偏移）或 id 语义不符：回到 Task 3 复核 id→名称/特殊值，或检查 CELL/viewBox 是否一致；修正后重测。

---

## Self-Review（已执行）

- **Spec coverage：** §2 提取→Task1/2；§2.4 语义/§5 校验→Task3；§3.3 units→Task4；§4 展示(底图/色层/网格/单位/悬停/图例/真实维度)→Task5/6；§4.1 调色板→Task5 Step1；§4.2 SVG→Task6；§7 风险(S_eex 未压缩已确认、性能≤32×28)→Task4/Task7。无遗漏。
- **Placeholder scan：** 无 TBD/TODO；20–26 用具体近似色 + `地形#N` 兜底，由 Task3 校验细化（具体任务，非占位）。
- **Type consistency：** `terrainMap`/`curTerrain`/`terrainColor`/`terrainName`/`terrainTip`/`terrainLegend`/`grid` 命名在 Task5/6 间一致；`tiles` 为 H×W 二维数组，模板 `(row,cy)`→`(id,cx)` 与生成端一致；CELL=28 在 viewBox/image/rect/line/circle 全程一致。
