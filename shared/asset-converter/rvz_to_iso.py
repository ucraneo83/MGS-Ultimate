"""Unpack a GameCube RVZ image (Dolphin's format, zstd) to a plain ISO.

    py -3 rvz_to_iso.py <image.rvz> <image.iso> [keep-going]

Every file of the game comes out byte for byte. The random filler between the files, which RVZ stores only as a
seed, is written as zeros, so the checksum of the ISO is not that of a raw dump. Needs Python 3.14 or later.
A damaged block stops it; with keep-going, that block is written as zeros and its place on the disc is listed.
"""
import hashlib
import struct
import sys
from compression import zstd
from concurrent.futures import ThreadPoolExecutor

JUNK = 0x80000000


def unpack(data):
    """Undo RVZ packing: runs of real bytes, and seeds of filler."""
    out, p = bytearray(), 0
    while p < len(data):
        size = struct.unpack_from('>I', data, p)[0]
        p += 4
        if size & JUNK:
            out += bytes(size & ~JUNK)
            p += 68
        else:
            out += data[p:p + size]
            p += size
    return bytes(out)


def main(source, target, keep_going=''):
    with open(source, 'rb') as f:
        head = f.read(0x48)
        magic, _, _, size2, sha2, iso_size, file_size, sha1 = struct.unpack('>4sIII20sQQ20s', head)
        assert magic == b'RVZ\x01' and hashlib.sha1(head[:0x34]).digest() == sha1, 'not an RVZ image, or a damaged one'
        second = f.read(size2)
        assert hashlib.sha1(second).digest() == sha2, 'damaged header'
        assert f.seek(0, 2) == file_size, 'incomplete file'
        kind, method, _, chunk = struct.unpack_from('>4I', second)
        assert kind == 1 and method == 5, 'only GameCube images packed with zstd'
        disc_head = second[16:144]
        raws, raw_off, raw_size, groups, group_off, group_size = struct.unpack_from('>IQIIQI', second, 144 + 36)

        def table(off, size):
            f.seek(off)
            return zstd.decompress(f.read(size))

        raw, group = table(raw_off, raw_size), table(group_off, group_size)
        assert len(raw) == raws * 24 and len(group) == groups * 12

        def block(job):
            data, packed, length = job
            if packed is None:
                return data
            try:
                data = zstd.decompress(data) if packed[0] else data
                data = unpack(data) if packed[1] else data
                if len(data) != length:
                    raise ValueError(f'{len(data)} bytes instead of {length}')
            except (zstd.ZstdError, ValueError, struct.error):
                if not keep_going:
                    raise
                return None
            return data

        def jobs(first, count, length):
            for g in range(count):
                off, size, packed = struct.unpack_from('>III', group, (first + g) * 12)
                want = min(chunk, length - g * chunk)
                if not size & ~JUNK:
                    yield bytes(want), None, want
                    continue
                f.seek(off * 4)
                yield f.read(size & ~JUNK), (size & JUNK, packed), want

        with open(target, 'xb') as out, ThreadPoolExecutor(5) as pool:
            out.truncate(iso_size)
            for r in range(raws):
                off, length, first, count = struct.unpack_from('>QQII', raw, r * 24)
                length, off = length + off % 0x8000, off - off % 0x8000
                todo, position = jobs(first, count, length), off
                while batch := [j for _, j in zip(range(256), todo)]:
                    for job, data in zip(batch, pool.map(block, batch)):
                        if data is None:
                            print(f'damaged: {job[2]} bytes at {position:#x}')
                            data = bytes(job[2])
                        out.seek(position)
                        out.write(data)
                        position += len(data)
                assert position == off + length
            out.seek(0)
            out.write(disc_head)
    print(f'{iso_size} bytes, {disc_head[:6].decode()}, disc {disc_head[6] + 1}')


if __name__ == '__main__':
    main(*sys.argv[1:])
