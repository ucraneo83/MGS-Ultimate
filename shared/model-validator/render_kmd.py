"""Render an MGS1 model from the recomp asset cache in its rest pose (standard library only).

    py -3 render_kmd.py <mgsone-recomp/scripts> <cache dir> <stage> <asset index> <out.png>
"""
import json
import struct
import sys
import zlib
from pathlib import Path

W, H = 420, 640


def main():
    sys.path.insert(0, sys.argv[1])
    from mgs_assets import kmd
    cache, stage, index = Path(sys.argv[2]), sys.argv[3], int(sys.argv[4])
    data = (cache / 'assets.mgsc').read_bytes()
    man = json.load(open(cache / 'manifest.json', encoding='utf-8'))
    sec = {}
    for i in range(9):
        tag, off, count, stride = struct.unpack_from('<4sIII', data, 16 + i * 16)
        sec[tag.decode()] = off
    rec = struct.unpack_from('<8I', data, sec['ASST'] + index * 64 + 32)
    assert rec[0] == ord('k'), 'not a model'
    src = data[sec['SRCE'] + rec[4]:sec['SRCE'] + rec[4] + rec[5]]
    models = kmd(src, True)['models']
    textures = {}
    for o in man['occurrences']:
        a = man['assets'][o['asset']]
        if a['type'] == 'p' and (o['stage'] == stage or int(o['id'], 16) not in textures):
            textures[int(o['id'], 16)] = a['texture_index']

    def texel(tid, u, v):
        t = textures.get(tid)
        if t is None:
            return (200, 0, 200)
        w, h, fp, _, fc, nc, _, _ = struct.unpack_from('<8I', data, sec['TEXR'] + t * 32)
        x, y = min(w - 1, int(u * w / 256)), min(h - 1, int(v * h / 256))
        c = struct.unpack_from('<I', data, sec['PLTE'] + (fc + data[sec['TEXI'] + fp + y * w + x]) * 4)[0]
        return None if c == 0 else tuple((c >> s & 31) * 255 // 31 for s in (0, 5, 10))

    origin = []
    for m in models:
        base = origin[m['parent']] if m['parent'] >= 0 else (0, 0, 0)
        origin.append(tuple(b + t for b, t in zip(base, m['translation'])))
    tris, pts = [], []
    for i, m in enumerate(models):
        pos = []
        for v in m['positions_i16']:
            if v[3] != -1 and m['parent'] >= 0:
                p, o = models[m['parent']]['positions_i16'][v[3]], origin[m['parent']]
            else:
                p, o = v, origin[i]
            pos.append(tuple(o[k] + p[k] for k in range(3)))
        pts += pos
        ci, uv, tx = m['corner_vertex_indices'], m['corner_uv_u8'], m['face_texture_ids']
        for f in range(m['faces']):
            q = [pos[ci[f * 4 + k]] for k in range(4)]
            t = uv[f * 4:f * 4 + 4] or [(0, 0)] * 4
            tid = tx[f] if tx else -1
            for a, b, c in ((0, 1, 2), (0, 2, 3)):
                tris.append(((q[a], q[b], q[c]), (t[a], t[b], t[c]), tid))
    lo = [min(p[k] for p in pts) for k in range(3)]
    hi = [max(p[k] for p in pts) for k in range(3)]
    s = min((W - 20) / max(1, hi[0] - lo[0]), (H - 20) / max(1, hi[1] - lo[1]))
    views = []
    for sign in (1, -1):
        img = [(38, 42, 48)] * (W * H)
        zb = [-1e9] * (W * H)
        for tri, uvs, tid in tris:
            p = [(W / 2 + sign * (x - (lo[0] + hi[0]) / 2) * s, H / 2 - (y - (lo[1] + hi[1]) / 2) * s, sign * z)
                 for x, y, z in tri]
            (x0, y0, z0), (x1, y1, z1), (x2, y2, z2) = p
            d = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
            if abs(d) < 1e-6:
                continue
            for y in range(max(0, int(min(y0, y1, y2))), min(H, int(max(y0, y1, y2)) + 2)):
                for x in range(max(0, int(min(x0, x1, x2))), min(W, int(max(x0, x1, x2)) + 2)):
                    b = ((x - x0) * (y2 - y0) - (x2 - x0) * (y - y0)) / d
                    c = ((x1 - x0) * (y - y0) - (x - x0) * (y1 - y0)) / d
                    a = 1 - a_b(b, c)
                    if a < -1e-6 or b < -1e-6 or c < -1e-6:
                        continue
                    z = a * z0 + b * z1 + c * z2
                    if z <= zb[y * W + x]:
                        continue
                    col = texel(tid, a * uvs[0][0] + b * uvs[1][0] + c * uvs[2][0],
                                a * uvs[0][1] + b * uvs[1][1] + c * uvs[2][1])
                    if col:
                        zb[y * W + x], img[y * W + x] = z, tuple(min(255, int(k * 1.8)) for k in col)
        views.append(img)
    rows = b''.join(b'\0' + b''.join(bytes(px) for v in views for px in v[y * W:(y + 1) * W]) for y in range(H))
    chunk = lambda t, b: struct.pack('>I', len(b)) + t + b + struct.pack('>I', zlib.crc32(t + b))
    Path(sys.argv[5]).write_bytes(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', W * 2, H, 8, 2, 0, 0, 0))
                                  + chunk(b'IDAT', zlib.compress(rows)) + chunk(b'IEND', b''))
    missing = sorted({t for _, _, t in tris if t not in textures})
    print(f"asset {index}: parts={len(models)} faces={sum(m['faces'] for m in models)} "
          f"max_verts={max(m['vertices'] for m in models)} size={[h - l for h, l in zip(hi, lo)]} missing_tex={missing}")


def a_b(b, c):
    return b + c


if __name__ == '__main__':
    main()
