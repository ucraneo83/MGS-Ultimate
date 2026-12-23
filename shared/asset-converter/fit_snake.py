"""Fit the Twin Snakes Snake onto the 16 joints of the original MGS1 model and write a local HD model file.

    python3 fit_snake.py <mgsone-recomp/scripts> <cache folder> <kmy> <texture archive> <out.mgshd> [preview.png]

Needs numpy (and Pillow for the preview); run it in WSL. The output holds game data: keep it in assets-local.

File (little-endian): 'MGSHD001', u32 asset, parts, vertices, triangles, textures, byte length; parts x f32[3] rest
joint; vertices x (i16[4] position x 16, f32[2] uv, i8[4] inward normal, u8[4] parts, u8[4] weights adding up to 255);
triangles x (u32[3] vertex, u32 texture); textures x (u32 width, height, byte offset, flags); RGBA8 pixels.
"""
import json
import struct
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tts_model

ASSET = 1974
PART = [0, 1, 1, 1, 2, 3, 4, 1, 7, 8, 9, 5, 6, 10, 11, 12, 12, 13, 14, 15, 15]  # Twin Snakes bone -> original part
SCALE = 0.93  # overall height ratio of the two bodies
SUIT, SUIT_GAIN = 0x92B726, (1.08, 1.0, 1.12)  # measured: the original suit is bluer; skin stays as it is
HAIR_CAP, HAIR_STRANDS, HAIR_LIFT, HAIR_SOFTNESS = 0xDC1E74, 0xE01E74, 1.6, 0.6


def original(scripts, cache):
    sys.path.insert(0, scripts)
    from mgs_assets import kmd
    data = (Path(cache) / 'assets.mgsc').read_bytes()
    sec = {}
    for i in range(9):
        tag, off, _, _ = struct.unpack_from('<4sIII', data, 16 + i * 16)
        sec[tag.decode()] = off
    rec = struct.unpack_from('<8I', data, sec['ASST'] + ASSET * 64 + 32)
    models = kmd(data[sec['SRCE'] + rec[4]:sec['SRCE'] + rec[4] + rec[5]], True)['models']
    joints, tris, owner = [], [], []
    for m in models:
        base = joints[m['parent']] if m['parent'] >= 0 else np.zeros(3)
        joints.append(base + np.array(m['translation'], float))
    for i, m in enumerate(models):
        pos = []
        for v in m['positions_i16']:
            if v[3] != -1 and m['parent'] >= 0:
                pos.append(joints[m['parent']] + np.array(models[m['parent']]['positions_i16'][v[3]][:3], float))
            else:
                pos.append(joints[i] + np.array(v[:3], float))
        ci = m['corner_vertex_indices']
        for f in range(m['faces']):
            q = [pos[ci[f * 4 + k]] for k in range(4)]
            tris += [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
            owner += [i, i]
    return np.array(joints), np.array(tris), np.array(owner)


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


def main():
    joints, otris, oowner = original(sys.argv[1], sys.argv[2])
    model, images = tts_model.Model(sys.argv[3]), tts_model.textures(sys.argv[4])
    V, N, UV, W, F, TX, ids = [], [], [], [], [], [], []
    for g in model.groups:
        colour = g['textures'][1]
        if colour not in ids:
            ids.append(colour)
        first = len(V)
        for c in g['corners']:
            V.append(c['p']); N.append(c['n']); UV.append(c['uv'])
            w = np.zeros(len(PART))
            for b, x in c['w']:
                w[b] += x
            W.append(w)
        F += [[first + i for i in t] for t in g['triangles']]
        TX += [ids.index(colour)] * len(g['triangles'])
    V, N, UV, W, F, TX = np.array(V, float), np.array(N, float), np.array(UV, float), np.array(W), np.array(F), np.array(TX)
    pts, which = surface(otris)
    powner = oowner[which]
    hd, hwhich = surface(V[F], 4)
    hbone = W[F].sum(1).argmax(1)[hwhich]
    # Every bone maps heights by landmarks; across, it is scaled, then slid so its cross-sections meet the original's.
    fitted = np.zeros_like(V)
    limb = {0: (0,), 1: (1,), 2: (2, 3), 3: (3, 2), 4: (4,), 5: (5, 6), 6: (6,), 7: (7, 8), 8: (8, 7), 9: (9,),
            10: (10, 11), 11: (11, 10), 12: (12,), 13: (13, 14), 14: (14, 13), 15: (15,)}
    for b, p in enumerate(PART):
        a = hd[np.isin(hbone, [k for k in range(len(PART)) if PART[k] in limb[p]])]
        o = pts[np.isin(powner, limb[p])]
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
            line = [np.zeros(2), np.array([0.0, np.median(slide[ok, 1])])]
        else:
            line = np.polyfit(levels[ok], slide[ok], 1)
        y = heights(b, V[:, 1])
        q = np.stack([SCALE * V[:, 0] + line[0][0] * y + line[1][0], y, SCALE * V[:, 2] + line[0][1] * y + line[1][1]], 1)
        fitted += W[:, b:b + 1] * q
        print(f'bone {b:2} -> part {p:2}: slide x {np.round(line[1][0] + line[0][0] * levels[[0, -1]], 1)} z {np.round(line[1][1] + line[0][1] * levels[[0, -1]], 1)}')
    parts = np.zeros((len(V), len(joints)))
    for b, p in enumerate(PART):
        parts[:, p] += W[:, b]
    # distance from the fitted HD surface to the original one, as a check of the fit
    near = [np.sqrt(((pts - q) ** 2).sum(1).min()) for q in surface(fitted[F], 1)[0][::7]]
    print(f'distance to the original surface: median {np.median(near):.1f}, 95% {np.percentile(near, 95):.1f}, of a body {fitted[:, 1].max() - fitted[:, 1].min():.0f} tall')

    order = np.argsort(-parts, 1)[:, :4]
    weight = np.take_along_axis(parts, order, 1)
    weight = np.round(weight / weight.sum(1, keepdims=True) * 255).astype(int)
    weight[:, 0] += 255 - weight.sum(1)
    pixels, table = b'', []
    for t in ids:
        w, h, rgba, _ = images[t]
        a = np.frombuffer(rgba, np.uint8).reshape(h, w, 4).copy()
        cut = a[..., 3].min() < 100
        rgb = a[..., :3].astype(float)
        if t == SUIT:
            grey = np.clip(1 - (rgb[..., 0] - rgb[..., 2]) / 12, 0, 1)[..., None]
            rgb *= 1 + (np.array(SUIT_GAIN) - 1) * grey
        if t == HAIR_CAP:
            rgb = rgb * HAIR_LIFT
        if cut:  # the game blends these layers over the dark cap; solid, they need its colour mixed in
            cap = np.frombuffer(images[HAIR_CAP][2], np.uint8).reshape(-1, 4)[:, :3].mean(0) * HAIR_LIFT
            cover = np.clip(a[..., 3:4] / 255.0, 0, 1) * (HAIR_SOFTNESS if t == HAIR_STRANDS else 1)
            rgb = rgb * cover + cap * (1 - cover)
        else:
            a[..., 3] = 255
        a[..., :3] = np.clip(np.round(rgb), 0, 255)
        table.append((w, h, len(pixels), int(cut)))
        pixels += a.tobytes()
        print(f'texture {t:08X} {w}x{h}' + (' with see-through parts' if cut else ''))
    body = b''.join(struct.pack('<3f', *j) for j in joints)
    for i in range(len(V)):
        n = N[i] / max(1e-6, np.linalg.norm(N[i]))
        body += struct.pack('<4h2f4b4B4B', *np.round(fitted[i] * 16).astype(int), 0, *UV[i], *np.round(-n * 127).astype(int), 0,
                            *order[i], *weight[i])
    body += b''.join(struct.pack('<4I', *f, t) for f, t in zip(F, TX)) + b''.join(struct.pack('<4I', *t) for t in table) + pixels
    Path(sys.argv[5]).write_bytes(struct.pack('<8s6I', b'MGSHD001', ASSET, len(joints), len(V), len(F), len(ids), len(body)) + body)
    print(f'{len(V)} vertices, {len(F)} triangles, {len(body) / 1e6:.2f} MB')

    if len(sys.argv) > 6:
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'model-validator'))
        from draw_model import draw
        from PIL import Image
        img = [np.frombuffer(images[t][2], np.uint8).reshape(images[t][1], images[t][0], 4) for t in ids]
        box = (np.array([-330.0, -1170, -330]), np.array([330.0, 640, 330]))
        hdt, uvt = fitted[F], UV[F]
        views = []
        for yaw in (0, 1.57):
            views.append(draw(hdt, uvt, [img[t] for t in TX], yaw=yaw, box=box, nrm=N[F], size=(300, 720)))
            views.append(draw(otris[:, ::-1], uvt[:1].repeat(len(otris), 0), [(190, 150, 90)] * len(otris), yaw=yaw, box=box, size=(300, 720)))
            both = np.concatenate([hdt, otris[:, ::-1]])
            views.append(draw(both, np.concatenate([uvt, uvt[:1].repeat(len(otris), 0)]), [(90, 140, 210)] * len(hdt) + [(230, 150, 60)] * len(otris), yaw=yaw, box=box, size=(300, 720)))
        sheet = Image.new('RGB', (300 * len(views), 720))
        for i, v in enumerate(views):
            sheet.paste(v, (300 * i, 0))
        sheet.save(sys.argv[6])


if __name__ == '__main__':
    main()
