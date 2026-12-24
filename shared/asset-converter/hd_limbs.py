"""Hands seen close up, and an empty uniform: pieces of an HD body, bent onto the original. Used by hd_cast.py.

The film bodies of Twin Snakes have 17 finger bones for each hand (from 53 the right one, from 70 the left one: palm;
index, middle finger and thumb with three each; edge of the palm; ring and little finger with three each). The file has
no joints for them: a joint is the middle of the corners which two neighbours share. `hd_pose.solve` turns them.
"""
import numpy as np

import hd_machines
import hd_pose
import tts_model

RIGHT, LEFT = 53, 70


def hand_rig(first):
    """Bones 0 forearm, 1 hand, then thumb, index, middle, ring, little finger with three each."""
    up = {1: 0}
    order = [60, 61, 62, 54, 55, 56, 57, 58, 59, 64, 65, 66, 67, 68, 69]
    name = {5 if first == RIGHT else 9: 0, 6 if first == RIGHT else 10: 1, first: 1, first + 10: 1}
    for i, b in enumerate(order):
        name[b - RIGHT + first] = 2 + i
        up[2 + i] = 1 if i % 3 == 0 else 1 + i
    return name, dict(bones=tuple(range(1, 17)), up=up, merge={}, root=0, far=14, limit=80)


def L(assets, body, limbs, **how):
    return dict(assets=assets, body=body, limbs=limbs, **how)


def hand(target, along=(0, -1, 0), sides=(RIGHT, LEFT), curl=(10, 35), **how):
    """target: parts of the original; along: where the arm points; every roll about it is tried."""
    return dict(kind='hand', target=target, along=along, sides=sides, curl=curl, **how)


LIQUID, DARPA, MERYL = ('2:demo51a', 0x0ABDD9C2), ('demo05a', 0x0A4137F5), ('mrl_dmo', 0x0AF13A39)
UNIFORM = ('mrl_dis', 0x0A1030A2)
ROLLS = [hd_pose.rot(('y', g)) for g in range(0, 360, 45)]
SLEEVES = [{4: (a, 0, -b), 8: (c, 0, d)} for a, b in ((0, 0), (0, 60), (-60, 0)) for c, d in ((0, 0), (0, 60), (-60, 0))]
SIT = {13: (-80, 0, 0), 17: (-80, 0, 0), 14: (80, 0, 0), 18: (80, 0, 0)}


def cloth(target, bones, *starts, **how):
    return dict(kind='cloth', target=target, bones=bones, starts=starts, roots=how.pop('roots', ROLLS), **how)


REACH = lambda: [hand((0,), scale=1, beyond=70, sides=(LEFT,), rolls=(0,))]
TORSO, TROUSERS, BOOTS = (1, 2, 3, 4, 5, 7, 8, 9), (0, 13, 14, 17, 18), (15, 16, 19, 20)
CLOTHES = [cloth((1, 2, 3, 5), TORSO, *SLEEVES, scale=1), cloth((6,), TROUSERS, SIT), cloth((4,), BOOTS, {})]
LIMBS = {
    'empty uniform': L((8445,), UNIFORM, CLOTHES, keep=(0,)),
    'empty uniform seen first': L((7866,), UNIFORM, CLOTHES, like=(8445, ((1,), (3,), (3,))), keep=(3,), keep_pictures=(7433, 57528)),
    'reaching hand 1': L((15658,), LIQUID, REACH(), gain=1.6),
    'reaching hand 2': L((15659,), LIQUID, REACH(), gain=1.6),
    'reaching hand 3': L((15660,), LIQUID, REACH(), gain=1.6),
    'reaching hand 4': L((15661,), LIQUID, REACH(), gain=1.6),
    'chief gives the card': L((4538,), DARPA, [hand((0, 1), along=(0, 0, 1), sides=(RIGHT,), curl=(10, 35, 60), beyond=60)], card=(('demo05a', 0x0A2B1AFF), 4540, (2, 3))),
    'meryl gives the card': L((8446,), MERYL, [hand((0, 1, 2, 3), along=(0, 0, 1), sides=(RIGHT,), curl=(35, 60, 80), beyond=60)], card=(('demo10a', 0x0A57941E), 8447, (4, 5))),
}


def fit_cloth(model, how, target):
    """Part of a uniform without anybody in it: one group of bones onto one group of original parts."""
    V, N, UV, B, F, T = hd_machines.gather(model, None)
    W = np.zeros((len(V), 21))
    for i, (_, own, w) in enumerate(B):
        for b, x in w:
            W[i, b if b < 21 else 6 if b < 70 else 10] += x
    top = W.argmax(1)
    ok = [k for k, f in enumerate(F) if np.isin(top[f], how['bones']).all() and T[k][0] not in how.get('without', ())]
    F, T = F[ok], [T[k] for k in ok]
    best = None
    for root in how['roots']:
        for start in how['starts']:
            e = hd_pose.solve(V, W, F, model.bones, target, how.get('scale', .93), start, root, rounds=10)[2]
            if best is None or e < best[0]:
                best = (e, start, root)
    v, R, e = hd_pose.solve(V, W, F, model.bones, target, how.get('scale', .93), *best[1:], rounds=70)
    return v, np.einsum('ijk,ik->ij', R, N), UV, F, T, f'distance {e:.0f}'


def arm(model, first):
    """Corners, triangles and weights of one forearm with its hand, and the joints of its rig."""
    name, rig = hand_rig(first)
    V, N, UV, B, F, T = hd_machines.gather(model, None)
    own = np.zeros((len(V), 17))
    out = np.zeros(len(V))
    shared = {}
    for i, (_, _, w) in enumerate(B):
        for b, x in w:
            if b in name:
                own[i, name[b]] += x
            else:
                out[i] += x
        ids = {name[b] for b, _ in w if b in name}
        for a in ids:
            for b in ids:
                if rig['up'].get(b) == a:
                    shared.setdefault(b, []).append(V[i])
    J = np.zeros((17, 3))
    J[0] = model.bones[5 if first == RIGHT else 9]['world']
    J[1] = model.bones[6 if first == RIGHT else 10]['world']
    for b in range(2, 17):
        if b in shared:
            J[b] = np.mean(shared[b], 0)
        else:  # a stiff joint: between the middles of both
            J[b] = (V[own[:, b] > .6].mean(0) + V[own[:, rig['up'][b]] > .6].mean(0)) / 2
    near = np.linalg.norm(V[:, None] - J[None], axis=2)  # clothes at the hip use some of these bone numbers too
    near[:, 0] = np.linalg.norm(np.cross(V - J[0], J[1] - J[0]), axis=1) / np.linalg.norm(J[1] - J[0])
    ok = [k for k, f in enumerate(F) if out[f].max() < .6 and own[f].sum(1).min() > .3 and near[f].min(1).max() < 80]
    own /= np.maximum(own.sum(1, keepdims=True), 1e-6)
    used = np.unique(F[ok])
    where = np.full(len(V), -1)
    where[used] = np.arange(len(used))
    return V[used], N[used], UV[used], own[used], where[F[ok]], [T[k] for k in ok], J, rig


def fit_hand(model, how, target):
    d = np.array(how['along'], float)
    down = np.array([0, -1.0, 0])
    axis = np.cross(down, d)
    to = hd_pose.turned(axis / max(np.linalg.norm(axis), 1e-9) * np.arccos(np.clip(down @ d, -1, 1)))
    best = None
    for first in how['sides']:
        V, N, UV, W, F, T, J, rig = arm(model, first)
        side = 1 if first == RIGHT else -1
        tip = (target.reshape(-1, 3) @ d).max()
        for roll in how.get('rolls', range(0, 360, 45)):
            for curl in how['curl']:
                root = hd_pose.turned(d * np.radians(roll)) @ to
                start = {b: (0, 0, side * curl) for b in range(5, 17)}
                scale = how.get('scale', .92)
                at = target.reshape(-1, 3).mean(0)
                at = at - d * (at @ d) + d * (tip - scale * np.linalg.norm(J[10] - J[0]) * 1.12)
                low = tip - (target.reshape(-1, 3) @ d).min()
                reach = (V - J[0]) @ down * scale
                f = F[(reach[F].max(1) > reach.max() - low - 25)]  # not the part of the arm which the original has not
                v, R, e = hd_pose.solve(V, W, f, None, target, scale, start, root, at, rounds=how.get('rounds', 14), rig=rig, joints=J)
                if best is None or e < best[0]:
                    best = (e, first, roll, curl, root, at, start, f)
    e, first, roll, curl, root, at, start, f = best
    V, N, UV, W, F, T, J, rig = arm(model, first)
    v, R, e = hd_pose.solve(V, W, f, None, target, how.get('scale', .92), start, root, at, rounds=70, rig=rig, joints=J)
    n = np.einsum('ijk,ik->ij', R, N)
    v, n, UV, F, T = cut(v, n, UV, F, T, d, (target.reshape(-1, 3) @ d).min() - how.get('beyond', 25))
    return v, n, UV, F, T, f'distance {e:.1f}, {"right" if first == RIGHT else "left"} hand, roll {roll}, curl {curl}'


def cut(V, N, UV, F, T, d, low):
    """A clean cut across the arm, a little beyond the end of the original."""
    corners, out, tex = [], [], []
    X = np.concatenate([V, N, UV], 1)
    for f, t in zip(F, T):
        ring = []
        for a, b in zip(X[f], X[np.roll(f, -1)]):
            x, y = a[:3] @ d - low, b[:3] @ d - low
            if x >= 0:
                ring.append(a)
            if x * y < 0:
                ring.append(a + (b - a) * x / (x - y))
        for k in range(1, len(ring) - 1):
            out.append([len(corners), len(corners) + 1, len(corners) + 2])
            corners += [ring[0], ring[k], ring[k + 1]]
            tex.append(t)
    X = np.array(corners)
    return X[:, :3], X[:, 3:6], X[:, 6:], np.array(out), tex


def build(name, cache, disc, cast):
    m = LIMBS[name]
    asset = m['assets'][0]
    joints, faces = cache.model(asset)
    group, ident = m['body']
    files = disc.group(group)
    model = tts_model.Model(files[ident])
    images = dict(tts_model.textures(files[0x13000000 | model.archive]))
    V, N, UV, F, T, pictures, note = [np.zeros((0, 3))], [np.zeros((0, 3))], [np.zeros((0, 2))], [], [], [], []

    def add(v, n, uv, f, t, look):
        first = sum(map(len, V))
        V.append(v); N.append(n); UV.append(uv)
        ids = sorted(set(t))
        F.extend([[first + int(k) for k in c] for c in f])
        T.extend([len(pictures) + ids.index(x) for x in t])
        for x in ids:
            a = cast.picture(x, look)
            a[..., :3] = np.clip(a[..., :3] * float(m.get('gain', 1)), 0, 255)
            pictures.append(a)

    if 'like' in m:  # the same thing, elsewhere: fitted there, then carried over
        faces = cache.model(m['like'][0])[1]
    for i, how in enumerate(m['limbs']):
        target = np.array([t for q, _, p, _ in faces if p in how['target'] for t in ((q[0], q[2], q[1]), (q[0], q[3], q[2]))], float)
        v, n, uv, f, t, text = (fit_hand if how['kind'] == 'hand' else fit_cloth)(model, how, target)
        note.append(text)
        if 'like' in m:
            R, at, far = hd_machines.same(cache, m['like'][0], asset, m['like'][1][i])
            v, n = v @ R.T + at, n @ R.T
            note.append(f'copy {far:.0f}')
        add(v, n, uv, f, t, images)
    if 'card' in m:  # lies in the fingers just like the card which is an object of its own
        (group, ident), like, parts = m['card']
        files = disc.group(group)
        card = tts_model.Model(files[ident])
        look = dict(tts_model.textures(files[0x13000000 | card.archive]))
        v, n, uv, _, f, t = hd_machines.gather(card, None)
        R, at, far = hd_machines.same(cache, like, asset, parts)
        s = np.array([1.33, 1.16, 1])
        add((v * s + (0, 32.5, 0)) @ R.T + at, (n / s) @ R.T, uv, f, t, look)
        note.append(f'card {far:.1f}')
    V, N, UV = (np.concatenate(x) for x in (V, N, UV))
    V, N, UV, F, T = hd_pose.original_faces(cache, asset, m.get('keep', ()), V, N, UV, F, T, pictures, m.get('keep_pictures'))
    faces = cache.model(asset)[1]
    used = np.zeros(len(V), bool)
    used[np.array(F)] = True
    where = np.cumsum(used) - 1
    V, N, UV, F = V[used], N[used], UV[used], [[int(where[i]) for i in f] for f in F]
    N = N / np.maximum(np.linalg.norm(N, axis=1), 1e-6)[:, None]
    P = np.zeros((len(V), len(joints)))
    P[:, 0] = 1
    print(f'{name:20} {m["assets"]}: {len(F)} triangles, ' + '; '.join(note), flush=True)
    chunk = cast.pack(asset, joints, V, N, UV, P, F, T, pictures)
    return chunk, (V[np.array(F)], UV[np.array(F)], N[np.array(F)], [pictures[t] for t in T], faces, asset)
