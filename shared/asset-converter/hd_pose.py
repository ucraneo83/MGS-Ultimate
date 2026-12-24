"""People whom the original shows in one fixed pose, and Twin Snakes only standing: bend the HD body onto the original.

Used by hd_cast.py. Every joint of the Twin Snakes skeleton is turned until both surfaces lie closest (Gauss-Newton on
the joint angles, closest points in both directions). `start` gives a rough pose in degrees, else it could settle with
an arm in the place of a leg. The result is one rigid piece, like the original.
"""
import numpy as np

import hd_machines

BONES = (2, 11, 12, 4, 5, 6, 8, 9, 10, 13, 14, 15, 17, 18, 19)  # joints which may turn, parents first
UP = {2: 0, 11: 2, 12: 11, 4: 2, 5: 4, 6: 5, 8: 2, 9: 8, 10: 9, 13: 0, 14: 13, 15: 14, 17: 0, 18: 17, 19: 18}
MERGE = {0: 0, 1: 0, 2: 2, 3: 2, 7: 2, 16: 15, 20: 19}  # small bones follow a neighbour
RIG = dict(bones=BONES, up=UP, merge=MERGE, root=0, far=90, limit=55)


def turned(v):
    a = np.linalg.norm(v)
    if a < 1e-9:
        return np.eye(3)
    x, y, z = v / a
    K = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K


def placed(J, root, at, turns, scale, rig=RIG):
    """Rotation and shift of every joint group."""
    R, t = {rig['root']: root}, {rig['root']: at}
    for b in rig['bones']:
        p = rig['up'][b]
        t[b] = t[p] + R[p] @ (J[b] - J[p]) * scale
        R[b] = R[p] @ turns[b]
    return R, t


def solve(V, W, F, bones, target, scale, start, root, at=None, rounds=70, rig=RIG, joints=None):
    """V: corners standing; W: weight per body bone; target: triangles of the original. Gives the posed corners and rotations."""
    if joints is None:
        J = np.array([b['world'] for b in bones[:21]], float)
        J = J - J[0]
    else:
        J = joints
    BONES, UP = rig['bones'], rig['up']
    groups = (rig['root'],) + BONES
    G = np.zeros((len(V), len(groups)))
    for b in range(W.shape[1]):
        if W[:, b].any():
            G[:, groups.index(rig['merge'].get(b, b))] += W[:, b]
    rng = np.random.default_rng(3)
    tri = V[F]
    area = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1)
    pick = rng.choice(len(F), 1500, p=area / area.sum())
    bary = rng.dirichlet((1, 1, 1), 1500)
    S, SG = np.einsum('ij,ijk->ik', bary, tri[pick]), np.einsum('ij,ijk->ik', bary, G[F[pick]])
    area = np.linalg.norm(np.cross(target[:, 1] - target[:, 0], target[:, 2] - target[:, 0]), axis=1)
    pick = rng.choice(len(target), 1800, p=area / area.sum())
    T = np.einsum('ij,ijk->ik', rng.dirichlet((1, 1, 1), 1800), target[pick])
    turns = {b: turned(np.radians(np.array(start.get(b, (0, 0, 0)), float))) for b in BONES}
    first = dict(turns)

    def pose(points, w, root, at, turns):
        R, t = placed(J, root, at, turns, scale, rig)
        out = np.zeros_like(points)
        for i, g in enumerate(groups):
            out += w[:, i:i + 1] * ((points - J[g]) * scale @ R[g].T + t[g])
        return out, R, t

    if at is None:
        at = np.zeros(3)
        at = T.mean(0) - pose(S, SG, root, at, turns)[0].mean(0)
    below = {g: [i for i, h in enumerate(groups) if h == g or any(x == g for x in chain(h, UP))] for g in groups}
    best = None
    for k in range(rounds):
        P, R, t = pose(S, SG, root, at, turns)
        d1, i1 = hd_machines.closest(P, T)
        d2, i2 = hd_machines.closest(T, P)
        score = d1.mean() + d2.mean()
        if best is None or score < best[0]:
            best = (score, root, at, dict(turns))
        A = np.concatenate([P, P[i2]])
        B = np.concatenate([T[i1], T])
        w = np.concatenate([SG, SG[i2]])
        r = B - A
        d = np.linalg.norm(r, axis=1)
        q = 1 / (1 + (d / rig['far']) ** 2)  # far points count less: loose clothes, missing parts
        n = 3 + 3 * len(groups)
        H, g = np.zeros((n, n)), np.zeros(n)
        cols = [np.tile(np.eye(3)[:, None], (1, len(A), 1)).transpose(1, 2, 0)]
        for b in groups:
            m = w[:, below[b]].sum(1)[:, None]
            a = (A - t[b]) * m
            cols.append(np.stack([np.stack([0 * a[:, 0], -a[:, 2], a[:, 1]], 1), np.stack([a[:, 2], 0 * a[:, 0], -a[:, 0]], 1),
                                  np.stack([-a[:, 1], a[:, 0], 0 * a[:, 0]], 1)], 2))
        M = np.concatenate(cols, 2)  # points x 3 x unknowns
        H = np.einsum('i,ijk,ijl->kl', q, M, M)
        g = np.einsum('i,ijk,ij->k', q, M, r)
        size = np.trace(H[3:, 3:]) / (n - 3)
        lam = np.concatenate([np.full(3, 1e-3 * H[0, 0]), np.full(n - 3, .05 * size)])
        x = np.linalg.solve(H + np.diag(lam), g)
        x[3:] = np.clip(x[3:], -.25, .25)
        at = at + x[:3]
        root = turned(x[3:6]) @ root
        for j, b in enumerate(BONES):
            v = x[6 + 3 * j:9 + 3 * j]
            Rp = R[UP[b]]
            turns[b] = Rp.T @ turned(v) @ Rp @ turns[b]
            away = first[b].T @ turns[b]  # a light spring back to the start pose
            c = np.clip((np.trace(away) - 1) / 2, -1, 1)
            if np.arccos(c) > np.radians(rig['limit']):
                axis = np.array([away[2, 1] - away[1, 2], away[0, 2] - away[2, 0], away[1, 0] - away[0, 1]])
                axis /= max(np.linalg.norm(axis), 1e-9)
                turns[b] = first[b] @ turned(axis * np.radians(rig['limit']))
    score, root, at, turns = best
    out, R, _ = pose(V, G, root, at, turns)
    return out, sum(G[:, i][:, None, None] * R[g][None] for i, g in enumerate(groups)), score / 2


def chain(g, up=UP):
    while g in up:
        g = up[g]
        yield g


def original_faces(cache, asset, parts, V, N, UV, F, T, pictures, only=None):
    """Add the original faces of these parts."""
    slots, more = {}, [[], [], []]
    for q, uv, p, t in cache.model(asset)[1]:
        if p not in parts or only and t not in only:
            continue
        if t not in slots:
            slots[t] = len(pictures)
            pictures.append(cache.image(asset, t).copy())
        first = len(V) + len(more[0])
        n = np.cross(np.subtract(q[2], q[0]), np.subtract(q[1], q[0]))
        for c, u in zip(q, uv):
            more[0].append(c); more[1].append(n); more[2].append(u)
        F += [[first, first + 2, first + 1], [first, first + 3, first + 2]]
        T += [slots[t]] * 2
    if more[0]:
        V, N, UV = (np.concatenate([a, np.array(b, float)]) for a, b in zip((V, N, UV), more))
    return V, N, UV, F, T


def rot(*steps):
    M = np.eye(3)
    for axis, degrees in steps:
        v = np.zeros(3)
        v['xyz'.index(axis)] = np.radians(degrees)
        M = turned(v) @ M
    return M


SEATED = {13: (-80, 0, 0), 17: (-80, 0, 0), 14: (80, 0, 0), 18: (80, 0, 0), 4: (-40, 0, 0), 8: (-40, 0, 0), 5: (-60, 0, 0), 9: (-60, 0, 0)}
ON_THE_BACK = {13: (-35, 0, 0), 17: (-35, 0, 0), 14: (70, 0, 0), 18: (70, 0, 0), 4: (-20, 0, 0), 8: (-20, 0, 0), 5: (-60, 0, 0), 9: (-60, 0, 0)}
SPREAD = {4: (0, 0, -45), 8: (0, 0, 45)}
# `like`: the body of hd_cast.CAST; `skirt`: textures of the original coat which stay, instead of the HD legs;
# `thing`: a Twin Snakes model laid onto the original faces with these textures
POSED = {
    'helicopter pilot': dict(assets=(712,), like='armoured soldier', start={**SEATED, 4: (-65, 0, 0), 8: (-65, 0, 0), 5: (-15, 0, 0), 9: (-15, 0, 0)}, root=rot(), target=(0,), keep=(1,)),
    'liquid in the helicopter': dict(assets=(711,), like='liquid coat', start=SEATED, root=rot(),
                                     skirt=(13871, 13874, 13876, 13877, 13519, 13520, 13521)),
    'wolf lying': dict(assets=(11292,), like='wolf dying', start=ON_THE_BACK, root=rot(('x', -90), ('y', 90)),
                       thing=('r_cmmn', 0x0A660B97, .873, (16175, 63685, 63686, 63687))),
    'body in the cell': dict(assets=(5626,), like='darpa chief', start=SPREAD, root=rot(('x', 90))),
}


def build(name, cache, disc, cast):
    """cast: the module hd_cast, for its table, pieces, pictures and file format."""
    import tts_model
    m = POSED[name]
    asset = m['assets'][0]
    joints, faces = cache.model(asset)
    _, pieces, _ = cast.CAST[m['like']]
    groups, images, parts, B, bones = {}, {}, cast.Pieces(), None, None
    for p in pieces:
        files = groups.setdefault(p['group'], None) or groups.__setitem__(p['group'], disc.group(p['group'])) or groups[p['group']]
        model = tts_model.Model(files[p['id']])
        if B is None:
            bones, B = model.bones, [np.array(b['world']) for b in model.bones]
        key = 0x13000000 | model.archive
        for other in (p['group'], 'demo15a', 'r_dmo01', 'demo16c', 'r_open'):
            files = groups.get(other) or groups.setdefault(other, disc.group(other))
            if key in files:
                break
        for t, v in tts_model.textures(files[key]).items():
            images.setdefault(t, v)
        parts.add(model, p, B)
    V, N, UV, W, F = parts.arrays()
    skip = set(m.get('skirt', ())) | set(m['thing'][3] if 'thing' in m else ())
    split = lambda some: np.array([t for q, _, part, x in faces if (x in skip) == some and part in m.get('target', (part,)) for t in ((q[0], q[2], q[1]), (q[0], q[3], q[2]))], float)
    V, R, distance = solve(V, W, F, bones, split(False), .93, m['start'], m['root'])
    N = np.einsum('ijk,ik->ij', R, N)
    ids = sorted(set(parts.T))
    pictures = [cast.picture(t, images) for t in ids]
    T = [ids.index(t) for t in parts.T]
    F = [list(f) for f in F]
    note = f'distance {distance:.0f}'
    if 'skirt' in m:
        legs = W[:, 13:].sum(1)
        coat = [i for i, t in enumerate(F) if W[t, 2].mean() > .5]
        tint = cast.mean_colour(UV, [F[i] for i in coat], [T[i] for i in coat], pictures)
        stay = [i for i, t in enumerate(F) if legs[t].max() < .5]
        F, T = [F[i] for i in stay], [T[i] for i in stay]
        shade = np.mean([cache.image(asset, t)[..., :3].mean((0, 1)) for t in m['skirt']], 0)
        slots, more = {}, [[], [], []]
        for q, uv, _, t in faces:
            if t not in m['skirt']:
                continue
            if t not in slots:
                slots[t] = len(pictures)
                image = cache.image(asset, t).copy()
                image[..., :3] = np.clip(image[..., :3] * (.6 * tint.sum() / shade.sum()), 0, 255)
                pictures.append(image)
            first = len(V) + len(more[0])
            n = np.cross(np.subtract(q[2], q[0]), np.subtract(q[1], q[0]))
            for c, u in zip(q, uv):
                more[0].append(c); more[1].append(n); more[2].append(u)
            F += [[first, first + 2, first + 1], [first, first + 3, first + 2]]
            T += [slots[t]] * 2
        V, N, UV = (np.concatenate([a, np.array(b, float)]) for a, b in zip((V, N, UV), more))
    if 'thing' in m:
        group, ident, scale, _ = m['thing']
        files = disc.group(group)
        model = tts_model.Model(files[ident])
        look = dict(tts_model.textures(files[0x13000000 | model.archive]))
        v, n, uv, _, f, t = hd_machines.gather(model, None)
        target = split(True)
        e, Q, s, at = hd_machines.register(hd_machines.samples(v[f], 25), hd_machines.samples(target, 25), hd_machines.turns(False), False, scale)
        note += f', thing {e / 2:.0f}'
        F += [[len(V) + int(k) for k in c] for c in f]
        ids = sorted(set(t))
        T += [len(pictures) + ids.index(x) for x in t]
        pictures += [cast.picture(x, look) for x in ids]
        V, N, UV = np.concatenate([V, s * v @ Q.T + at]), np.concatenate([N, n @ Q.T]), np.concatenate([UV, uv])
    V, N, UV, F, T = original_faces(cache, asset, m.get('keep', ()), V, N, UV, F, T, pictures)
    used = np.zeros(len(V), bool)
    used[np.array(F)] = True
    where = np.cumsum(used) - 1
    V, N, UV, F = V[used], N[used], UV[used], [[int(where[i]) for i in f] for f in F]
    P = np.zeros((len(V), len(joints)))
    P[:, 0] = 1
    print(f'{name:20} {m["assets"]}: {len(F)} triangles, posed, {note}', flush=True)
    chunk = cast.pack(asset, joints, V, N, UV, P, F, T, pictures)
    return chunk, (V[np.array(F)], UV[np.array(F)], N[np.array(F)], [pictures[t] for t in T], faces, asset)
