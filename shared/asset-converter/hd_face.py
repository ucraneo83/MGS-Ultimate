"""Faces which can talk and blink: how far every point of a face moves when the mouth opens, widens or gets round, and when the eyes shut.

The models which play in The Twin Snakes' films have face bones; those for the game itself have none, but the same head in
the same place with the same pictures. So the film's head goes on the game's body. Face bones (children of 21, the head):
22-25 lower lip, 34-35 upper lip, 36-37 corners of the mouth, 42 jaw with 43-44, 26-27 the eyes, 45-46 lower lids,
47-49 and 50-52 upper lids from the temple to the nose.
"""
import numpy as np

JAW, HEAD, NECK, TURN = 42, 12, 11, np.radians(13)
SHUT = 1.  # how far the upper lid goes towards the lower one
# head of the game's model: the same head as it is in the films
FILM_HEADS = {
    ('r_sna', 0x0AF7A622): ('r_dmo0', 0x0A413BB1), ('sna_nod', 0x0A69B995): ('r_dmo0', 0x0A69BA9E),
    ('area26a', 0x0A1B5B80): ('2:demo26a', 0x0A1B5C89), ('r_tux', 0x0AF7A622): ('r_dmT04', 0x0A413BB1),
    ('mrl_def', 0x0AF13930): ('mrd_ttp', 0x0AF13A39), ('mrl_nop', 0x0A664C91): ('mrd_nop', 0x0A6F4C92),
    ('mrl_dis', 0x0A1030A2): ('mrd_dis', 0x0A1031AB), ('area15a', 0x0AF4985C): ('mrd_ttp', 0x0AF13A39),
    ('mrl_vst', 0x0AF13930): ('mrd_vst', 0x0A542092), ('area05a', 0x0A4136EC): ('demo05a', 0x0A4137F5),
    ('area08a', 0x0AF13B76): ('demo08a', 0x0AF13C7F), ('area11a', 0x0A6139B4): ('demo12b', 0x0A613ABD),
    ('area26a', 0x0AF39FE5): ('r_dmo02', 0x0A4139E8), ('area06b', 0x0A938C32): ('demo16b', 0x0A938D3B),
    ('area15a', 0x0A313AA9): ('demo15a', 0x0A313BB2), ('area20a', 0x0AD38CEA): ('2:demo20a', 0x0AD38DF3),
    ('area20a', 0x0A5292DF): ('2:demo20a', 0x0AD38DF3),
}
SPEAKERS = 'SMDBOLCWRPN'  # the letters of shared/cinematic-tools/speakers.py; a body's number is the place in here + 1
NAMES = dict(snake='S', meryl='M', darpa='D', baker='B', otacon='O', liquid='L', ocelot='C', wolf='W', raven='R', ninja='N')


def speaker(name):
    """Mantis's mask has no mouth; the Ninja's visor is shut until he takes it off."""
    if name == 'mantis unmasked':
        return SPEAKERS.index('P') + 1
    return SPEAKERS.index(NAMES[name.split()[0]]) + 1 if name.split()[0] in NAMES else 0


def of_head(model, group):
    """Whether a piece of a film model is part of the head or neck."""
    c = group['corners'][0] if group['corners'] else None
    bone = max(c['w'], key=lambda w: w[1])[0] if c and c['w'] else group['bone']
    if bone == NECK:
        return True
    while 0 <= bone < len(model.bones):
        if bone == HEAD:
            return True
        bone = model.bones[bone]['parent']
    return False


def talks(model):
    return len(model.bones) == 53 and any(b == JAW and w > .3 for g in model.groups for c in g['corners'] for b, w in c['w'])


def turn(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def shaded(normal, way):
    """The inside of the lips looks backwards and glowed in white specks at the corners of the mouth when light came from behind,
    because nothing throws a shadow in there. It takes the light of the lip's outside instead."""
    n, way = np.array(normal, float), np.array(way)
    size = np.linalg.norm(n)
    lip = np.abs(way[1]).max() > .5 or np.abs(way[2]).max() > 1
    if not lip or size == 0 or n[2] / size >= .2:
        return normal
    n = np.array([.2 * n[0] / size, -.5, .85])
    return n * size / np.linalg.norm(n)


def shapes(model):
    """For each of open, wide, round, eyes shut: {bone: (rotation, where its rest place goes)}."""
    at = [np.array(b['world'], float) for b in model.bones]
    jaw = at[JAW]
    size = (at[22][2] - jaw[2]) / 96  # Snake's is 96
    still = np.eye(3)
    opened = {b: (turn(TURN), at[b] + turn(TURN) @ (at[JAW] - jaw) if b == JAW else jaw + turn(TURN) @ (at[b] - jaw)) for b in (JAW, 43, 44, 22, 23)}
    opened.update({b: (turn(TURN * .85), jaw + turn(TURN * .85) @ (at[b] - jaw)) for b in (24, 25)})
    opened.update({b: (turn(TURN * .4), jaw + turn(TURN * .4) @ (at[b] - jaw)) for b in (36, 37)})
    opened.update({b: (still, at[b] + np.array([0, 1.5, 0]) * size) for b in (34, 35)})
    wide, rounded = {}, {}
    for side, (low, low2, up, corner) in ((1, (22, 24, 34, 36)), (-1, (23, 25, 35, 37))):
        for b, w, r in ((low, (0, 0, 0), (-2, 0, 4)), (low2, (2, 0, 0), (-5, 0, 4)), (up, (0, .5, 0), (-2, 0, 4)), (corner, (5, 1.5, -2), (-7, 0, 3))):
            wide[b] = still, at[b] + np.array([side * w[0], w[1], w[2]]) * size
            rounded[b] = still, at[b] + np.array([side * r[0], r[1], r[2]]) * size
    shut = {}
    for eye, low, (out, middle, inner) in ((26, 45, (47, 48, 49)), (27, 46, (50, 51, 52))):
        tilt = lambda b: np.arctan2(at[b][1] - at[eye][1], at[b][2] - at[eye][2])  # how high a lid stands over the eye
        gap = tilt(middle) - tilt(low)
        for b, share in ((middle, SHUT * .93), (out, SHUT * .95), (inner, SHUT * .93), (low, -.1)):
            shut[b] = turn(gap * share), at[eye] + turn(gap * share) @ (at[b] - at[eye])
    return [{b: (r, to, at[b]) for b, (r, to) in s.items()} for s in (opened, wide, rounded, shut)]


def moved(shape, point, weights):
    """How far one shape carries a point."""
    out = np.zeros(3)
    for b, w in weights:
        if b in shape:
            rotation, to, rest = shape[b]
            out += w * (rotation @ (point - rest) + to - point)
    return out


def asleep(V, UV, F, T, film):
    """Shuts the eyes of a sculpture without bones which has the same face as a film model: its points are found again by their
    places in the pictures, and go the way the film's lids would carry them. Returns the points and how well the two faces agree."""
    shut = shapes(film)[3]
    known = {}
    for g in film.groups:
        if of_head(film, g):
            for c in g['corners']:
                p = np.array(c['p'], float)
                known.setdefault((g['textures'][1], *np.round(np.array(c['uv'], float), 3)), []).append((p, moved(shut, p, c['w'])))
    place = {}  # corner: the points of the film's face with the same place in the same picture
    for t, (texture, *_) in zip(F, T):
        for i in t:
            place[i] = known.get((texture, *np.round(UV[i], 3)), [])
    sure = [i for i, k in place.items() if k and max(np.linalg.norm(p - k[0][0]) for p, _ in k) < .5]
    a, b = np.array([place[i][0][0] for i in sure]), np.array([V[i] for i in sure])
    good = np.ones(len(a), bool)
    for _ in range(12):  # turn and place, without the points which do not agree
        ca, cb = a[good].mean(0), b[good].mean(0)
        u, _, w = np.linalg.svd((a[good] - ca).T @ (b[good] - cb))
        R = (u @ np.diag([1, 1, np.sign(np.linalg.det(u @ w))]) @ w).T
        off = np.linalg.norm((a - ca) @ R.T + cb - b, axis=1)
        good = off <= max(1., np.median(off) * 2.5)
    out, count, found = V.copy(), 0, set()
    for (texture, *_), t in zip(T, F):  # places which were rounded the other way
        for i in t:
            place[i] = place[i] or [q for (other, x, y), k in known.items() if other == texture and abs(x - UV[i][0]) + abs(y - UV[i][1]) < .005 for q in k]
    for i, k in place.items():
        if k:
            far = [np.linalg.norm(R @ (p - ca) + cb - V[i]) for p, _ in k]
            p, way = k[int(np.argmin(far))]
            if min(far) < 6:
                found.add(i)
            if min(far) < 6 and np.abs(way).max() > .05:
                out[i] = V[i] + R @ way
                count += 1
    went = out - V
    for t in F:  # the tips of the lashes go with their roots
        root = [i for i in t if i in found and np.abs(went[i]).max() > .05]
        for i in t:
            if root and i not in found:
                out[i] = V[i] + went[min(root, key=lambda r: np.linalg.norm(V[r] - V[i]))]
    return out, f'eyes shut: {count} points, faces agree to {np.median(off):.2f}, {good.mean():.0%} of {len(a)}'
