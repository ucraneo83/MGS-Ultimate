"""Read files from an MGS1 disc image (2352-byte sectors) without changing it.

    py -3 mgs_disc.py <disc.bin> [<file> <output>]
"""
import struct
import sys


class Disc:
    def __init__(self, path):
        self.f = open(path, 'rb')
        root = self.sector(16)[156:190]
        self.files = {}
        self.walk('', struct.unpack_from('<I', root, 2)[0], struct.unpack_from('<I', root, 10)[0])

    def sector(self, lba):
        self.f.seek(lba * 2352 + 24)
        return self.f.read(2048)

    def walk(self, prefix, lba, size):
        for s in range(lba, lba + (size + 2047) // 2048):
            data, at = self.sector(s), 0
            while at < 2048 and data[at]:
                name = data[at + 33:at + 33 + data[at + 32]]
                where, length = struct.unpack_from('<I', data, at + 2)[0], struct.unpack_from('<I', data, at + 10)[0]
                if name not in (b'\0', b'\1'):
                    path = prefix + '/' + name.decode().split(';')[0]
                    if data[at + 25] & 2:
                        self.walk(path, where, length)
                    else:
                        self.files[path] = (where, length)
                at += data[at]

    def read(self, path):
        lba, size = self.files[path]
        self.f.seek(lba * 2352)
        raw = self.f.read((size + 2047) // 2048 * 2352)
        return b''.join(raw[i + 24:i + 2072] for i in range(0, len(raw), 2352))[:size]


if __name__ == '__main__':
    disc = Disc(sys.argv[1])
    if len(sys.argv) > 3:
        open(sys.argv[3], 'wb').write(disc.read(sys.argv[2]))
    else:
        for path, (lba, size) in disc.files.items():
            print(f'{lba:7} {size:10} {path}')
