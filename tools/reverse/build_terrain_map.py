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
