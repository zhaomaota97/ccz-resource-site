# -*- coding: utf-8 -*-
"""扫描 assets/images 各目录，生成 data/manifest.json，供 index.html 动态生成画廊。"""
import os, re, json
from PIL import Image

IMG = "ccz-resource-site/assets/images"
OUT = "ccz-resource-site/data/manifest.json"

LABELS = {
    'face':'头像 (Face.e5)','item':'物品图标 (Item.e5)','itemicon':'物品图标 (Itemicon.dll)',
    'pmapobj':'武将R形象 (Pmapobj.e5)','unit_atk':'单位攻击动画','unit_mov':'单位移动动画','unit_spc':'单位特技动画',
    'scene':'剧情/战斗场景 (Hm)','mmap':'大地图 (Mmap)','smlmap':'小地图 (Smlmap)',
    'meff':'法术特效 (Meff)','mcall':'战斗演出 (Mcall)','gate':'关口/城门 (Gate)',
    'logo':'Logo / 标题','weather':'天气 (Weather)','mark':'地图标记 (Mark)','uselect':'单位选择条 (U_select)',
    'misc':'其它背景','hitarea':'攻击/射程范围 (Hitarea)','effarea':'效果范围 (Effarea)',
    'magic_icon':'法术图标 (Mgcicon.dll)','cmdicon':'命令图标 (Cmdicon.dll)',
}
# 展示顺序（未列出的排末尾）
ORDER = ['face','pmapobj','unit_atk','unit_mov','unit_spc','item','itemicon','magic_icon',
         'meff','mcall','scene','mmap','smlmap','gate','weather','logo','mark','uselect',
         'cmdicon','hitarea','effarea','misc']

def natkey(fn): return [int(x) for x in re.findall(r'\d+', fn)]

galleries = []
for d in sorted(os.listdir(IMG)):
    p = os.path.join(IMG, d)
    if not os.path.isdir(p): continue
    files = sorted([f for f in os.listdir(p) if f.endswith('.png')], key=natkey)
    if not files: continue
    w, h = Image.open(os.path.join(p, files[0])).size
    galleries.append({"key":d, "dir":d, "label":LABELS.get(d, d), "w":w, "h":h, "count":len(files), "files":files})

galleries.sort(key=lambda g: ORDER.index(g['key']) if g['key'] in ORDER else 999)

# 音频
AUDIO_LABELS = {'bgm':'背景音乐 (SoundTrk)', 'se':'音效 (Se)'}
AUDIO = "ccz-resource-site/assets/audio"
audio = []
for d in ['bgm','se']:
    pth = os.path.join(AUDIO, d)
    if not os.path.isdir(pth): continue
    files = sorted([f for f in os.listdir(pth) if f.endswith(('.mp3','.wav'))], key=natkey)
    if files: audio.append({"key":d, "label":AUDIO_LABELS[d], "dir":f"audio/{d}", "count":len(files), "files":files})

# 视频
VLABEL = {'open.mp4':'开场动画', 'logo.mp4':'Logo 动画', 'press.mp4':'宣传/演示', 'end.mp4':'结尾动画'}
VIDEO = "ccz-resource-site/assets/video"
video = []
if os.path.isdir(VIDEO):
    for f in sorted([f for f in os.listdir(VIDEO) if f.endswith('.mp4')]):
        video.append({"file":f, "label":VLABEL.get(f, f)})

json.dump({"galleries":galleries, "audio":audio, "video":video}, open(OUT,'w',encoding='utf-8'), ensure_ascii=False)
print(f"已写入 {OUT}")
for g in galleries: print(f"  {g['key']:12s} {g['count']:4d} 张  {g['w']}x{g['h']}  {g['label']}")
for a in audio: print(f"  [audio] {a['key']:4s} {a['count']:3d} 个  {a['label']}")
for v in video: print(f"  [video] {v['file']}  {v['label']}")
