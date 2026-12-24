"""List the models which each film of The Twin Snakes puts on stage: the way to find the counterpart of an original.

    py -3 film_cast.py <disc 1 image> [disc 2 image]

demo.dat holds the films one after another, each from a 0x800 border: records of u32 kind, u32 size. The record of
kind 2 which holds a zlib stream (after u32 length, u32 packed size) is the setup: entries of u32 kind, u32 size, ...
An entry 0x80000004 puts a model on stage; its id is the word at 0x1C, the group is any of stage.dat that has it.
"""
import collections
import struct
import sys
import zlib

from tts_extract import Disc, find_file


def owners(disc):
    """Model id -> groups which hold it."""
    out = {}
    for name, at in disc.table.items():
        disc.f.seek(disc.base + at)
        head = disc.f.read(0x1000)
        for i in range(min(struct.unpack_from('>I', head)[0], 511)):
            ident = struct.unpack_from('>I', head, 4 + i * 8)[0]
            if ident >> 24 == 0x0A:
                out.setdefault(ident, []).append(name)
    return out


def films(image):
    """For each film: how many records it has and its models in order of appearance."""
    with open(image, 'rb') as f:
        at, size = find_file(f, 'demo.dat')
        f.seek(at)
        d = f.read(size)
    starts = [a for a in range(0, size, 0x800) if struct.unpack_from('>4I', d, a) == (16, 16, 0, 2)]
    for start, end in zip(starts, starts[1:] + [size]):
        p, records, cast = start, 0, collections.OrderedDict()
        while p + 16 <= end:
            kind, length = struct.unpack_from('>II', d, p)
            if length == 0 or p + length > end:
                break
            if kind == 2:
                records += 1
                b = d[p + 16:p + length]
                if b[:3] != b'\x80\0\0':
                    try:
                        b = zlib.decompressobj().decompress(b[8:])
                    except zlib.error:  # movement, not a setup
                        b = b''
                q = 0
                while q + 16 <= len(b):
                    entry, room = struct.unpack_from('>II', b, q)
                    if room < 16 or q + room > len(b):
                        break
                    if entry == 0x80000004:
                        cast[struct.unpack_from('>I', b, q + 0x1C)[0]] = None
                    q += room
            p += length
        yield records, list(cast)


if __name__ == '__main__':
    for number, image in enumerate(sys.argv[1:], 1):
        held = owners(Disc(image))
        for i, (records, cast) in enumerate(films(image)):
            print(f'disc {number} film {i}: {records} records; ' + ' '.join(f'{x:08X}({held.get(x, ["?"])[0]})' for x in cast))
