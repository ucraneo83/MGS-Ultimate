"""Compare the captured pictures of two launch_check.py runs, frame by frame: compare_pictures.py <run A> <run B>"""
import re
import sys
import zlib
from pathlib import Path


def rows(png):
    data, at, body = png.read_bytes(), 8, b''
    while at < len(data):
        size, kind = int.from_bytes(data[at:at + 4], 'big'), data[at + 4:at + 8]
        if kind == b'IHDR':
            width = int.from_bytes(data[at + 8:at + 12], 'big')
        if kind == b'IDAT':
            body += data[at + 8:at + 8 + size]
        at += size + 12
    return width, zlib.decompress(body)  # launch_check.py writes filter 0 only


def shots(run):
    return {int(m[1]): p for p in (Path(run) / 'gpu').rglob('*.png') if (m := re.match(r'frame-(\d+)-present', p.name))}


a, b = shots(sys.argv[1]), shots(sys.argv[2])
same = 0
for frame in sorted(a.keys() & b.keys()):
    (_, x), (_, y) = rows(a[frame]), rows(b[frame])
    if x == y:
        same += 1
        continue
    diff = [abs(p - q) for p, q in zip(x, y)]
    print(f'  frame {frame}: {sum(d > 0 for d in diff) / len(diff):.3%} of values differ, largest {max(diff)}, mean {sum(diff) / len(diff):.4f}')
print(f'{sys.argv[1]} vs {sys.argv[2]}: {same} of {len(a.keys() & b.keys())} common frames identical')
