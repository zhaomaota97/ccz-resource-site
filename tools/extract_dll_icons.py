# -*- coding: utf-8 -*-
"""从 KOEI 的 *icon.dll (标准 PE 资源) 提取 RT_BITMAP 图标为 PNG。"""
import struct, os, io as _io
from PIL import Image

def extract(dll_name, out_sub, magenta_transparent=True):
    data = open(f'CCZ-master/{dll_name}', 'rb').read()
    pe = struct.unpack('<I', data[0x3c:0x40])[0]
    nsec = struct.unpack('<H', data[pe+6:pe+8])[0]
    opt  = struct.unpack('<H', data[pe+20:pe+22])[0]
    secoff = pe+24+opt
    rva=ptr=None
    for i in range(nsec):
        so = secoff+i*40
        if data[so:so+8].rstrip(b'\x00')==b'.rsrc':
            rva = struct.unpack('<I', data[so+12:so+16])[0]
            ptr = struct.unpack('<I', data[so+20:so+24])[0]
    base = ptr
    def rdir(off):
        nn = struct.unpack('<H', data[off+12:off+14])[0]
        ni = struct.unpack('<H', data[off+14:off+16])[0]
        return [(struct.unpack('<I',data[off+16+i*8:off+20+i*8])[0],
                 struct.unpack('<I',data[off+20+i*8:off+24+i*8])[0]) for i in range(nn+ni)]

    # 找 type=2 (RT_BITMAP)
    bmp_dir = None
    for tid, toff in rdir(base):
        if tid == 2: bmp_dir = base + (toff & 0x7fffffff)
    if bmp_dir is None:
        print(f'{dll_name}: 无 RT_BITMAP'); return []

    out = f'ccz-resource-site/assets/images/{out_sub}'
    os.makedirs(out, exist_ok=True)
    ids = []
    for res_id, roff in rdir(bmp_dir):                 # level2: 资源 ID
        l3 = rdir(base + (roff & 0x7fffffff))          # level3: language
        de = base + (l3[0][1] & 0x7fffffff)            # data entry
        d_rva = struct.unpack('<I', data[de:de+4])[0]
        d_sz  = struct.unpack('<I', data[de+4:de+8])[0]
        dib = data[d_rva-rva+ptr : d_rva-rva+ptr+d_sz]
        # DIB -> BMP 文件
        biSize  = struct.unpack('<I', dib[0:4])[0]
        bitcnt  = struct.unpack('<H', dib[14:16])[0]
        clrused = struct.unpack('<I', dib[32:36])[0]
        if clrused == 0 and bitcnt <= 8: clrused = 1 << bitcnt
        offbits = 14 + biSize + clrused*4
        fh = b'BM' + struct.pack('<IHHI', 14+len(dib), 0, 0, offbits)
        img = Image.open(_io.BytesIO(fh + dib)).convert('RGBA')
        if magenta_transparent:
            px = img.load()
            for y in range(img.height):
                for x in range(img.width):
                    r,g,b,a = px[x,y]
                    if r>240 and g<16 and b>240: px[x,y] = (0,0,0,0)
        img.save(f'{out}/{res_id:03d}.png')
        ids.append(res_id)
    print(f'{dll_name}: 提取 {len(ids)} 个 -> {out_sub}/  资源ID范围 [{min(ids)}..{max(ids)}]  尺寸 {img.width}x{img.height}')
    return ids

if __name__ == '__main__':
    extract('Mgcicon.dll', 'magic_icon')
    extract('Itemicon.dll', 'itemicon')
    extract('Cmdicon.dll', 'cmdicon')
