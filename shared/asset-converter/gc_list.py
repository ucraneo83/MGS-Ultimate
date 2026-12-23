"""List the files of a GameCube image (plain or NKit ISO): offset, size, path.

    py -3 gc_list.py <image>
"""
import struct
import sys

with open(sys.argv[1], 'rb') as f:
    head = f.read(0x440)
    off, size = struct.unpack_from('>II', head, 0x424)
    f.seek(off)
    fst = f.read(size)
count = struct.unpack_from('>I', fst, 8)[0]
names = fst[count * 12:]
stack = [('', count)]
for i in range(1, count):
    while i >= stack[-1][1]:
        stack.pop()
    a, b, c = struct.unpack_from('>III', fst, i * 12)
    start = a & 0xFFFFFF
    name = stack[-1][0] + names[start:names.index(b'\0', start)].decode('ascii', 'replace')
    if a >> 24:
        stack.append((name + '/', c))
    else:
        print(f'{b:#012x} {c:12} {name}')
