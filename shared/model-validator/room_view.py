"""Rooms of the original and the new ones from the same places, like the camera of the game: without the game.

    python3 room_view.py <mgsone-recomp/scripts> <cache folder> <folder of states> <work folder of hd_rooms.py> <out.png> <places> <stage> ...

Above: the original, below: the new one. Holes are magenta. Needs numpy, Pillow and raster.so beside this file.
"""
import ctypes
import pickle
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'asset-converter'))
import hd_rooms

lib = ctypes.CDLL(str(Path(__file__).resolve().parent / 'raster.so'))


def new_room(work, stage):
    chunks, own = pickle.loads((Path(work) / f'{stage}.pkl').read_bytes())
    pictures, number, out = [], {}, []
    for asset, b, at, names in chunks:
        _, _, parts, nv, nt, nx, _ = struct.unpack_from('<8s6I', b)
        o = 32 + parts * 12
        v = np.frombuffer(b, np.dtype([('p', '<i2', 3), ('s', '<i2'), ('uv', '<f4', 2), ('n', 'u1', 4), ('b', 'u1', 4), ('w', 'u1', 4)]), nv, o)
        t = np.frombuffer(b, '<u4', nt * 4, o + nv * 28).reshape(-1, 4).astype(int)
        for n in names:
            if n not in number:
                number[n] = len(pictures); pictures.append(own[n])
        P = v['p'] * np.where(v['s'] > 0, 1. / np.maximum(v['s'], 1), np.where(v['s'] < 0, -v['s'], 1 / 16))[:, None].astype(float)
        f = t[:, :3]
        out.append((P[f], v['uv'][f].astype(float), v['n'][:, :3][f].astype(float) / 64, np.array([number[n] for n in names])[t[:, 3]]))
    return [np.concatenate(x) for x in zip(*out)] + [pictures], {c[0] for c in chunks}


def old_room(scripts, cache, states, stage):
    o = hd_rooms.Original(scripts, cache, Path(states) / f'rs_{stage}/states/quick_slot_0.ps1s', hd_rooms.STAGES[stage].get('zones', ()))
    ids = sorted(set(o.ids))
    both = lambda a: np.concatenate([a[:, [0, 1, 2]], a[:, [0, 2, 3]]])
    return (both(o.quads), both(o.uv), both(o.light) / 128, np.array([ids.index(k) for k in o.ids] * 2), [o.picture(i) for i in ids]), np.array([o.assets[i] for i in o.owner] * 2)


def shot(room, eye, target, size, cull):
    P, UV, L, which, pictures = room
    f = target - eye; f = f / np.linalg.norm(f)
    r = np.cross([0, 1, 0], f); r /= np.linalg.norm(r)
    E = (P - eye) @ np.array([r, np.cross(f, r), f]).T
    near = E[..., 2].max(1) > 20
    tri = np.concatenate([E, UV, L], 2)[near].astype(np.float32).copy()
    w = which[near].astype(np.int32)
    W, H = size
    sizes = np.array([(a.shape[1], a.shape[0]) for a in pictures], np.int32)
    at = np.cumsum([0] + [a.nbytes for a in pictures])[:-1].astype(np.int64)
    px = np.concatenate([np.ascontiguousarray(a).reshape(-1) for a in pictures])
    z, out = np.zeros((H, W), np.float32), np.tile(np.array([255, 0, 255], np.uint8), (H, W, 1)).copy()
    p = lambda a, t: a.ctypes.data_as(ctypes.POINTER(t))
    soft = np.array([((a[..., 3] > 24) & (a[..., 3] < 232)).mean() > .04 for a in pictures], np.uint8)
    for turn in (0, 1):
        lib.render(len(tri), p(tri, ctypes.c_float), p(w, ctypes.c_int32), p(sizes, ctypes.c_int32), p(at, ctypes.c_int64), p(px, ctypes.c_uint8),
                   W, H, ctypes.c_float(W * .95), cull, p(soft, ctypes.c_uint8), turn, p(z, ctypes.c_float), p(out, ctypes.c_uint8))
    return out


def places(room, count):
    """Spots on the floor, far from one another, where there is space above."""
    P = room[0]
    n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); a = np.linalg.norm(n, axis=1)
    up = (-n[:, 1] / np.maximum(a, 1e-9) > .9) & (a > 8e5)
    c, y = P[up].mean(1), np.round(P[up].mean(1)[:, 1] / 250)
    levels = {h: a[up][y == h].sum() for h in set(y)}
    good = np.array([levels[h] > .12 * max(levels.values()) for h in y])
    c = c[good]
    pick = [int(((c - c.mean(0)) ** 2).sum(1).argmin())]
    while len(pick) < min(count, len(c)):
        pick.append(int(np.min([((c - c[i]) ** 2).sum(1) for i in pick], 0).argmax()))
    return c[pick]


def main():
    scripts, cache, states, work, out, count = sys.argv[1:7]
    count, W, rows = int(count), 400, []
    for stage in [s for s in sys.argv[7:] if (Path(work) / f'{s}.pkl').exists()]:
        old, owner = old_room(scripts, Path(cache), states, stage)
        new, gone = new_room(work, stage)
        stay = ~np.isin(owner, list(gone))  # models which are not replaced, wound the other way
        new = [np.concatenate([n, o[stay][:, [0, 2, 1]] if o.ndim > 1 else o[stay] + len(new[4])]) for n, o in zip(new[:4], old[:4])] + [new[4] + old[4]]
        spots = places(old, count)
        S = Image.new('RGB', (W * 4, 452 * -(-len(spots) // 4)))
        d = ImageDraw.Draw(S)
        for k, s in enumerate(spots):
            eye = s + [0, 6500, -4200] if k % 4 != 3 else s + [-2500, 1500, -2500]
            x, y = k % 4 * W, k // 4 * 452
            for j, (room, cull) in enumerate(((old, 1), (new, -1))):
                S.paste(Image.fromarray(shot(room, eye, s + [0, 400, 0], (W - 2, 224), cull)), (x, y + j * 224))
            d.text((x + 3, y + 3), f'{stage} {",".join(str(int(v)) for v in s)}', fill=(255, 255, 0))
        rows.append(S)
    A = Image.new('RGB', (W * 4, sum(r.size[1] for r in rows)))
    y = 0
    for r in rows:
        A.paste(r, (0, y)); y += r.size[1]
    A.save(out)
    print(A.size)


if __name__ == '__main__':
    main()
