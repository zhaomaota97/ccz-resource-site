# -*- coding: utf-8 -*-
"""把『全部图片』bmp 包批量转 PNG 导入 assets/images（0-based 命名，保留调色板+透明）。"""
import os, re
from PIL import Image

SRC = r"C:/Users/Ning/Desktop/全部图片"
DST = "ccz-resource-site/assets/images"

# 资源前缀 -> 目标子目录
TYPE_DIR = {
    'Face':'face','Item':'item','Pmapobj':'pmapobj',
    'Unit_atk':'unit_atk','Unit_mov':'unit_mov','Unit_spc':'unit_spc',
    'HM':'scene','Mmap':'mmap','Smlmap':'smlmap','Meff':'meff',
    'Gate':'gate','Logo':'logo','Weather':'weather','Mark':'mark',
    'U_select':'uselect','Hitarea':'hitarea','Effarea':'effarea',
    '(num)':'misc',
}
pat_p = re.compile(r'^(.+?)_(\d+)-(\d+)\.bmp$')   # 有前缀
pat_n = re.compile(r'^(\d+)-(\d+)\.bmp$')         # 纯数字

def find_transparency(im):
    """P 模式图：找调色板里的洋红(透明键)索引"""
    pal = im.getpalette()
    if not pal: return None
    for i in range(len(pal)//3):
        r,g,b = pal[i*3:i*3+3]
        if r>240 and g<16 and b>240: return i
    return None

def save_png(src_path, dst_path):
    im = Image.open(src_path)
    os.makedirs(os.path.dirname(dst_path), exist_ok=True)
    t = find_transparency(im) if im.mode=='P' else None
    if t is not None: im.save(dst_path, transparency=t)
    else: im.save(dst_path)

counts = {}
skipped = []
for f in os.listdir(SRC):
    if not f.endswith('.bmp'): continue
    m = pat_p.match(f)
    if m:
        pref, idx = m.group(1), int(m.group(2))
    else:
        m = pat_n.match(f)
        if not m: skipped.append(f); continue
        pref, idx = '(num)', int(m.group(1))

    if pref.startswith('Mcall'):              # Mcall00..08 -> mcall/{组}_{编号}
        dst = f"{DST}/mcall/{pref[5:]}_{idx-1:03d}.png"; key='mcall'
    elif pref in TYPE_DIR:
        dst = f"{DST}/{TYPE_DIR[pref]}/{idx-1:03d}.png"; key=TYPE_DIR[pref]
    else:
        skipped.append(f); continue
    save_png(os.path.join(SRC,f), dst)
    counts[key] = counts.get(key,0)+1

print("导入完成，各目录 PNG 数:")
for k in sorted(counts): print(f"  {k}: {counts[k]}")
if skipped: print("跳过(未识别命名):", skipped[:10], f"... 共{len(skipped)}")
