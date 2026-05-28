# 关卡地图逐格地形显示 — 设计方案

日期：2026-05-28
状态：已通过头脑风暴，待写实现计划

## 1. 问题与目标

"关卡地图与布阵"标签页（`index.html` levels）左侧的"布阵示意"网格当前只画网格线，
**既不显示每格地形，也（因数据缺失）不显示单位圆点**。

目标：

1. 从原始游戏文件**精确提取每关逐格地形类型**，在布阵网格里以"真实战斗地图底图 + 半透明地形色块 + 网格线 + 单位圆点"的方式展示，并支持悬停查看地形名与防御/移动修正。
2. 顺带修复 units 缺失：把各关单位坐标合并回 `scripts.json`，使网格同时显示地形与单位。

## 2. 数据提取（地形）

### 2.1 源文件
`caocaozhuan/CCZ-master-decompressed/Hexzmap.e5`（已 Ls12 解压，45264 字节）。
注：游戏文件与本站仓库是 `Desktop/` 下的兄弟目录（`caocaozhuan/` vs `ccz-resource-site/`），
提取工具需按此布局解析相对路径（详见 §6）。

### 2.2 文件结构（已完全逆向并验证）
- `0x000–0x00F`：16 字节 "Ls12    " 头。
- `0x010–0x10F`：256 字节字典（解压保留前缀）。
- `0x110` 起（body 偏移 0）：**索引表**，58 条 × 12 字节。
  每条为大端 u32 三元组 `(size, size, 累计offset)`，第一、二个值相等 = 该关地图块字节数。
  **58 条 = 58 关。**
- 索引表之后（body 偏移 `0x2B8`）：58 个地图块，**按 size 顺序紧密排列**。
- 每个地图块：**2 字节头 + W×H 个地形字节**，地形字节为行主序（每行 W 字节，共 H 行）。

### 2.3 W/H 的确定（已对全部抽样关验证）
对每关：`地图块 size − 2 == W × H`，且
**W = scene_width / 48，H = scene_height / 48**（`scene/NNN.png` 即该关地图，原生 48px/格）。

验证样本（块 cells = size−2）：

| 关 | cells | scene 像素 | W×H |
|----|-------|-----------|-----|
| 0 | 400 | 960×960 | 20×20 |
| 3 | 560 | 1344×960 | 28×20 |
| 5 | 576 | 1152×1152 | 24×24 |
| 6 | 672 | 1344×1152 | 28×24 |
| 7 | 896 | 1536×1344 | 32×28 |

全部吻合。提取时以 scene 图尺寸 ÷48 求 W/H，并断言 `W×H+2 == size`，不符即报错。

### 2.4 地形字节语义
- 0–26 对应 `data/data.json` 的 27 条 `terrains`（含 `defense_mods` / `movecost_mods`）。
- 其中 0–19 已有中文名（`index.html:508` 的 `TERRAIN[]`）。
- 20–26 有 stat 无名：先记为 `地形#N`，实现时通过场景图比对补名。
- 少量 >26 的字节（如 0x3c）无对应 stat：视为特殊标记（疑似布阵/边界/装饰），
  渲染为"未知/不可通行"，最终归类由 §5 视觉校验确定。

## 3. 产出物

### 3.1 提取工具
新增 `tools/reverse/build_terrain_map.py`：
- 读 `Hexzmap.e5` + 各关 `scene/NNN.png` 尺寸 → 解析为每关 W×H 地形网格。
- 写 `data/terrain_map.json`。

### 3.2 数据格式 `data/terrain_map.json`
```json
{
  "0":  { "w": 20, "h": 20, "tiles": [[0,0,1,...], ...] },
  "3":  { "w": 28, "h": 20, "tiles": [[...], ...] }
}
```
键 = 关卡 id（字符串），`tiles` 为 H 行 × W 列的地形 id 二维数组。

### 3.3 units 修复
运行 `caocaozhuan/build_battle_units.py`（解析 `S_NN.eex` 的单位记录，
合并 `units:[{id,name,x,y,side,attrs}]` 进 battles），重新生成本仓库 `data/scripts.json`。
读入的是本仓库现有 `scripts.json`（保留 texts/events/name），只补 `units` 字段。

## 4. 前端展示（真实场景图叠加）

改写 `index.html` levels 标签页左侧"布阵示意"区块（当前 `index.html:320-331`）：

- **底图**：`assets/images/scene/NNN.png`，按容器宽度自适应缩放（最大原生 1536×1344）。
- **地形色层**：每格按地形 id 半透明填色，叠在底图上；调色板见 §4.1。
- **网格线**：叠在色层上。
- **单位圆点**：复用现有 `sideColor(u.side)` 圆点 + 首字，叠在最上层；坐标 `(u.x,u.y)` 与地形格 1:1 对齐。
- **悬停提示**：鼠标悬停某格 → 显示地形名 + 防御修正/移动消耗（取 `data.json` terrains 对该格地形 id 的值）。
- **图例**：列出本关出现过的地形 → 颜色 + 名称。
- 网格尺寸改用 `terrain_map.json` 的真实 W×H，**替换**现在 `grid()` 的"max 单位坐标+2"估算。

### 4.1 调色板
为 27 个地形 id 定义一套半透明配色（示意，最终以 §5 视觉校验微调）：
平地=浅绿、山地=灰褐、树林=深绿、村庄=土黄、城池/大殿=石灰、鹿砦/兵营=暗红、
城墙/城门=深灰、水面/码头/桥梁=蓝、沙漠=沙黄、沼泽=墨绿、雪地=白、悬崖/栈道=岩棕，未知=品红描边。

### 4.2 技术选型
- 渲染沿用 SVG：`<image>` 底图 + 每格 `<rect>` 色块 + 网格 `<line>` + 单位 `<circle>`，
  整体 viewBox = W×48 × H×48，外层按列宽缩放。
- `terrain_map.json` 随其它 data 文件一起 `fetch` 进 Vue data。

## 5. 校验计划（实现时执行）

1. **地形对齐**：把提取网格按调色板渲染叠到 `scene/NNN.png` 上，肉眼核对水域/城墙/道路/桥梁
   是否与图中地貌吻合（抽查 map0/3/5/7 及若干水战、攻城关）。据此：补全 20–26 名称、确认 >26 特殊值含义。
2. **关卡 id ↔ Hexzmap 索引顺序**：两者皆 0–57、数量一致；再用单位坐标落点是否落在合理地形上交叉确认。
3. **断言**：提取脚本对每关断言 `W×H+2==size` 且 `W,H` 与 scene 尺寸一致，失败即终止并报关号。

## 6. 路径与运行约定

- 提取/合并脚本假定工作目录同时可见 `caocaozhuan/`（含 `CCZ-master/`、`CCZ-master-decompressed/`）
  与本仓库 `ccz-resource-site/`。现有 `caocaozhuan/build_*.py` 用的相对路径（如 `CCZ-master/S_00.eex`、
  `ccz-resource-site/data/...`）来自作者原机器布局，本次需将路径对齐到实际布局后再运行。
- 新工具 `build_terrain_map.py` 放在 `ccz-resource-site/tools/reverse/`，但读取兄弟目录
  `../caocaozhuan/CCZ-master-decompressed/Hexzmap.e5`。

## 7. 风险

- 地形 id 语义（20–26 命名、>26 特殊值）需视觉校验确认 —— 由 §5 兜底。
- `S_NN.eex` 是否需先解压：现有 `build_battle_units.py` 直接正则匹配原始字节，实现时确认其可直接解析；
  若为压缩态则需先解压。
- scene 图为缩放后大图，叠加渲染需注意性能（仅当前关渲染，量级 ≤ 32×28 格，可接受）。

## 8. 范围外
- 不改战斗演示 `battle-demo.html`。
- 不重写其它标签页。
- 地形 stat（防御/移动）公式本身不动，仅展示。

## 9. 改动文件清单
- 新增 `tools/reverse/build_terrain_map.py`
- 新增 `data/terrain_map.json`（生成物）
- 更新 `data/scripts.json`（合并 units，生成物）
- 修改 `index.html`：levels 区块模板（§4）+ `grid()`/数据加载/新增地形辅助方法
