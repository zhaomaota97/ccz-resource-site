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
