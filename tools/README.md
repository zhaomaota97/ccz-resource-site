# 生成工具（tools/）

这些脚本把《三國志曹操传》原始游戏文件解包/解码成本站用的 `data/*.json` 和 `assets/`。
**普通浏览不需要运行它们**——产物已生成好。仅在想从原始文件重新生成、或复刻开发时参考格式逆向逻辑时使用。

## 运行环境
- Python 3 + Pillow（`pip install pillow`）
- 原始游戏文件目录（`CCZ-master/`、`CCZ-master-decompressed/`）与已解包的 bmp 包，路径见各脚本顶部常量。

## 脚本说明（按数据类型）

| 脚本 | 作用 | 输出 |
|---|---|---|
| `decode_data_v2.py` | 解码 `Data.e5` 数值数据（武将/物品/兵种/法术/地形/商店），修正 count、补全 unknown 字节 | `data/data.json` |
| `extract_assets.py` | `.e5` 图像解包底层（LS11 解压 + 索引调色板 → PNG） | （被其它脚本调用） |
| `import_pack.py` | 把已解包的 bmp 美术包批量转 PNG 导入（0-based 命名，洋红透明） | `assets/images/*` |
| `extract_dll_icons.py` | 从 `Mgcicon/Itemicon/Cmdicon.dll`（标准 PE 资源 RT_BITMAP）提取图标 | `assets/images/magic_icon,itemicon,cmdicon` |
| `build_text.py` | 解析 `Imsg.e5`（921条定长记录，英文标记分9段）→ 结构化文本 | `data/text.json` |
| `build_scripts.py` | 从 `S_/R_*.eex`（EEX格式）提取剧本文本，并分类（数据段/事件/条件/说话者/台词） | `data/scripts.json` |
| `build_battle_units.py` | 逆向 `S_*.eex` 布阵（单位 id + 坐标 + 阵营段 + 原始属性），合并进 scripts.json | `data/scripts.json`（battles[].units） |
| `build_manifest.py` | 扫描 `assets/` 生成资源清单（图库/音频/视频） | `data/manifest.json` |
| `ls12_extractor.py` | LS12 容器分析工具（早期探针，eex 实为 EEX 格式非 LS12） | 分析输出 |

## 重新生成顺序

```
python decode_data_v2.py      # data.json（其它脚本依赖）
python import_pack.py          # 美术 PNG
python extract_dll_icons.py    # DLL 图标
python build_text.py           # text.json
python build_scripts.py        # scripts.json（文本+分类）
python build_battle_units.py   # scripts.json 追加布阵编制
python build_manifest.py       # manifest.json（须在 assets 就绪后）
```

## EEX 格式逆向笔记（`.eex`）

- 文件 = 头部 + 单位属性流 + `HEX`段标签 + gbk 剧本文本。
- 单位记录是「类型-值」属性流：`类型(u16) 值`，其中 `type 0x04` 值为 u32，其余多为 u16。
- 已确认：**`type 0x02`=单位 id**、**`type 0x04` 连续两值=坐标(x,y)**；记录间大间隙分隔敌我阵营段。
- 待解：`type 0x2b/3e/45/07` 等属性语义（非等级）、地图地形数据。
- 段标签带 `HEX` 前缀（如 `HEX我军设定`），是制作时的结构注释，非游戏内容。
