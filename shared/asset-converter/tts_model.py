"""Read a Twin Snakes character: skeleton, skinned triangles and textures (standard library only).

Layout worked out from the owner's disc; the position, normal and UV pools were first described by kmy2obj.
All numbers are big-endian. Positions are in the model's rest pose. Triangles come out counter-clockwise from outside. KMY ('k', 0x0A......):
  0x04 bones, 0x08 meshes, 0x0C texture archive id, 0x40 u16 counts (?, positions, normals, uvs),
  0x4C offsets (bone blends, positions, normals, uvs) and 0x5C the base every offset is relative to.
  0x60 bones x 0x40: u32 0, s32 parent, f32[3] local, f32[3] world, f32[4] box low, f32[4] box high.
  base + u32 at base+0x10 (0x14, more in rooms): meshes (u16 at 0x3E) x 0x48: f32[3] at 0x20 local and 0x2C world, u16 groups, u16 bone, ..., u32 groups offset.
  group x 0x24: u32 flags, u32 texture ids (relief, colour, gloss), u16 strips, u16 positions, u32 node table (u16 uv index each), 0, 3, u32 strips.
  strip x 0x20: u32 position, node, normal, tangent, tangent, palette and palette-index lists, u16 corners, u16 palette size.
  A bone blend is 8 bytes: u8[4] weights, u8[4] bones (bone 255: unused); used weights add up to 128.
Texture archive ('t', 0x13......): 0x10 count, 0x18 offset of a TPL file, 0x20 records x 0x80 (0x10 id, 0x1C image).
"""
import struct
from pathlib import Path


class Model:
    def __init__(self, path):
        d = self.data = path if isinstance(path, bytes) else Path(path).read_bytes()
        at = lambda o, f: struct.unpack_from('>' + f, d, o)
        bones, meshes, self.archive = at(4, '3I')
        _, npos, nnrm, nuv = at(0x40, '4H')
        blends, pos, nrm, uv, base = at(0x4C, '5I')
        self.bones = []
        for i in range(bones):
            o = 0x60 + i * 0x40
            self.bones.append({'parent': at(o + 4, 'i')[0], 'local': at(o + 8, '3f'), 'world': at(o + 20, '3f')})
        P = [at(base + pos + i * 6, '3h') for i in range(npos)]
        N = [at(base + nrm + i * 3, '3b') for i in range(nnrm)]
        T = [at(base + uv + i * 4, '2h') for i in range(nuv)]
        self.groups = []
        table_at, meshes = at(base + 0x10, 'I')[0], at(0x3E, 'H')[0]  # rooms have a list of nodes before the meshes
        for m in range(meshes):
            o = base + table_at + m * 0x48
            groups, bone = at(o + 0x38, 'Hh')
            table = at(o + 0x44, 'I')[0] + base
            for g in range(groups):
                e = table + g * 0x24
                w = at(e, '4I')
                strips, _, nodetable = at(e + 0x10, 'HHI')
                first = at(e + 0x20, 'I')[0] + base
                corners, triangles, seen = [], [], {}
                for s in range(strips):
                    r = at(first + s * 0x20, '7I2H')
                    n, size = r[7], r[8]
                    row = lambda k, c=n: at(base + r[k], f'{c}H')
                    pi = row(0)  # a missing list is the same as that of the positions
                    ti = row(1) if r[1] else pi
                    ni = row(2) if r[2] else pi if max(pi) < nnrm else None
                    palette, which = row(5, size), row(6)
                    ids = []
                    for k in range(n):
                        blend = d[base + blends + palette[which[k]] * 8:][:8] if which[k] < size else b''
                        used = [(b, w) for w, b in zip(blend[:4], blend[4:]) if b != 255 and w]
                        used = used or [(max(0, min(m, bones - 1)), 128)]
                        assert sum(w for _, w in used) == 128, 'bone weights do not add up'
                        key = (pi[k], ti[k], ni and ni[k], blend)
                        if key not in seen:
                            seen[key] = len(corners)
                            corners.append({'p': P[pi[k]],
                                            'n': tuple(a / 127 for a in N[ni[k]]) if ni else None,
                                            'uv': tuple(a / 4096 for a in T[at(base + nodetable + ti[k] * 2, 'H')[0]]) if T else (0, 0),
                                            'w': [(b, w / 128) for b, w in used]})
                        ids.append(seen[key])
                    for k in range(n - 2):
                        a, b, c = ids[k:k + 3]
                        if len({corners[x]['p'] for x in (a, b, c)}) == 3:
                            triangles.append((b, a, c) if k % 2 == 0 else (a, b, c))
                if any(c['n'] is None for c in corners):  # some layers carry no normals: average their faces
                    total = {}
                    for t in triangles:
                        a, b, c = (corners[x]['p'] for x in t)
                        u, v = [q - r for q, r in zip(b, a)], [q - r for q, r in zip(c, a)]
                        n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
                        for x in (a, b, c):
                            total[x] = tuple(q + r for q, r in zip(total.get(x, (0, 0, 0)), n))
                    for c in corners:
                        if c['n'] is None:
                            n = total.get(c['p'], (0, 1, 0))
                            size = sum(q * q for q in n) ** .5 or 1
                            c['n'] = tuple(q / size for q in n)
                self.groups.append({'mesh': m, 'bone': bone, 'flags': w[0], 'textures': w[1:],
                                    'corners': corners, 'triangles': triangles})


def tpl(data):
    """Decode every image of a TPL file to (width, height, RGBA bytes)."""
    at = lambda o, f: struct.unpack_from('>' + f, data, o)
    magic, count, table = at(0, '3I')
    assert magic == 0x20AF30, 'not a TPL file'
    out = []
    for i in range(count):
        header, colours = at(table + i * 8, '2I')
        h, w, fmt, off = at(header, 'HHII')
        palette = None
        if colours:
            entries, _, _, pfmt, poff = at(colours, 'HBBII')
            palette = [colour(v, pfmt) for v in at(poff, f'{entries}H')]
        out.append((w, h, decode(data[off:], w, h, fmt, palette), fmt))
    return out


def colour(v, fmt):
    if fmt == 0:  # IA8
        return (v & 255,) * 3 + (v >> 8,)
    if fmt == 1:  # RGB565
        return ((v >> 11) * 255 // 31, (v >> 5 & 63) * 255 // 63, (v & 31) * 255 // 31, 255)
    if v & 0x8000:  # RGB5A3
        return ((v >> 10 & 31) * 255 // 31, (v >> 5 & 31) * 255 // 31, (v & 31) * 255 // 31, 255)
    return ((v >> 8 & 15) * 17, (v >> 4 & 15) * 17, (v & 15) * 17, (v >> 12) * 255 // 7)


def decode(s, w, h, fmt, palette):
    img = bytearray(w * h * 4)
    def put(x, y, c):
        if x < w and y < h:
            img[(y * w + x) * 4:(y * w + x) * 4 + 4] = bytes(c)
    p = 0
    if fmt == 14:  # CMPR: 8x8 blocks of four DXT1 blocks
        for by in range(0, h, 8):
            for bx in range(0, w, 8):
                for sy, sx in ((0, 0), (0, 4), (4, 0), (4, 4)):
                    a, b, bits = struct.unpack_from('>HHI', s, p)
                    p += 8
                    c = [colour(a, 1), colour(b, 1)]
                    if a > b:
                        c += [tuple((2 * x + y) // 3 for x, y in zip(*c)), tuple((x + 2 * y) // 3 for x, y in zip(*c[:2]))]
                    else:
                        c += [tuple((x + y) // 2 for x, y in zip(*c)), (0, 0, 0, 0)]
                    for k in range(16):
                        put(bx + sx + k % 4, by + sy + k // 4, c[bits >> 30 - 2 * k & 3])
        return bytes(img)
    if fmt == 6:  # RGBA8: 4x4 blocks, first all alpha-red pairs, then all green-blue pairs
        for by in range(0, h, 4):
            for bx in range(0, w, 4):
                for k in range(16):
                    put(bx + k % 4, by + k // 4, (s[p + k * 2 + 1], s[p + 32 + k * 2], s[p + 33 + k * 2], s[p + k * 2]))
                p += 64
        return bytes(img)
    bw, bh, bits = {0: (8, 8, 4), 1: (8, 4, 8), 2: (8, 4, 8), 3: (4, 4, 16), 4: (4, 4, 16), 5: (4, 4, 16), 8: (8, 8, 4), 9: (8, 4, 8)}[fmt]
    for by in range(0, h, bh):
        for bx in range(0, w, bw):
            for y in range(bh):
                for x in range(bw):
                    if bits == 4:
                        v = s[p] >> 4 if x % 2 == 0 else s[p] & 15
                        p += x % 2
                    elif bits == 8:
                        v = s[p]; p += 1
                    else:
                        v = s[p] << 8 | s[p + 1]; p += 2
                    c = (palette[v] if fmt in (8, 9) else (v * 17,) * 4 if fmt == 0 else (v,) * 4 if fmt == 1
                         else ((v & 15) * 17,) * 3 + ((v >> 4) * 17,) if fmt == 2 else colour(v, fmt - 3))
                    put(bx + x, by + y, c)
    return bytes(img)


def textures(path):
    """Texture id -> (width, height, RGBA bytes, GameCube format)."""
    d = path if isinstance(path, bytes) else Path(path).read_bytes()
    count, start = struct.unpack_from('>I', d, 16)[0], struct.unpack_from('>I', d, 24)[0]
    images = tpl(d[start:])
    out = {}
    for i in range(count):
        o = 0x20 + i * 0x80
        out[struct.unpack_from('>I', d, o + 0x10)[0]] = images[struct.unpack_from('>I', d, o + 0x1C)[0]]
    return out
