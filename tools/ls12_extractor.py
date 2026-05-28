"""
LS12/LS11 格式 e5 文件解包工具
基于轩辕春秋论坛的格式描述和 KOEI LZ77 变体算法

文件结构:
- 0-15: 文件头 (16字节, "Ls12            ")
- 16-271: 字典 (256字节)
- 272+: N组控制信息, 每组12字节 (压缩后长度[4], 原始长度[4], 数据偏移[4])
- Big Endian 字节序
"""

import struct
import os
import sys


def read_be_uint32(data, offset):
    """读取 Big Endian 无符号 32 位整数"""
    return struct.unpack('>I', data[offset:offset+4])[0]


def ls11_decompress(compressed_data, dictionary, expected_size):
    """
    LS11/LS12 解压算法 (LZSS 变体)

    LS11 的解压逻辑:
    - 使用一个 256 字节的字典作为初始滑动窗口
    - 逐位读取 flag 字节
    - flag bit = 1: 直接输出一个字节 (literal)
    - flag bit = 0: 读取2字节作为 (offset, length) 引用字典窗口中的数据

    字典在解压过程中不断更新 (滑动窗口)
    """
    output = bytearray()
    dict_buf = bytearray(dictionary)  # 256 字节的滑动窗口
    dict_size = 256
    dict_pos = 0  # 字典写入位置

    src_pos = 0
    src_len = len(compressed_data)

    while len(output) < expected_size and src_pos < src_len:
        # 读取 flag 字节
        if src_pos >= src_len:
            break
        flag_byte = compressed_data[src_pos]
        src_pos += 1

        for bit in range(8):
            if len(output) >= expected_size:
                break
            if src_pos >= src_len:
                break

            if flag_byte & (1 << bit):
                # flag bit = 1: literal byte
                byte_val = compressed_data[src_pos]
                src_pos += 1
                output.append(byte_val)
                # 更新字典
                dict_buf[dict_pos] = byte_val
                dict_pos = (dict_pos + 1) % dict_size
            else:
                # flag bit = 0: back-reference (offset, length)
                if src_pos + 1 >= src_len:
                    break
                b1 = compressed_data[src_pos]
                b2 = compressed_data[src_pos + 1]
                src_pos += 2

                # 解析 offset 和 length
                # 常见 LZSS 格式: 12位offset + 4位length, 或 8位offset + 8位length
                # 尝试多种格式
                offset = b1 | ((b2 & 0xF0) << 4)
                length = (b2 & 0x0F) + 3

                for i in range(length):
                    if len(output) >= expected_size:
                        break
                    idx = (offset + i) % dict_size
                    byte_val = dict_buf[idx]
                    output.append(byte_val)
                    # 更新字典
                    dict_buf[dict_pos] = byte_val
                    dict_pos = (dict_pos + 1) % dict_size

    return bytes(output)


def ls11_decompress_v2(compressed_data, dictionary, expected_size):
    """
    LS11/LS12 解压算法变体 2
    另一种常见的 KOEI LZSS 变体:
    - 8位 offset + 4位 length (最小匹配 2)
    """
    output = bytearray()
    dict_buf = bytearray(dictionary)
    dict_size = 256
    dict_pos = 0

    src_pos = 0
    src_len = len(compressed_data)

    while len(output) < expected_size and src_pos < src_len:
        if src_pos >= src_len:
            break
        flag_byte = compressed_data[src_pos]
        src_pos += 1

        for bit in range(8):
            if len(output) >= expected_size:
                break
            if src_pos >= src_len:
                break

            if flag_byte & (1 << bit):
                byte_val = compressed_data[src_pos]
                src_pos += 1
                output.append(byte_val)
                dict_buf[dict_pos] = byte_val
                dict_pos = (dict_pos + 1) % dict_size
            else:
                if src_pos + 1 >= src_len:
                    break
                b1 = compressed_data[src_pos]
                b2 = compressed_data[src_pos + 1]
                src_pos += 2

                offset = b1
                length = (b2 >> 4) + 2

                for i in range(length):
                    if len(output) >= expected_size:
                        break
                    idx = (offset + i) % dict_size
                    byte_val = dict_buf[idx]
                    output.append(byte_val)
                    dict_buf[dict_pos] = byte_val
                    dict_pos = (dict_pos + 1) % dict_size

    return bytes(output)


def ls11_decompress_v3(compressed_data, dictionary, expected_size):
    """
    LS11/LS12 解压算法变体 3
    基于叶落秋寒的描述: "一个数值由两部分组成，前一部分是由前导的1开头"
    可能是: 先读取一个变长编码的长度，然后是 offset
    """
    output = bytearray()
    dict_buf = bytearray(dictionary)
    dict_size = 256
    dict_pos = 0

    src_pos = 0
    src_len = len(compressed_data)

    while len(output) < expected_size and src_pos < src_len:
        if src_pos >= src_len:
            break
        flag_byte = compressed_data[src_pos]
        src_pos += 1

        for bit in range(8):
            if len(output) >= expected_size:
                break
            if src_pos >= src_len:
                break

            if flag_byte & (1 << bit):
                byte_val = compressed_data[src_pos]
                src_pos += 1
                output.append(byte_val)
                dict_buf[dict_pos] = byte_val
                dict_pos = (dict_pos + 1) % dict_size
            else:
                if src_pos >= src_len:
                    break
                # 尝试变长编码
                code = 0
                while src_pos < src_len:
                    b = compressed_data[src_pos]
                    src_pos += 1
                    code = (code << 7) | (b & 0x7F)
                    if not (b & 0x80):
                        break

                offset = code >> 4
                length = (code & 0x0F) + 2

                if length < 2:
                    length = 2

                for i in range(length):
                    if len(output) >= expected_size:
                        break
                    idx = (offset + i) % dict_size
                    byte_val = dict_buf[idx]
                    output.append(byte_val)
                    dict_buf[dict_pos] = byte_val
                    dict_pos = (dict_pos + 1) % dict_size

    return bytes(output)


def analyze_ls12(filepath):
    """分析 LS12 文件结构"""
    with open(filepath, 'rb') as f:
        data = f.read()

    file_size = len(data)
    print(f"文件: {os.path.basename(filepath)}")
    print(f"大小: {file_size} 字节")
    print()

    header = data[0:16]
    print(f"文件头: {header}")
    print()

    dictionary = data[16:272]
    print(f"字典 (前32字节): {dictionary[:32].hex()}")
    print()

    first_comp = read_be_uint32(data, 272)
    first_orig = read_be_uint32(data, 276)
    first_offset = read_be_uint32(data, 280)

    print(f"第一个条目:")
    print(f"  压缩长度: {first_comp}")
    print(f"  原始长度: {first_orig}")
    print(f"  数据偏移: {first_offset}")
    print()

    if first_offset <= file_size and first_offset > 272:
        num_entries = (first_offset - 272) // 12
        print(f"条目数: {num_entries}")
        print()

        for i in range(num_entries):
            pos = 272 + i * 12
            c_len = read_be_uint32(data, pos)
            o_len = read_be_uint32(data, pos + 4)
            d_off = read_be_uint32(data, pos + 8)
            print(f"  [{i:4d}] 压缩={c_len:8d}  原始={o_len:8d}  偏移={d_off:10d}")

        print()
        total_comp = sum(read_be_uint32(data, 272+i*12) for i in range(num_entries))
        total_orig = sum(read_be_uint32(data, 272+i*12+4) for i in range(num_entries))
        print(f"总压缩数据: {total_comp} 字节")
        print(f"总原始数据: {total_orig} 字节")
        print(f"压缩率: {total_comp/total_orig*100:.1f}%")
    else:
        print("数据偏移不合理")


def extract_and_decompress(filepath, output_dir=None):
    """解包并尝试解压 LS12 文件"""
    with open(filepath, 'rb') as f:
        data = f.read()

    file_size = len(data)
    dictionary = data[16:272]

    if output_dir is None:
        output_dir = os.path.splitext(filepath)[0] + "_extracted"
    os.makedirs(output_dir, exist_ok=True)

    first_offset = read_be_uint32(data, 280)
    if first_offset <= file_size and first_offset > 272:
        num_entries = (first_offset - 272) // 12
    else:
        print("无法确定条目数")
        return

    print(f"解包 {num_entries} 个条目到 {output_dir}")
    print()

    for i in range(num_entries):
        pos = 272 + i * 12
        comp_len = read_be_uint32(data, pos)
        orig_len = read_be_uint32(data, pos + 4)
        data_offset = read_be_uint32(data, pos + 8)

        comp_data = data[data_offset:data_offset + comp_len]

        # 保存压缩数据
        comp_path = os.path.join(output_dir, f"entry_{i:04d}_compressed.bin")
        with open(comp_path, 'wb') as f:
            f.write(comp_data)

        # 尝试多种解压算法
        for algo_name, algo_func in [
            ("v1", ls11_decompress),
            ("v2", ls11_decompress_v2),
            ("v3", ls11_decompress_v3),
        ]:
            try:
                decompressed = algo_func(comp_data, dictionary, orig_len)
                if len(decompressed) == orig_len:
                    out_path = os.path.join(output_dir, f"entry_{i:04d}_{algo_name}.bin")
                    with open(out_path, 'wb') as f:
                        f.write(decompressed)
                    print(f"  [{i:4d}] {algo_name} 解压成功: {comp_len} -> {len(decompressed)} 字节")

                    # 检查解压后的数据是否看起来像有效内容
                    if len(decompressed) >= 4:
                        header_hex = decompressed[:4].hex()
                        print(f"         解压后头部: {header_hex}")
                    break
                else:
                    print(f"  [{i:4d}] {algo_name} 解压不完整: 期望 {orig_len}, 得到 {len(decompressed)}")
            except Exception as e:
                print(f"  [{i:4d}] {algo_name} 解压失败: {e}")

    print(f"\n完成。文件保存到 {output_dir}")


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("用法: python ls12_extractor.py <e5文件路径> [--extract]")
        print("  默认: 分析文件结构")
        print("  --extract: 解包并尝试解压")
        sys.exit(1)

    filepath = sys.argv[1]

    if not os.path.exists(filepath):
        print(f"文件不存在: {filepath}")
        sys.exit(1)

    if '--extract' in sys.argv:
        extract_and_decompress(filepath)
    else:
        analyze_ls12(filepath)
