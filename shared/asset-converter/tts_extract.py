"""Unpack one group of The Twin Snakes' stage.dat from a GameCube image (plain or NKit ISO).

    py -3 tts_extract.py <image> <group> <output folder>

The container layout follows the notes in gminustwo/mgs-snakes (MIT), src/runtime/character_swap.cpp.
"""
import struct
import sys
import zlib
from pathlib import Path


def find_file(f, wanted):
    f.seek(0x424)
    off, size = struct.unpack('>II', f.read(8))
    f.seek(off)
    fst = f.read(size)
    count = struct.unpack_from('>I', fst, 8)[0]
    names = fst[count * 12:]
    for i in range(1, count):
        a, b, c = struct.unpack_from('>III', fst, i * 12)
        start = a & 0xFFFFFF
        if not a >> 24 and names[start:names.index(b'\0', start)] == wanted.encode():
            return b, c
    raise SystemExit(f'{wanted} not found')


def main():
    image, group, out = sys.argv[1], sys.argv[2], Path(sys.argv[3])
    out.mkdir(parents=True, exist_ok=True)
    with open(image, 'rb') as f:
        base, size = find_file(f, 'stage.dat')
        f.seek(base)
        head = f.read(0x1000)
        table = {}
        for i in range(struct.unpack_from('>H', head, 8)[0]):
            name, sector = struct.unpack_from('>8sI', head, 16 + i * 12)
            table[name.rstrip(b'\0').decode('ascii', 'replace')] = sector * 0x800
        if group not in table:
            raise SystemExit(f'no group {group}; there are: ' + ' '.join(sorted(table)))
        f.seek(base + table[group])
        directory = f.read(0x1000)
        entries = min(struct.unpack_from('>I', directory)[0], (0x1000 - 4) // 8)
        page = None
        for i in range(entries):
            ident, value = struct.unpack_from('>II', directory, 4 + i * 8)
            kind = ident >> 24
            if ident == 0x7F000000 and page:
                f.seek(base + table[group] + 0x800 + page['off'])
                data = zlib.decompress(f.read(page['packed']))
                assert len(data) == page['size'], 'page size mismatch'
                files = page['files'] + [(None, page['size'])]
                for (fid, start), (_, end) in zip(files, files[1:]):
                    (out / f'{fid:08X}.bin').write_bytes(data[start:end])
                    print(f'{fid:08X} {end - start:9}  {data[start:start + 16].hex()}')
                page = None
            elif kind == 0x7F:
                page = {'size': value, 'files': []}
            elif kind == 0x7E:
                page.update(packed=ident & 0xFFFFFF, off=value)
            elif page is not None and kind < 26:
                page['files'].append((ident, value))


if __name__ == '__main__':
    main()
