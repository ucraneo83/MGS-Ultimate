"""List every film of MGS1: number, sector in DEMO.DAT, length, the stages whose script plays it.

    py -3 film_table.py <disc 1 .bin> [<disc 2 .bin>] <output .json>

STAGE.DIR starts with u32 bytes of the table, then 12 bytes per stage: name[8], u32 sector. A stage starts with u16, u16, then
8 bytes per file: u16 id, char kind, char type, u32 size (kind 'c': offset in a common block, closed by type 0xFF). Blocks lie on
sector borders. Type 'g' is a script; films are started by command A242: 60 <size> A2 42 ... 50 73 06 0A <u32 big-endian sector>.
"""
import json
import struct
import sys

import mgs_disc
import mgs_stream


def stages(disc):
    lba, size = disc.files['/MGS/STAGE.DIR']
    raw = b''.join(disc.sector(lba + i) for i in range((size + 2047) // 2048))
    table = [(raw[at:at + 8].rstrip(b'\0').decode(), struct.unpack_from('<I', raw, at + 8)[0] * 2048)
             for at in range(4, 4 + struct.unpack_from('<I', raw)[0], 12)]
    table = sorted((x for x in table if x[0]), key=lambda x: x[1])
    for (name, start), (_, end) in zip(table, table[1:] + [('', len(raw))]):
        yield name, raw[start:end]


def scripts(data):
    at, block = 2048, []
    for i in range(4, 2048, 8):
        ident, kind, form, size = struct.unpack_from('<HccI', data, i)
        if ident == 0 and kind == b'\0':
            return
        if kind == b'c' and form != b'\xff':
            block.append((form, at + size))
            continue
        if kind == b'c':
            ends = [start for _, start in block[1:]] + [at + size]
            for (inner, start), end in zip(block, ends):
                if inner == b'g':
                    yield data[start:end]
            block = []
        at += (size + 2047) // 2048 * 2048


def main():
    out = {}
    for number, path in enumerate(sys.argv[1:-1], 1):
        disc = mgs_disc.Disc(path)
        lba, size = disc.files['/MGS/DEMO.DAT']
        demo = b''.join(disc.sector(lba + i) for i in range((size + 2047) // 2048))
        films = {}
        for i, (at, chunks) in enumerate(mgs_stream.streams(demo)):
            films[at // 2048] = out[f'{number}.{i}'] = dict(sector=at // 2048, frames=sum(k == 5 for k, _, _ in chunks), stages=[])
        for name, data in stages(disc):
            for script in scripts(data):
                at = script.find(b'\x50\x73\x06\x0a')
                while at >= 0:
                    film = films.get(struct.unpack_from('>I', script, at + 4)[0])
                    if film and name not in film['stages']:
                        film['stages'].append(name)
                    at = script.find(b'\x50\x73\x06\x0a', at + 1)
    with open(sys.argv[-1], 'w', encoding='utf-8') as f:
        json.dump(out, f, indent=0)
    print(len(out), 'films,', sum(not x['stages'] for x in out.values()), 'without a stage')


if __name__ == '__main__':
    main()
