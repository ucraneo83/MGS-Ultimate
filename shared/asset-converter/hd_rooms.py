"""Rooms of The Twin Snakes in the light of the original, for the HD file.

    python3 hd_rooms.py <mgsone-recomp/scripts> <cache folder> <Twin Snakes image(s), "|" between> <state in that stage> <out.mgshd> [name]

Needs numpy; run it in WSL. The output holds game data: keep it on the owner's machines.

Twin Snakes built its rooms on the original's plan: same coordinates, same scale. Its pictures are bright and lit while the game
runs; the original has its mood in dark pictures and in the light of each corner, which the game works out when it loads a
stage. That light is read from the memory of a saved state, so it is the console's own. Around every new corner the mean
colour of the original's surfaces and that of the new pictures are compared; the new light is what turns one into the other.
Bright signs on dark walls stay bright signs: only the region counts, not the single picture.
"""
import json
import os
import struct
import sys
from pathlib import Path

os.environ.setdefault('OPENBLAS_NUM_THREADS', '6')
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hd_cast
import tts_extract
import tts_model

ROOM = 128  # texture flag: the vertex holds a colour in place of a normal
# original asset, Twin Snakes group and models, shift; deep: below this height it is under water, so much light is left there
ROOMS = {
    'dock': dict(asset=2474, group='area01a', models=(0x0A815FAB,), shift=(0, 0, 0), deep=(-1550, .4)),
}
GAP = 500.  # an original wall which mostly has nothing new nearer than this stays
REACH = 450.  # units: how far around a corner the colours are compared
EDGE, STEP = 1500., 26.  # an edge gets a corner in its middle if it is longer than this and the light there is off by so much


class Original:
    """The room as it lies in memory: corners, their light, pictures."""
    def __init__(self, scripts, cache, state, asset):
        sys.path.insert(0, str(scripts))
        from mgs_assets import kmd
        self.cache = data = (cache / 'assets.mgsc').read_bytes()
        man = json.loads((cache / 'manifest.json').read_text())
        self.sec = {}
        for i in range(9):
            tag, off, _, _ = struct.unpack_from('<4sIII', data, 16 + i * 16)
            self.sec[tag.decode()] = off
        ram = state.read_bytes()[476:476 + 0x200000]
        word = lambda a, f='I': struct.unpack_from('<' + f, ram, a & 0x1FFFFF)[0]
        stage = ram[0xADB34:0xADB3C].split(b'\0')[0].decode()
        self.tex = {int(o['id'], 16): man['assets'][o['asset']]['texture_index'] for o in man['occurrences']
                    if man['assets'][o['asset']]['type'] == 'p' and o['stage'] == stage}
        rec = struct.unpack_from('<8I', data, self.sec['ASST'] + asset * 64 + 32)
        src = data[self.sec['SRCE'] + rec[4]:self.sec['SRCE'] + rec[4] + rec[5]]
        parts = kmd(src, True)['models']
        found = None
        for i in range(word(0x800AE21C)):  # the objects which make up the stage
            objs = word(0x800B9FF8 + i * 4)
            if word(objs + 46, 'H') == struct.unpack_from('<I', src)[0] and ram[(word(objs + 36) & 0x1FFFFF) + 8:][:24] == src[8:32]:
                found = objs
        if not found:
            raise SystemExit(f'the room {asset} is not in this state (stage {stage})')
        self.parts, place = len(parts), []
        Q, L, U, K = [], [], [], []
        for m, part in enumerate(parts):
            base = place[part['parent']] if 0 <= part['parent'] < m else np.zeros(3)
            place.append(base + np.array(part['translation']))
            if not part['faces']:
                continue
            pos = np.array([v[:3] for v in part['positions_i16']], float) + place[-1]
            light = word(found + 72 + m * 92 + 68)
            n = part['faces']
            rgb = np.frombuffer(ram, np.uint8, n * 16, light & 0x1FFFFF).reshape(n, 4, 4)[..., :3] if light else np.full((n, 4, 3), 128)
            Q.append(pos[np.array(part['corner_vertex_indices']).reshape(n, 4)])
            L.append(rgb.astype(float))
            U.append(np.array(part['corner_uv_u8'], float).reshape(n, 4, 2) / 256 if part['corner_uv_u8'] else np.zeros((n, 4, 2)))
            K += part['face_texture_ids'] or [-1] * n
        self.quads, self.light, self.uv, self.ids = np.concatenate(Q), np.concatenate(L), np.concatenate(U), K

    def picture(self, tid):
        t = self.tex.get(tid)
        if t is None:
            return np.full((1, 1, 4), 128, np.uint8)
        w, h, fp, _, fc, _, _, _ = struct.unpack_from('<8I', self.cache, self.sec['TEXR'] + t * 32)
        ix = np.frombuffer(self.cache, np.uint8, w * h, self.sec['TEXI'] + fp).reshape(h, w).astype(int)
        c = np.frombuffer(self.cache, '<u4', ix.max() + 1, self.sec['PLTE'] + fc * 4)[ix]
        return np.stack([(c >> k & 31) * 255 // 31 for k in (0, 5, 10)] + [(c != 0) * 255], -1).astype(np.uint8)


def points(tri, step=250.):
    """Evenly spread points on triangles: which triangle, weights of its corners, area for each."""
    area = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1) / 2
    count = np.clip(np.ceil(area / step ** 2).astype(int), 1, 400)
    which = np.repeat(np.arange(len(tri)), count)
    r = np.random.default_rng(1).random((len(which), 2))
    r[r.sum(1) > 1] = 1 - r[r.sum(1) > 1]
    return which, np.column_stack([1 - r.sum(1), r]), (area / count)[which]


def seen(pictures, which, uv):
    """Mean colour of the picture around each point, and how solid it is there."""
    out = np.zeros((len(uv), 4))
    for k, a in enumerate(pictures):
        m = which == k
        if m.any():
            small = a[::max(1, a.shape[0] // 32), ::max(1, a.shape[1] // 32)].astype(float)
            h, w = small.shape[:2]
            out[m] = small[(uv[m, 1] * h).astype(int) % h, (uv[m, 0] * w).astype(int) % w]
    return out


def bundled(where, normals, weight, *colours, cell=200.):
    """Points close together which face the same way, as one: the same result with a tenth of the work."""
    key = np.column_stack([np.floor(where / cell), np.round(normals * 1.5)]).astype(int)
    _, i = np.unique(key, axis=0, return_inverse=True)
    i = i.ravel()
    total = np.bincount(i, weight)
    mean = lambda a: np.column_stack([np.bincount(i, weight * a[:, k]) for k in range(a.shape[1])]) / np.maximum(total, 1e-9)[:, None]
    keep = total > 1e-6
    n = mean(normals)
    return (mean(where)[keep], (n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9))[keep], total[keep], *(mean(c)[keep] for c in colours))


def region(at, normal, where, colours, normals, weight):
    """Mean colour of the surfaces around each corner; those facing the same way count, the near ones most. False: nothing near."""
    out, some = np.zeros((len(at), 3)), np.zeros(len(at), bool)
    where, normals, weight, colours = (np.asarray(a, np.float32) for a in (where, normals, weight, colours))
    block = np.floor(at / 3000).astype(int)
    order = np.lexsort(block.T)
    ends = np.flatnonzero(np.any(np.diff(block[order], axis=0), axis=1)) + 1
    for group in np.split(order, ends):
        for wide in (4 * REACH, 5000):
            low, high = at[group].min(0) - wide, at[group].max(0) + wide
            c = np.flatnonzero(((where > low) & (where < high)).all(1))
            if len(c):
                break
        else:
            continue
        for a in range(0, len(group), 256):
            g = group[a:a + 256]
            p, n = at[g].astype(np.float32), normal[g].astype(np.float32)
            d = np.maximum(((p[:, None] - where[c][None]) ** 2).sum(2), 0)
            reach = np.maximum(REACH ** 2, d.min(1) * 2.25)[:, None]
            w = np.exp(-d / reach) * weight[c] * (.03 + np.clip(n @ normals[c].T, 0, 1) ** 2)
            total = w.sum(1)
            out[g] = w @ colours[c] / np.maximum(total, 1e-9)[:, None]
            some[g] = total > 1e-6
    return out, some


def split(V, UV, L, F, T, light, low, high):
    """Light is kept at corners only: long edges get one in between where the light is not simply the mean of both ends.

    A triangle is always cut across its longest edge, and its neighbour with it, so that no slivers and no gaps arise."""
    V, UV, L = list(V), list(UV), list(L)
    todo, kinds = [tuple(f) for f in F], list(T)
    done, done_kinds = [], []
    middle = {}  # edge: the corner in its middle, or None
    edges = lambda f: [tuple(sorted((f[k], f[(k + 1) % 3]))) for k in range(3)]
    size = lambda e: float(np.linalg.norm(V[e[0]] - V[e[1]]))

    def look(ask, always=False):
        if not ask:
            return
        keys = list(ask)
        at = np.array([(V[a] + V[b]) / 2 for a, b in keys])
        n = np.array([np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]) for f in ask.values()])
        now = light(at, n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9))
        for (a, b), p, c in zip(keys, at, now):
            if always or np.abs(c - (L[a] + L[b]) / 2).max() > STEP:
                middle[a, b] = len(V)
                V.append(p); UV.append((UV[a] + UV[b]) / 2); L.append(c)
            else:
                middle.setdefault((a, b), None)

    while todo:
        ask = {}
        for f in todo:
            for e in edges(f):
                p = (V[e[0]] + V[e[1]]) / 2
                if e not in middle and size(e) > EDGE and (p > low).all() and (p < high).all():
                    ask[e] = f
        look(ask)
        cut = [f for f in todo if any(middle.get(e) is not None for e in edges(f))]
        look({e: f for f in cut for e in [max(edges(f), key=size)] if middle.get(e) is None}, True)
        rest, rest_kinds = [], []
        for f, t in zip(todo, kinds):
            if all(middle.get(e) is None for e in edges(f)):
                done.append(f); done_kinds.append(t)
                continue
            k = max(range(3), key=lambda k: size((f[k], f[(k + 1) % 3])))
            m = middle.get(edges(f)[k])
            if m is None:  # its longest edge got its corner in this very round: next time
                rest.append(f); rest_kinds.append(t)
                look({edges(f)[k]: f}, True)
                continue
            a, b, c = f[k], f[(k + 1) % 3], f[(k + 2) % 3]
            rest += [(a, m, c), (m, b, c)]; rest_kinds += [t, t]
        # a neighbour which was thought finished has the new corner on its edge
        back = [i for i, f in enumerate(done) if any(middle.get(e) is not None for e in edges(f))]
        for i in reversed(back):
            rest.append(done.pop(i)); rest_kinds.append(done_kinds.pop(i))
        todo, kinds = rest, rest_kinds
        print(f'  {len(done) + len(todo)} triangles', flush=True)
    return np.array(V), np.array(UV), np.array(L), np.array(done), done_kinds


def build(name, scripts, cache, discs, state):
    how = ROOMS[name]
    old = Original(scripts, cache, state, how['asset'])
    files = discs.group(how['group'])
    V, UV, F, T, images = [], [], [], [], {}
    for ident in how['models']:
        model = tts_model.Model(files[ident])
        images.update(tts_model.textures(files[0x13000000 | model.archive]))
        for g in model.groups:
            if how.get('drop') and how['drop'](g) or not g['triangles']:
                continue
            first = len(V)
            V += [c['p'] for c in g['corners']]
            UV += [c['uv'] for c in g['corners']]
            F += [[first + i for i in t] for t in g['triangles']]
            T += [(g['textures'][1], bool(g['flags'] & 0x1000))] * len(g['triangles'])
    V, UV, F = np.array(V, float) + how['shift'], np.array(UV, float), np.array(F)
    # one corner for each direction it is seen from: a wall must not take the light of the floor
    unit = lambda n: n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    facing = lambda t: unit(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]))
    corners, V2, UV2, N2, F2 = {}, [], [], [], []
    for f, n in zip(F, facing(V[F])):
        side, row = tuple(np.round(n * 2).astype(int)), []
        for i in f:
            key = (tuple(np.round(V[i]).astype(int)), tuple(np.round(UV[i], 4)), side)
            if key not in corners:
                corners[key] = len(V2)
                V2.append(V[i]); UV2.append(UV[i]); N2.append(n)
            row.append(corners[key])
        F2.append(row)
    V, UV, N, F = np.array(V2), np.array(UV2), np.array(N2), np.array(F2)
    kinds = sorted(set(T), key=str)
    pictures = []
    for ident, alpha in kinds:
        w, h, px, _ = images.get(ident) or (1, 1, bytes((128, 128, 128, 255)), 0)
        a = np.frombuffer(px, np.uint8).reshape(h, w, 4).copy()
        if not alpha:
            a[..., 3] = 255
        pictures.append(a)

    # the original's colours, as they are seen
    q = old.quads
    both = lambda a: np.concatenate([a[:, [0, 1, 2]], a[:, [0, 2, 3]]])
    tri, lit, uv = both(q), both(old.light), both(old.uv)
    ids = sorted(set(old.ids))
    kind = np.array([ids.index(k) for k in old.ids] * 2)
    k, w, area = points(tri)
    normal = -facing(tri)[k]  # the original winds the other way
    paint = seen([old.picture(i) for i in ids], kind[k], np.einsum('ij,ijk->ik', w, uv[k]))
    light = np.einsum('ij,ijk->ik', w, lit[k])
    where = np.einsum('ij,ijk->ik', w, tri[k])
    solid = area * (paint[:, 3] > 100)
    at_old, normal_old = where, normal
    where, normal, solid, seen_colour, light = bundled(where, normal, solid, paint[:, :3] * light / 128, light)
    # and the new pictures, bare, as far as the original's room goes
    low, high = q.reshape(-1, 3).min(0) - 4000, q.reshape(-1, 3).max(0) + 4000
    which = np.array([kinds.index(x) for x in T])
    k2, w2, area2 = points(V[F], 350.)
    where2 = np.einsum('ij,ijk->ik', w2, V[F][k2])
    near = ((where2 > low) & (where2 < high)).all(1)
    k2, w2, area2, where2 = k2[near], w2[near], area2[near], where2[near]
    paint2 = seen(pictures, which[k2], np.einsum('ij,ijk->ik', w2, UV[F][k2]))
    where2, normal2, solid2, paint2 = bundled(where2, facing(V[F])[k2], area2 * (paint2[:, 3] > 100), paint2[:, :3])
    print(f'{name}: {len(V)} corners, compared at {len(where)} places of the original and {len(where2)} of the new room', flush=True)
    grey = np.array([.3, .5, .2])
    tint = lambda c: c / np.maximum(c @ grey, 1)[:, None]

    def lamp(at, n):
        """The light which gives the new pictures around here the original's colour; 128 leaves them as they are."""
        old_colour, some = region(at, n, where, seen_colour, normal, solid)
        old_light, _ = region(at, n, where, light, normal, solid)
        new_colour, _ = region(at, n, where2, paint2, normal2, solid2)
        gain = (old_colour @ grey) / np.maximum(new_colour @ grey, 12)
        hue = np.maximum(tint(old_colour) / np.maximum(tint(new_colour), .2), .05) ** .75 * np.maximum(tint(old_light), .05) ** .25
        out = np.clip(gain[:, None] * hue / np.maximum(hue @ grey, .1)[:, None] * 128, 0, 510)
        out[~some] = 40
        return out

    first = len(F)
    V, UV, L, F, T = split(V, UV, lamp(V, N), F, T, lamp, low + 3500, high - 3500)
    if 'deep' in how:
        L = np.where((V[:, 1] < how['deep'][0])[:, None], L * how['deep'][1], L)
    which = np.array([kinds.index(x) for x in T])
    # Twin Snakes left out what its cameras never see. There the original's own surfaces stay, as they are.
    alone = np.ones(len(k))
    for a in range(0, len(tri), 512):
        pick = np.flatnonzero((k >= a) & (k < a + 512))
        for part in np.array_split(pick, max(1, len(pick) // 256)):
            p = at_old[part]
            c = np.flatnonzero(((where2 > p.min(0) - GAP) & (where2 < p.max(0) + GAP)).all(1))
            if len(c):
                d = ((p[:, None] - where2[c][None]) ** 2).sum(2)
                d[normal_old[part] @ normal2[c].T < .4] = 1e12  # the back of something is not in its place
                d = d.min(1)
                alone[part] = d > GAP ** 2
    share = np.bincount(k, alone, len(tri)) / np.maximum(np.bincount(k, minlength=len(tri)), 1)
    wall = np.abs(facing(tri)[:, 1]) < .5  # a crate can be lower than it was: no old lids in the air
    keep = [i for i in range(len(q)) if wall[i] and share[i] + share[i + len(q)] > 1.1 and old.tex.get(old.ids[i]) is not None]
    stay = {}
    for i in keep:
        t_ = stay.setdefault(old.ids[i], len(kinds) + len(stay))
        base = len(V)
        V, UV, L = np.concatenate([V, q[i]]), np.concatenate([UV, old.uv[i]]), np.concatenate([L, old.light[i]])
        F = np.concatenate([F, [[base, base + 2, base + 1], [base, base + 3, base + 2]]])  # wound the new way
        which = np.append(which, [t_, t_])
    pictures += [old.picture(i) for i in stay]
    colour = L / 2  # stored at half
    joints = np.zeros((old.parts, 3))
    P = np.zeros((len(V), 4)); P[:, 0] = 1
    chunk = hd_cast.pack(how['asset'], joints, V, np.tile([0., 0, 1], (len(V), 1)), UV, P, F.tolist(), which.tolist(), pictures, True, True)
    chunk = bytearray(chunk)
    head = 32 + 12 * old.parts
    for i, c in enumerate(np.round(colour).astype(np.uint8)):
        chunk[head + i * 28 + 16:head + i * 28 + 19] = c.tobytes()
    at = head + len(V) * 28 + len(F) * 16
    for i in range(len(pictures)):
        flags, = struct.unpack_from('<I', chunk, at + i * 16 + 12)
        struct.pack_into('<I', chunk, at + i * 16 + 12, flags | ROOM)
    print(f'{name:12} {len(V)} corners, {len(F)} triangles (from {first}), {len(pictures)} pictures, {sum(a.nbytes for a in pictures) / 1e6:.1f} MB; '
          f'original {len(q)} faces, {len(keep)} of them stay; light {colour.mean(0).round().tolist()} of 128')
    return bytes(chunk)


def main():
    scripts, cache, images, state, out = sys.argv[1:6]
    names = sys.argv[6:] or list(ROOMS)
    discs = tts_extract.Discs(*images.split('|'))
    for name in names:
        chunk = build(name, Path(scripts), Path(cache), discs, Path(state))
        Path(out).write_bytes(struct.pack('<III', 1, ROOMS[name]['asset'], 0) + struct.pack('<II', 0, len(chunk)) + chunk + struct.pack('<II', 0, 0))


if __name__ == '__main__':
    main()
