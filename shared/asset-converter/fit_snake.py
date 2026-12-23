"""Fit the Twin Snakes versions of Snake onto the 16 joints of the original MGS1 model; write one local HD file.

    python3 fit_snake.py <mgsone-recomp/scripts> <cache folder> <extracted groups folder> <out.mgshd> [preview.png]

The third folder holds tts_r_sna, tts_area01a and tts_r_open, made by tts_extract.py. Needs numpy (and Pillow for the
preview); run it in WSL. The output holds game data: keep it on the owner's machines.

File (little-endian): 'MGSHD002', u32 bodies, then per body: u32 n, u32[n] original assets, u32 length, and a body:
'MGSHD001', u32 first asset, parts, vertices, triangles, textures, byte length; parts x f32[3] rest joint; vertices x
(i16[4] position x 16, f32[2] uv, i8[4] inward normal, u8[4] parts, u8[4] weights adding up to 255); triangles x
(u32[3] vertex, u32 texture); textures x (u32 width, height, byte offset, flags); RGBA8 pixels.
"""
import json
import struct
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tts_model

ASSET = 1974  # the sneaking suit: every body is fitted to its joints
PART = [0, 1, 1, 1, 2, 3, 4, 1, 7, 8, 9, 5, 6, 10, 11, 12, 12, 13, 14, 15, 15]  # Twin Snakes bone -> original part
SCALE = 0.93  # overall height ratio of the two bodies
SUIT_GAIN = (1.08, 1.0, 1.12)  # measured: the original suit is bluer; skin stays as it is
SUITS = (0x92B726, 0xB5766E)
HAIR_CAP, HAIR_STRANDS, HAIR_LIFT, HAIR_SOFTNESS = 0xDC1E74, 0xE01E74, 1.6, 0.6
HAIR_LAYERS = (0xDE1E74, 0xE01E74, 0x5B42B1)
GLASS, GLASS_GAIN = 0x0D4B57, 0.5  # goggles: half see-through over a dark face in the game
# Outfits of the original, by asset, and the pieces they are made of.
BODIES = (
    ((1974,), ('suit body', 'bare head')),                      # sneaking suit, from the lift on
    ((370, 2475), ('dock body', 'hood')),                       # hood, goggles, vest: playable at the dock
    ((371, 18647), ('suit body', 'hood')),                      # vest taken off in the lift
    ((368, 18645), ('dock body', 'bare head')),                 # vest, hood taken off
    ((369, 18646), ('dock body', 'hood', 'fins')),              # out of the water
    ((367, 18644, 19147), ('dock body', 'hood', 'fins', 'breather')),  # under water
)
FINNED = 369  # Twin Snakes has no swim fins: the original's own are kept


class Cache:
    def __init__(self, scripts, folder):
        sys.path.insert(0, scripts)
        from mgs_assets import kmd
        self.kmd, self.data = kmd, (Path(folder) / 'assets.mgsc').read_bytes()
        self.sec = {}
        for i in range(9):
            tag, off, _, _ = struct.unpack_from('<4sIII', self.data, 16 + i * 16)
            self.sec[tag.decode()] = off
        manifest = json.loads((Path(folder) / 'manifest.json').read_text(encoding='utf-8'))
        self.stage, self.textures = {}, {}
        for o in manifest['occurrences']:
            self.stage.setdefault(o['asset'], o['stage'])
            if manifest['assets'][o['asset']]['type'] == 'p':
                self.textures[o['stage'], int(o['id'], 16)] = manifest['assets'][o['asset']]['texture_index']

    def model(self, asset):
        """Joints, and per face: corner positions, texture coordinates, part, texture id."""
        rec = struct.unpack_from('<8I', self.data, self.sec['ASST'] + asset * 64 + 32)
        models = self.kmd(self.data[self.sec['SRCE'] + rec[4]:self.sec['SRCE'] + rec[4] + rec[5]], True)['models']
        joints, faces = [], []
        for m in models:
            joints.append((joints[m['parent']] if m['parent'] >= 0 else np.zeros(3)) + np.array(m['translation'], float))
        for i, m in enumerate(models):
            up = m['parent']
            pos = [joints[up] + np.array(models[up]['positions_i16'][v[3]][:3], float) if v[3] != -1 and up >= 0
                   else joints[i] + np.array(v[:3], float) for v in m['positions_i16']]
            ci, uv = m['corner_vertex_indices'], m['corner_uv_u8']
            for f in range(m['faces']):
                faces.append(([pos[ci[f * 4 + k]] for k in range(4)], [(uv[f * 4 + k][0] / 256, uv[f * 4 + k][1] / 256) for k in range(4)],
                              i, m['face_texture_ids'][f]))
        return np.array(joints), faces

    def image(self, stage, texture):
        w, h, fp, _, fc, nc, _, _ = struct.unpack_from('<8I', self.data, self.sec['TEXR'] + self.textures[stage, texture] * 32)
        index = np.frombuffer(self.data, np.uint8, w * h, self.sec['TEXI'] + fp)
        c = np.frombuffer(self.data, '<u4', nc, self.sec['PLTE'] + fc * 4)[index]
        rgb = [(c >> s & 31) * 255 // 31 for s in (0, 5, 10)]
        return np.stack(rgb + [np.where(c == 0, 0, 255)], -1).astype(np.uint8).reshape(h, w, 4)


def surface(tris, n=12):
    """Evenly spread points on triangles, with the triangle each came from."""
    area = np.linalg.norm(np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0]), axis=1)
    count = np.maximum(1, (area / area.mean() * n).astype(int))
    which = np.repeat(np.arange(len(tris)), count)
    r = np.random.default_rng(1).random((len(which), 2))
    flip = r.sum(1) > 1
    r[flip] = 1 - r[flip]
    t = tris[which]
    return t[:, 0] + r[:, :1] * (t[:, 1] - t[:, 0]) + r[:, 1:] * (t[:, 2] - t[:, 0]), which


def heights(bone, y):
    """Height in the original's rest pose for a height on one bone of the HD body (landmarks measured on both)."""
    marks = {'torso': ([-211, 20, 437, 550], [-272, -91, 297, 400]), 'head': ([463, 508, 754], [310, 339, 566]),
             'arm': ([-298, -115, 108, 403], [-372, -244, 5, 265]), 'leg': ([-1098, -956, -528, -63], [-1154, -1022, -566, -157])}
    a, b = marks['torso' if PART[bone] in (0, 1) else 'head' if PART[bone] in (5, 6) else
                 'arm' if PART[bone] in (2, 3, 4, 7, 8, 9) else 'leg']
    out = np.interp(y, a, b)
    out = np.where(y < a[0], b[0] + (y - a[0]) * SCALE, out)
    return np.where(y > a[-1], b[-1] + (y - a[-1]) * SCALE, out)


class Pieces:
    """Corners and triangles gathered from several models; bones 0-20 are shared by all of them."""
    def __init__(self):
        self.V, self.N, self.UV, self.W, self.F, self.T = [], [], [], [], [], []

    def add(self, model, wanted):
        for g in model.groups:
            if not wanted(g):
                continue
            first = len(self.V)
            for c in g['corners']:
                w = np.zeros(len(PART))
                for b, x in c['w']:
                    while b >= len(PART):  # face bones of the film models follow the head
                        b = model.bones[b]['parent']
                    w[b] += x
                self.V.append(c['p']); self.N.append(c['n']); self.UV.append(c['uv']); self.W.append(w)
            self.F += [[first + i for i in t] for t in g['triangles']]
            self.T += [g['textures'][1]] * len(g['triangles'])


def is_head(g):
    return g['mesh'] in (11, 12) or (g['mesh'] > 20 and g['bone'] == 11)


def fit(body, oface):
    """Measure how each bone maps onto the original; returns a function for any corners on the same bones."""
    V, W, F = np.array(body.V, float), np.array(body.W), np.array(body.F)
    otris = np.array([t for q, _, _, _ in oface for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3]))])
    oowner = np.repeat([p for _, _, p, _ in oface], 2)
    pts, which = surface(otris)
    powner = oowner[which]
    hd, hwhich = surface(V[F], 4)
    hbone = W[F].sum(1).argmax(1)[hwhich]
    limb = {2: (2, 3), 3: (3, 2), 4: (4,), 7: (7, 8), 8: (8, 7), 9: (9,),
            10: (10, 11), 11: (11, 10), 12: (12,), 13: (13, 14), 14: (14, 13), 15: (15,), 5: (5, 6)}
    lines = []
    for b, p in enumerate(PART):
        limbs = limb.get(p, (p,))
        a = hd[np.isin(hbone, [k for k in range(len(PART)) if PART[k] in limbs])]
        o = pts[np.isin(powner, limbs)]
        ay = heights(b, a[:, 1])
        lo, hi = max(ay.min(), o[:, 1].min()), min(ay.max(), o[:, 1].max())
        levels, slide = np.linspace(lo, hi, 9), []
        for y in levels:
            s, t = a[abs(ay - y) < (hi - lo) / 10], o[abs(o[:, 1] - y) < (hi - lo) / 10]
            mid = lambda q: (q[:, [0, 2]].min(0) + q[:, [0, 2]].max(0)) / 2
            slide.append(mid(t) - SCALE * mid(s) if len(s) > 3 and len(t) > 3 else (np.nan, np.nan))
        slide = np.array(slide)
        ok = ~np.isnan(slide[:, 0])
        if p in (0, 1, 5, 6):  # the middle of the body stays centred, and the chest keeps its own depth curve
            lines.append((np.zeros(2), np.array([0.0, np.median(slide[ok, 1])])))
        else:
            lines.append(np.polyfit(levels[ok], slide[ok], 1))

    def place(V, W):
        out = np.zeros_like(V)
        for b, line in enumerate(lines):
            y = heights(b, V[:, 1])
            q = np.stack([SCALE * V[:, 0] + line[0][0] * y + line[1][0], y, SCALE * V[:, 2] + line[0][1] * y + line[1][1]], 1)
            out += W[:, b:b + 1] * q
        return out
    fitted = place(V, W)
    near = [np.sqrt(((pts - q) ** 2).sum(1).min()) for q in surface(fitted[F], 1)[0][::7]]
    print(f'fit: distance to the original surface median {np.median(near):.1f}, 95% {np.percentile(near, 95):.1f}, of {np.ptp(fitted[:, 1]):.0f}')
    return place


def picture(texture, images):
    w, h, rgba, fmt = images[texture]
    a = np.frombuffer(rgba, np.uint8).reshape(h, w, 4).copy()
    rgb = a[..., :3].astype(float)
    if texture in SUITS:
        grey = np.clip(1 - (rgb[..., 0] - rgb[..., 2]) / 12, 0, 1)[..., None]
        rgb *= 1 + (np.array(SUIT_GAIN) - 1) * grey
    if texture == GLASS:
        rgb *= GLASS_GAIN
    if texture == HAIR_CAP:
        rgb *= HAIR_LIFT
    if texture in HAIR_LAYERS:  # the game blends these over the dark cap; solid, they need its colour mixed in
        cap = np.frombuffer(images[HAIR_CAP][2], np.uint8).reshape(-1, 4)[:, :3].mean(0) * HAIR_LIFT
        cover = np.clip(a[..., 3:4] / 255.0, 0, 1) * (HAIR_SOFTNESS if texture == HAIR_STRANDS else 1)
        rgb = rgb * cover + cap * (1 - cover)
    elif fmt == 6:
        pass  # a true cut-out, such as the eyelashes
    else:
        a[..., 3] = 255
    a[..., :3] = np.clip(np.round(rgb), 0, 255)
    return a


def pack(asset, joints, V, N, UV, P, F, T, pictures):
    """V in the original's rest pose, N outward, P weights per part, T picture index per triangle."""
    order = np.argsort(-P, 1)[:, :4]
    weight = np.take_along_axis(P, order, 1)
    weight = np.round(weight / weight.sum(1, keepdims=True) * 255).astype(int)
    weight[:, 0] += 255 - weight.sum(1)
    body = b''.join(struct.pack('<3f', *j) for j in joints)
    for i in range(len(V)):
        n = N[i] / max(1e-6, np.linalg.norm(N[i]))
        body += struct.pack('<4h2f4b4B4B', *np.round(V[i] * 16).astype(int), 0, *UV[i], *np.round(-n * 127).astype(int), 0,
                            *order[i], *weight[i])
    body += b''.join(struct.pack('<4I', *f, t) for f, t in zip(F, T))
    pixels = b''
    for a in pictures:
        body += struct.pack('<4I', a.shape[1], a.shape[0], len(pixels), int(a[..., 3].min() < 100))
        pixels += a.tobytes()
    body += pixels
    return struct.pack('<8s6I', b'MGSHD001', asset, len(joints), len(V), len(F), len(pictures), len(body)) + body


def main():
    cache, groups = Cache(sys.argv[1], sys.argv[2]), Path(sys.argv[3])
    joints, oface = cache.model(ASSET)
    model = {k: tts_model.Model(groups / f) for k, f in
             (('suit', 'tts_r_sna/0AF7A622.bin'), ('dock', 'tts_area01a/0AA5346D.bin'), ('breather', 'tts_r_open/0AB57FCE.bin'))}
    images = {}
    for f in ('tts_r_sna/13413AA8.bin', 'tts_area01a/13A5346D.bin', 'tts_r_open/13A53576.bin'):
        images.update(tts_model.textures(groups / f))
    whole = Pieces()
    whole.add(model['suit'], lambda g: True)
    place = fit(whole, oface)
    piece = {'suit body': ('suit', lambda g: not is_head(g)), 'bare head': ('suit', is_head),
             'dock body': ('dock', lambda g: not is_head(g)), 'hood': ('dock', is_head), 'breather': ('breather', lambda g: True)}
    out, previews = b'', []
    for assets, names in BODIES:
        parts = Pieces()
        for name in names:
            if name in piece:
                parts.add(model[piece[name][0]], piece[name][1])
        ids = sorted(set(parts.T))
        pictures = [picture(t, images) for t in ids]
        W = np.array(parts.W)
        V, N, UV = place(np.array(parts.V, float), W), np.array(parts.N, float), np.array(parts.UV, float)
        P = np.stack([W[:, [b for b in range(len(PART)) if PART[b] == p]].sum(1) for p in range(len(joints))], 1)
        F, T = [list(f) for f in parts.F], [ids.index(t) for t in parts.T]
        if 'fins' in names:
            fjoints, faces = cache.model(FINNED)
            _, boots = cache.model(BODIES[1][0][0])
            tip = {p: max(c[2] for q, _, o, _ in boots if o == p for c in q) for p in (12, 15)}
            fins = {t for q, _, p, t in faces if p in tip and max(c[2] for c in q) > tip[p] + 20}
            slots, more = {}, [[], [], [], []]
            for q, uv, p, t in faces:
                if p not in tip or t not in fins:
                    continue
                if t not in slots:
                    slots[t] = len(pictures)
                    pictures.append(cache.image(cache.stage[FINNED], t))
                n = np.cross(np.subtract(q[2], q[0]), np.subtract(q[1], q[0]))
                first = len(V) + len(more[0])
                for c, u in zip(q, uv):
                    more[0].append(c - fjoints[p] + joints[p]); more[1].append(n); more[2].append(u)
                    more[3].append(np.eye(len(joints))[p])
                F += [[first, first + 2, first + 1], [first, first + 3, first + 2]]
                T += [slots[t]] * 2
            print(f'  original swim fins: {len(more[0]) // 4} faces, textures {[hex(t) if isinstance(t, int) else t for t in slots]}')
            V, N, UV, P = (np.concatenate([a, np.array(b)]) for a, b in zip((V, N, UV, P), more))
        chunk = pack(assets[0], joints, V, N, UV, P, F, T, pictures)
        out += struct.pack(f'<{len(assets) + 2}I', len(assets), *assets, len(chunk)) + chunk
        print(f'{" + ".join(names):36} for {assets}: {len(V)} vertices, {len(F)} triangles, {len(pictures)} textures')
        previews.append((V[np.array(F)], UV[np.array(F)], N[np.array(F)], [pictures[t] for t in T]))
    out = struct.pack('<8sI', b'MGSHD002', len(BODIES)) + out
    Path(sys.argv[4]).write_bytes(out)
    print(f'{len(out) / 1e6:.2f} MB')

    if len(sys.argv) > 5:
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'model-validator'))
        from draw_model import draw
        from PIL import Image
        box = (np.array([-260.0, -1180, -260]), np.array([260.0, 600, 260]))
        sheet = Image.new('RGB', (230 * 2 * len(previews), 760))
        for i, (v, uv, n, tex) in enumerate(previews):
            for j, yaw in enumerate((0.0, 1.0)):
                sheet.paste(draw(v, uv, tex, yaw=yaw, box=box, nrm=n, size=(228, 760)), ((i * 2 + j) * 230, 0))
        sheet.save(sys.argv[5])


if __name__ == '__main__':
    main()
