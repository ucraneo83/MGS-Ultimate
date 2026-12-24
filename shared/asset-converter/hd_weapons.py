"""Weapons and gear for the HD file. Used by hd_cast.py, which writes it.

Twin Snakes keeps each held thing in the frame of the hand bone, as the original does. The HD bodies have hands and
heads which were fitted to the original, so held things go through the same change as the HD hand, to lie in its grip:
  hand    x and z scaled like the hand; along the barrel (y) by `along`, around the middle of the grip
  head    things on or at the head, scaled like the HD head
  move    one scale per axis and a shift, for things which nobody holds
"""
import struct

import numpy as np

import hd_machines
import tts_model

# Measured on the 'snake' body: the same 124 hand corners and 1,036 head corners before and after its fit.
HAND = (np.array([.907, .82, .915]), np.array([-2., .2, -.7]))
GRIP = 100  # middle of the grip, below the wrist joint
HEAD = (np.array([.929, .929, .932]), np.array([0., -1.5, -10.8]))
HEAD_JOINT = np.array([0., 578., 0.])  # of Snake's Twin Snakes skeleton, for gear stored in body space
HAND_JOINT = np.array([-208., -115., 58.])


def W(assets, pieces, way, **how):
    return dict(assets=assets, pieces=pieces, way=way, **how)


def common(ident):
    return ('r_cmmn', ident)


WEAPONS = {
    'socom': W((1987,), [common(0x0A01D8CD)], 'hand', along=.82, gain=1.25),
    'socom silenced': W((1983,), [common(0x0A680BBC)], 'hand', along=.82, gain=1.25),
    'famas': W((1982,), [common(0x0A617563)], 'hand', along=.95, grey=.8, gain=1.5),
    'psg1': W((1977,), [common(0x0A660B97)], 'hand', along=.85),
    'nikita': W((1979,), [common(0x0A01C5D4)], 'hand', along=.95),
    'stinger': W((1978,), [common(0x0AA178B0)], 'hand', along=.95),
    'nikita missile': W((1981,), [common(0x0A715F29)], 'move', scale=.93, shift=(0, 20, 0), folded=((11, 14), 141)),
    'stinger missile': W((1980,), [common(0x0AA1607A)], 'move', scale=(.8, .563, .8), shift=(0, 43, 0)),
    'grenade': W((1986,), [common(0x0A01AAAE)], 'hand', along=.95),
    'chaff or stun grenade': W((1985,), [common(0x0A019952)], 'hand', along=.95),
    # as large as the original, with the legs just as low: it stands on the floor
    'claymore': W((1988,), [common(0x0A0174A1)], 'move', scale=1.33, shift=(24, -207, -32), upright=True),
    'c4': W((1989,), [common(0x0A019932)], 'hand', along=.95, gain=.8),
    'c4 on the floor': W((6629,), [common(0x0A019932)], 'free', gain=.8),
    'desert eagle': W((8110,), [('demo15a', 0x0A019EC5)], 'hand', along=.82, grey=.8, gain=1.7),
    # In Mantis's room both float on their own: the first around its middle
    'socom floating': W((8100,), [common(0x0A680BBC)], 'hand', along=.82, gain=1.25, offset=(0, 202, -20)),
    'desert eagle floating': W((8102,), [('demo15a', 0x0A019EC5)], 'hand', along=.82, grey=.8, gain=1.7),
    'ninja sword': W((9030,), [('demo06b', 0x0ADEB3A9)], 'hand', along=.95, deep=.97),
    'cane': W((6627,), [('demo06b', 0x0A26380B)], 'hand', along=.86),
    'cut off hand': W((6626,), [('demo06b', 0x0A5F76B5), ('demo06b', 0x0A42F63E)], 'hand', along=.82, from_body=True, part=(0, 2)),
    'cigarette': W((1991,), [common(0x0A019987)], 'head'),
    'goggles': W((1975,), [common(0x0A01DD4C)], 'head', wearer='snake'),
    'gas mask': W((1976,), [common(0x0A682D54)], 'head', wearer='snake', from_body=True),
}


KINDS = {}  # flag of a picture: its class; filled in by hd_cast.py


def worn_head(chunk, part=6):
    """The triangles which the game hides when Snake puts gear on: every one with a corner that follows the head."""
    count = struct.unpack_from('<I', chunk)[0]
    b = chunk[4 * (count + 4):]
    _, _, parts, nv, nt, nx, _ = struct.unpack_from('<8s6I', b)
    at = 32
    joints = np.frombuffer(b, '<f4', parts * 3, at).reshape(-1, 3)
    at += parts * 12
    kind = np.dtype([('p', '<i2', 3), ('s', '<i2'), ('uv', '<f4', 2), ('n', 'i1', 4), ('b', 'u1', 4), ('w', 'u1', 4)])
    v = np.frombuffer(b, kind, nv, at)
    at += nv * kind.itemsize
    t = np.frombuffer(b, '<u4', nt * 4, at).reshape(-1, 4)
    at += nt * 16
    tex = np.frombuffer(b, '<u4', nx * 4, at).reshape(-1, 4)
    at += nx * 16
    t = t[(v['b'][t[:, :3], 0] == part).any(1)]
    P = v['p'] / np.where(v['s'] > 0, v['s'], 16)[:, None] - joints[part]
    pictures = [np.frombuffer(b, np.uint8, int(w * h * 4), at + int(o)).reshape(h, w, 4) for w, h, o, _ in tex]
    pictures = [a.view(next((KINDS[k] for k in KINDS if f & k), np.ndarray)) for a, (*_, f) in zip(pictures, tex)]
    return P, -v['n'][:, :3] / 127, v['uv'], t[:, :3], t[:, 3], pictures


def metal(a, grey, gain):
    """Twin Snakes paints some guns dark blue; here they are black metal, as bright as the originals."""
    rgb = a[..., :3].astype(float)
    a[..., :3] = np.clip(np.round((rgb * (1 - grey) + rgb.mean(-1, keepdims=True) * grey) * gain), 0, 255)
    return a


def build(name, cache, disc, picture, pack, body):
    m = WEAPONS[name]
    asset = m['assets'][0]
    joints, faces = cache.model(asset)
    if m['way'] == 'free':
        tris = np.array([t for q, _, _, _ in faces for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3]))])
    V, N, UV, P, F, T, pictures, note = [], [], [], [], [], [], [], []

    def add(v, n, uv, part, f, t, images):
        first = sum(map(len, V))
        V.append(v); N.append(n); UV.append(uv); P.append(np.tile(np.eye(len(joints))[part], (len(v), 1)))
        F.extend([[first + int(k) for k in c] for c in f])
        T.extend([len(pictures) + int(k) for k in t])
        pictures.extend(images)

    files = {}
    for i, (group, ident) in enumerate(m['pieces']):
        files = files if group in files else {group: disc.group(group)}
        model = tts_model.Model(files[group][ident])
        images = dict(tts_model.textures(files[group][0x13000000 | model.archive]))
        v, n, uv, own, f, t = hd_machines.gather(model, m.get('drop'))
        if 'folded' in m:  # one fin is stored closed: open it like the other three
            fin = np.isin([b[0] for b in own], m['folded'][0])
            v[fin, 1] = 2 * m['folded'][1] - v[fin, 1]
        if m.get('upright'):  # Twin Snakes tilts it in the hand: turn it back about z, and centre it
            c = (v.min(0) + v.max(0)) / 2 * (1, 1, 0)
            x, y = (v - c)[:, 0], (v - c)[:, 1]
            g = .5 * np.arctan2(2 * (x * y).mean() - 2 * x.mean() * y.mean(), y.var() - x.var())
            Q = np.array([[np.cos(g), -np.sin(g), 0], [np.sin(g), np.cos(g), 0], [0, 0, 1]])
            v, n = (v - c) @ Q.T, n @ Q.T
            v -= (v.min(0) + v.max(0)) / 2 * (1, 1, 0)
            note.append(f'turned {np.degrees(g):.0f} degrees')
        if m['way'] == 'hand':
            v = v - (HAND_JOINT if m.get('from_body') else 0)
            s = HAND[0] * (1, 0, 1) + (0, m['along'], 0)
            s[2] = m.get('deep', s[2])
            shift = HAND[1].copy()
            shift[1] += (m['along'] - HAND[0][1]) * GRIP  # the grip stays where the hand is
        elif m['way'] == 'head':
            v = v - (HEAD_JOINT if m.get('from_body') else 0)
            s, shift = HEAD
        elif m['way'] == 'move':
            s, shift = np.broadcast_to(np.array(m['scale'], float), 3), np.array(m['shift'], float)
        else:
            step = np.ptp(tris.reshape(-1, 3), 0).max() / 30
            e, R, s, shift = hd_machines.register(hd_machines.samples(v[f], step), hd_machines.samples(tris, step), hd_machines.turns(False), False)
            v, n = v @ R.T, n @ R.T
            note.append(f'distance {e / 2:.0f} scale {s:.2f}')
        v, n = v * s + shift + m.get('offset', (0, 0, 0)), n / s
        ids = sorted(set(t))
        part = m.get('part', (0,) * len(m['pieces']))[i]
        add(v, n, uv, part, f, [ids.index(x) for x in t], [metal(picture(x, images), m.get('grey', 0), m.get('gain', 1)) for x in ids])
    if 'wearer' in m:
        v, n, uv, f, t, images = worn_head(body(m['wearer']))
        used = sorted(set(t.tolist()))
        add(v, n, uv, 0, f, [used.index(x) for x in t.tolist()], [images[x] for x in used])
    V, N, UV, P = (np.concatenate(x) for x in (V, N, UV, P))
    F = np.array(F)
    used = np.zeros(len(V), bool)
    used[F] = True
    where = np.cumsum(used) - 1
    V, N, UV, P, F = V[used], N[used], UV[used], P[used], where[F].tolist()
    N = N / np.maximum(np.linalg.norm(N, axis=1), 1e-6)[:, None]
    old = np.array([c for q, _, _, _ in faces for c in q])
    ends = ' '.join(f'{a:.0f}..{b:.0f}({c:.0f}..{d:.0f})' for a, b, c, d in zip(V.min(0), V.max(0), old.min(0), old.max(0)))
    print(f'{name:22} {m["assets"]}: {len(F)} triangles, {m["way"]}; box now (original) {ends} ' + ' '.join(note), flush=True)
    chunk = pack(asset, joints, V, N, UV, P, F, T, pictures)
    return chunk, (V[np.array(F)], UV[np.array(F)], N[np.array(F)], [pictures[t] for t in T], faces, asset)
