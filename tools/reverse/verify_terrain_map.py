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
