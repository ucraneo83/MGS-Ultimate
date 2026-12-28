"""Fit Twin Snakes characters onto the skeletons of the original MGS1 models; write one local HD file.

    python3 hd_cast.py <mgsone-recomp/scripts> <cache folder> <Twin Snakes disc 1 image> <out.mgshd> [preview folder] [names...]

Needs numpy (and Pillow for previews); run it in WSL. The output holds game data: keep it on the owner's machines.

File (little-endian): 'MGSHD007', u32 bodies, then per body: u32 n, u32[n] original assets, u64 the original's parts which
it replaces (0: all; the others stay), u32 length, a body, u32 who it is (hd_face.SPEAKERS, 0: nobody who talks), u32 points
which move with the mouth, each: u32 vertex, i16[4][3] its way in steps for open, wide, round and eyes shut, u32 limbs with
joints of their own, each: u32[4] parts (what it hangs on, upper, lower, end), f32[3][3] where upper, lower and end begin at rest. After the bodies the
speech of the films (shared/cinematic-tools/mgs_speech.py), or nothing. A body:
'MGSHD001', u32 first asset, parts, vertices, triangles, textures, byte length; parts x f32[3] rest joint; vertices x
(i16[3] position x steps, i16 steps per unit (0: 16), f32[2] uv, i8[4] inward normal, u8[4] parts, u8[4] weights adding up to 255); triangles x
(u32[3] vertex, u32 texture); textures x (u32 width, height, byte offset, flags: 1 cut-out, 2 draw the body first, 4 one-sided, 8 glass, 16 hair, 32 does not repeat); RGBA8 pixels.
"""
import json
import os
import struct
import sys
from pathlib import Path

os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')  # several bodies are made at once: more threads each only get in the way

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hd_face
import hd_limbs
import hd_machines
import hd_pose
import hd_weapons
import tts_extract
import tts_model

# Roles: 0 hips, 1 chest, 2-4 right arm, 5 neck, 6 head, 7-9 left arm, 10-12 right leg, 13-15 left leg.
ROLE = [0, 1, 1, 1, 2, 3, 4, 1, 7, 8, 9, 5, 6, 10, 11, 12, 12, 13, 14, 15, 15]  # Twin Snakes bone -> role
COMMON = tuple(range(16))
SHAPES = {  # original part of each role, by the parents of the original's parts
    (-1, 0, 1, 2, 3, 1, 5, 1, 7, 8, 0, 10, 11, 0, 13, 14): COMMON,
    (-1, 0, 1, 2, 3, 1, 5, 1, 7, 8, 0, 10, 11, 0, 13, 14, 5): COMMON,  # Wolf's hair, the Ninja's visor
    (-1, 0, 1, 2, 3, 4, 1, 6, 1, 8, 9, 0, 11, 12, 0, 14, 15): (0, 1, 2, 3, 4, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16),  # Ocelot, gun
    (-1, 0, 1, 2, 3, 1, 5, 1, 7, 8, 9, 0, 11, 12, 0, 14, 15): (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 12, 13, 14, 15, 16),
    # Baker: one free arm (his left), the other under the coat
    (-1, 0, 1, 2, 1, 1, 1, 6, 0, 0, 9, 10, 0, 12, 13): (0, 1, 1, 1, 1, 6, 7, 1, 2, 3, 9, 10, 11, 12, 13, 14),
}
SNAKE_SUITS = (0x92B726, 0xB5766E)
SUIT_GAIN = (1.08, 1.0, 1.12)  # measured: the original suit is bluer; skin stays as it is
HAIR_CAP, HAIR_STRANDS, HAIR_LIFT, HAIR_SOFTNESS = 0xDC1E74, 0xE01E74, 1.6, 0.6
SNAKE_HAIR = (0xDE1E74, 0xE01E74)
CAPS = {0xDC1E74: (0, 1), 0x33B709: (.83, .6)}  # where the scalp is in its picture: from this column, down to this row
# Textures whose alpha is glass: the game mixes them with what is behind.
# How much of it is kept: under 1 it is clearer than in Twin Snakes.
SEE_THROUGH = {0x0D4B57: 2.15,  # diving goggles: see SMOKED
               0xE5B2C0: 1, 0x2E7E5B: 1, 0x7D4616: 1,  # visors of the gas and tower soldiers, lenses of Mantis's mask
               0x309FB3: .9, 0x2968B8: 1, 0x4191A7: 1, 0x991BE0: 1}  # helicopter, snowmobile, jeep, broken windshield
# Glass which is too light in Twin Snakes: how much of its colour is kept. The original's diving goggles are black with a
# small glint; bright orange shone out of the dark pod. Now dark amber, and the eyes just show.
SMOKED = {0x0D4B57: .18}
FINNED, BOOTED = 369, 370  # Twin Snakes has no swim fins: the original's own are kept


def is_head(g):
    return g['mesh'] in (11, 12) or (g['mesh'] > 20 and g['bone'] in (11, 12))


def is_leg(g):
    return g['mesh'] == 0 or 13 <= g['mesh'] <= 20 or (g['mesh'] > 20 and (g['bone'] <= 0 or 13 <= g['bone'] <= 20))


def P(group, ident, pick=None, **how):
    return dict(group=group, id=ident, pick=pick, **how)


SUIT, DOCK = ('r_sna', 0x0AF7A622), ('area01a', 0x0AA5346D)
NOT_HEAD = lambda g: not is_head(g)
BANDAGED = lambda g: g['mesh'] == 0 or 13 <= g['mesh'] <= 20 or 32 <= g['mesh'] <= 36  # legs without the vest
GUN_ARM = lambda g: g['mesh'] in (4, 5, 6) or (g['mesh'] > 20 and g['bone'] in (4, 5, 6))
NOT_GUN_ARM = lambda g: not GUN_ARM(g) and not 21 <= g['mesh'] <= 37  # nor the fingers of that arm
LIQUID_HAIR = P('r_dmo01', 0x0AC0422F, at=11)  # hair of its own skeleton hangs from the neck joint
GLASSES = P('area11a', 0x0A0BCCEC, shift=(0, 534, 68))  # Otacon's; measured from his eyelashes
# The guards' eyes and lids are models of their own, set into the holes of their masks (origin: the head joint, 540 high).
EYES = {0x0A26E012: P('area01a', 0x0AC205A8, shift=(0, 540, 0)), 0x0A23E574: P('area04a', 0x0A3FED55, shift=(0, 540, 0)),
        0x0A914575: P('area04a', 0x0A220AA6, shift=(0, 540, 0)), 0x0A112BEC: P('area09a', 0x0AB7DA9B, shift=(0, 540, 0)),
        0x0A656E74: P('demo09a', 0x0AAF0E86, shift=(0, 540, 0))}
# Without his coat Ocelot's hair hangs down (under the collar it is not seen, as in the original), and Liquid wears his dog tags: models apart as well.
MANE, TAGS = P('demo16c', 0x0A480647, at=12), P('area26a', 0x0A11FD24, at=2, hold=2)
# The DARPA chief's tie, and of the coat over Baker's shoulders the empty sleeves and what hangs from the belt.
TIE = P('area05a', 0x0A41776B, at=2, hold=2)
COAT = [P('demo06b', 0x0A69841E, at=3, centre=True, hold=2), P('demo06b', 0x0A63841E, at=3, centre=True, hold=2), P('demo06b', 0x0A66BA44, at=1, hold=1, legs=True)]
# Meryl's fringe hangs in the wind of its own, as a model apart; without it her forehead is bare and far too high.
FRINGE = P('mrd_nop', 0x0A2916F0, at=12)
# Wolf's whole wig. (The films' other one, 0x0A92C28C, is made for a turned shot: open at the back, the fringe over the wrong eye.)
WOLF_HAIR, WOLF_HAIR_SNOW = P('demo15a', 0x0A2945F8, at=12, long=True), P('area20a', 0x0A0ABCE3, at=12, long=True)
# held things: Twin Snakes model in the frame of the hand bone, that bone, the original's part, scale along and across
SWORD = dict(model=('demo06b', 0x0ADEB3A9), bone=6, part=4, along=.95, deep=.97)
CANE = dict(model=('demo06b', 0x0A26380B), bone=10, part=3, along=.86)
REVOLVER = dict(model=('demo06b', 0x0A938C48), bone=6, part=5, along=1.1, slide=-20)  # it spins around its trigger guard
OCELOT_SKIRT = P('area06b', 0x0A1AD48E, away=22, below=60, to=1)  # his simpler model has the long coat
# name: original assets, pieces, and what is kept from the original
CAST = {
    'snake': ((1974, 9671), [P(*SUIT)], {}),
    'snake dock': ((370, 2475), [P(*DOCK)], {}),
    'snake lift': ((371, 18647), [P(*SUIT, NOT_HEAD), P(*DOCK, is_head)], {}),
    'snake vest': ((368, 18645), [P(*DOCK, NOT_HEAD), P(*SUIT, is_head)], {}),
    'snake arrival': ((369, 18646), [P(*DOCK)], {'keep': 'fins'}),
    'snake diving': ((367, 18644, 19147), [P(*DOCK), P('r_open', 0x0AB57FCE)], {'keep': 'fins'}),
    'snake bare': ((1951, 4928), [P('sna_nod', 0x0A69B995)], {}),
    'snake wounded': ((1950,), [P('area26a', 0x0A1B5B80)], {}),
    'snake tuxedo': ((18649, 18023), [P('r_tux', 0x0AF7A622)], {}),
    'snow soldier': ((372,), [P('area01a', 0x0A26E012), EYES[0x0A26E012]], {'like': 2477, 'hem': (-235, -135)}),  # his wide jacket hides the body to measure
    'snow guard': ((2477,), [P('area01a', 0x0A26E012), EYES[0x0A26E012]], {'hem': (-235, -135)}),
    'tank gunner': ((7302,), [P('area01a', 0x0A26E012), EYES[0x0A26E012]], {'like': 2477, 'legless': True}),  # sits in the hatch
    'soldier': ((3034,), [P('area04a', 0x0A23E574), EYES[0x0A23E574]], {}),
    'guard': ((3037,), [P('area04a', 0x0A23E574), EYES[0x0A23E574]], {'like': 3034}),  # the one in the films has hands of his own to measure by
    'armoured soldier': ((5624,), [P('area04a', 0x0A914575), EYES[0x0A914575]], {}),
    'armoured guard': ((3325,), [P('area04a', 0x0A914575), EYES[0x0A914575]], {'like': 5624}),
    'gas soldier': ((7594, 9227, 9228), [P('area09a', 0x0A112BEC), EYES[0x0A112BEC]], {}),
    'gas guard': ((7596,), [P('area09a', 0x0A112BEC), EYES[0x0A112BEC]], {}),
    'tower soldier': ((9850,), [P('demo09a', 0x0A656E74), EYES[0x0A656E74]], {}),
    'tower guard': ((9851,), [P('demo09a', 0x0A656E74), EYES[0x0A656E74]], {}),
    'sailor khaki': ((19155,), [P('demo50a', 0x0A31368F)], {}),
    'sailor blue': ((19156,), [P('demo50a', 0x0AA136B1)], {}),
    'meryl': ((4535, 9670), [P('mrl_def', 0x0AF13930), FRINGE], {}),
    'meryl without trousers': ((4534, 8444), [P('mrl_nop', 0x0A664C91), FRINGE], {}),
    'meryl disguised': ((4537,), [P('mrl_dis', 0x0A1030A2)], {}),
    'meryl wounded': ((1952, 1953), [P('area15a', 0x0AF4985C, lambda g: not is_leg(g)), P('mrl_vst', 0x0AF13930, BANDAGED), FRINGE], {}),
    'meryl vest': ((1948, 19330), [P('mrl_vst', 0x0AF13930), FRINGE], {}),
    'darpa chief': ((964,), [P('area05a', 0x0A4136EC), TIE], {}),
    'darpa chief dying': ((966,), [P('demo05a', 0x0A4137F5), TIE], {}),
    'baker': ((6623, 6947), [P('demo06b', 0x0ABCF8F7), *COAT], {'held': CANE}),
    'baker no cane': ((6624, 6949), [P('demo06b', 0x0ABCF8F7), *COAT], {}),
    'raven': ((963,), [P('area08a', 0x0AF13B76)], {}),
    # The boss carries his gun's drum on the back: the original's own is kept.
    'raven armed': ((12421,), [P('area08a', 0x0AF13B76)], {'like': 963, 'keep': 'pack'}),
    'raven last stand': ((12423,), [P('2:demo23a', 0x0AC85014)], {'like': 963, 'keep': 'pack'}),
    'raven dying': ((12422,), [P('2:demo23b', 0x0AF882E5)], {'like': 963, 'keep': 'pack'}),
    'otacon': ((1178,), [P('area11a', 0x0A6139B4), P('area11a', 0x0A29275E, at=11), GLASSES], {}),
    'liquid coat': ((366, 4926), [P('r_dmo01', 0x0AF38A4A), {**LIQUID_HAIR, 'back': 24}, P('r_dmo01', 0x0AE346C1, at=1, hold=1, legs=True)], {}),
    'liquid': ((1542,), [P('area26a', 0x0AF39FE5), LIQUID_HAIR, TAGS], {}),
    'liquid wounded': ((1947, 15391, 15657), [P('r_dmo02', 0x0A15AB45), LIQUID_HAIR, TAGS], {}),
    'mantis coat': ((4533,), [P('demo05a', 0x0AF38C73)], {}),
    'mantis': ((8094,), [P('area13a', 0x0AC139F3)], {}),
    'mantis dying': ((8095,), [P('area13a', 0x0AC139F3), P('demo13a', 0x0AD2EFA1, decal=True)], {}),
    'mantis unmasked': ((8096,), [P('demo13a', 0x0AC13AFC), P('demo13a', 0x0AD2EFA1, decal=True)], {}),
    'ocelot': ((4925,), [P('area06b', 0x0A938C32), OCELOT_SKIRT], {}),
    'ocelot armed': ((6621,), [P('area06b', 0x0A938C32), OCELOT_SKIRT], {'held': REVOLVER}),
    'ocelot maimed': ((6622,), [P('demo06b', 0x0A1CDBCF), OCELOT_SKIRT], {}),
    'ocelot one hand': ((4929,), [P('area16a', 0x0AF86750), MANE], {'fold': (124, 24, 255)}),
    'ocelot one hand armed': ((14123,), [P('area16a', 0x0AF86750), MANE], {'fold': (124, 24, 255), 'held': {**REVOLVER, 'bone': 10, 'part': 10, 'mirror': True}}),
    'wolf': ((4927, 9669), [P('area15a', 0x0A313AA9), WOLF_HAIR], {}),
    'wolf snow': ((11290,), [P('area20a', 0x0AD38CEA), WOLF_HAIR_SNOW], {}),
    'wolf dying': ((11291,), [P('area20a', 0x0A5292DF), WOLF_HAIR_SNOW], {}),
    'ninja': ((5306,), [P('nja_def', 0x0AF3A0E7)], {'held': SWORD}),
    'ninja red': ((5307,), [P('njR_def', 0x0AF3A0E7)], {'held': SWORD}),
    'ninja bare hands': ((6625,), [P('nja_def', 0x0AF3A0E7)], {}),
    'ninja bare hands red': ((17452,), [P('njR_def', 0x0AF3A0E7)], {}),
    'ninja gun arm': ((9027, 9028), [P('nja_dmo', 0x0A93A813, NOT_GUN_ARM, fingers=21), P('nj2_dmo', 0x0AB53285, GUN_ARM)], {}),
    'ninja gun arm red': ((17698, 17699), [P('njR_dmo', 0x0A93A813, NOT_GUN_ARM, fingers=21), P('nR2_dmo', 0x0AB53285, GUN_ARM)], {}),
    'ninja unmasked': ((14486,), [P('nj2_dmo', 0x0AB53285)], {}),
    'ninja wounded': ((14487,), [P('nj2_dmo', 0x0A65B4DF)], {}),
    'ninja unmasked red': ((18348,), [P('nR2_dmo', 0x0AB53285)], {}),
    'ninja wounded red': ((18349,), [P('nR2_dmo', 0x0A65B4DF)], {}),
}


class Cache:
    def __init__(self, scripts, folder):
        sys.path.insert(0, scripts)
        from mgs_assets import kmd, zmd
        self.kmd, self.zmd, self.data = kmd, zmd, (Path(folder) / 'assets.mgsc').read_bytes()
        self.sec = {}
        for i in range(9):
            tag, off, _, _ = struct.unpack_from('<4sIII', self.data, 16 + i * 16)
            self.sec[tag.decode()] = off
        manifest = json.loads((Path(folder) / 'manifest.json').read_text(encoding='utf-8'))
        self.stages, self.textures = {}, {}
        for o in manifest['occurrences']:
            self.stages.setdefault(o['asset'], []).append(o['stage'])
            if manifest['assets'][o['asset']]['type'] == 'p':
                self.textures[o['stage'], int(o['id'], 16)] = manifest['assets'][o['asset']]['texture_index']

    def model(self, asset):
        """Joints, and per face: corner positions, texture coordinates, part, texture id."""
        rec = struct.unpack_from('<8I', self.data, self.sec['ASST'] + asset * 64 + 32)
        source = self.data[self.sec['SRCE'] + rec[4]:self.sec['SRCE'] + rec[4] + rec[5]]
        if source[:4] == b'KMDa':  # several models in one file, told apart by their name
            models = next(m for m in self.zmd(source, True)['models'] if int(m['id'], 16) == rec[7])['parsed']['models']
        else:
            models = self.kmd(source, True)['models']
        joints, faces = [], []
        self.parents = tuple(m['parent'] for m in models)
        for m in models:
            joints.append((joints[m['parent']] if m['parent'] >= 0 else np.zeros(3)) + np.array(m['translation'], float))
        for i, m in enumerate(models):
            up = m['parent']
            pos = [joints[up] + np.array(models[up]['positions_i16'][v[3]][:3], float) if v[3] != -1 and up >= 0
                   else joints[i] + np.array(v[:3], float) for v in m['positions_i16']]
            ci, uv = m['corner_vertex_indices'], m['corner_uv_u8']
            for f in range(m['faces']):
                faces.append(([pos[ci[f * 4 + k]] for k in range(4)], [(uv[f * 4 + k][0] / 256, uv[f * 4 + k][1] / 256) for k in range(4)],
                              i, int(m['face_texture_ids'][f])))
        return np.array(joints), faces

    def image(self, asset, texture):
        stage = next((s for s in self.stages[asset] if (s, texture) in self.textures), None)
        if stage is None:
            stage = next((s for s, t in self.textures if t == texture), None)
        if stage is None:  # changed by the game's code, never loaded from a file
            return np.full((8, 8, 4), 128, np.uint8)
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


def fold(model, bone, own, fingers=None):
    """Body bone of a weight; finger, face and helper bones (some have no entry in the file) follow the body part they sit on."""
    fingers = fingers or (53 if len(model.bones) == 53 else 999)  # film models: 17 finger bones for each hand, right before left
    if fingers <= bone < fingers + 34:
        return 6 if bone < fingers + 17 else 10
    while bone >= len(ROLE):
        bone, own = (model.bones[bone]['parent'], own) if bone < len(model.bones) else (own, 0)
    return max(bone, 0)


def stray_lock(g, triangle):
    """Snake's lock which lies flat on the front of the bandana: from where the game looks it is a stain, not hair."""
    if g['textures'][1] not in (HAIR_STRANDS, 0x33B709) or not g['flags'] & 0x1000:
        return False
    points = np.array([g['corners'][i]['p'] for i in triangle])
    return bool(points[:, 1].max() < 664 and points[:, 2].min() > 105)


class Pieces:
    """Corners and triangles gathered from several models that share the 21 body bones."""
    def __init__(self):
        self.V, self.N, self.UV, self.W, self.F, self.T, self.far, self.wig, self.M = [], [], [], [], [], [], [], [], []

    def add(self, model, piece, joints, mouth=None):
        mouth = mouth or (hd_face.shapes(model) if hd_face.talks(model) else None)
        for g in model.groups:
            if piece['pick'] and not piece['pick'](g) or piece.get('face') and not hd_face.of_head(model, g):
                continue
            first = len(self.V)
            for c in g['corners']:
                w = np.zeros(len(ROLE))
                p = np.array(c['p'], float)
                if 'at' in piece:  # a wig with its own strand bones
                    p += joints[piece['at']] * (0 if 'centre' in piece else 1, 1, 1)
                    w[piece.get('hold', 12)] = 1
                    if 'legs' in piece:  # a coat below the belt: the lower, the more it goes with the thighs, each side with its own
                        down, left = .85 * np.clip(-p[1] / 380, 0, 1), np.clip(.5 + p[0] / 200, 0, 1)
                        w[piece['hold']], w[13], w[17] = 1 - down, down * (1 - left), down * left
                    if 'back' in piece and p[2] < -20:  # the lower strands lie over the collar of the coat, not in it
                        p[2] -= piece['back'] * np.clip((575 - p[1]) / 45, 0, 1)
                elif 'shift' in piece:
                    p += piece['shift']
                    w[12] = 1
                elif 'to' in piece:
                    w[piece['to']] = 1
                else:
                    for b, x in c['w']:
                        w[fold(model, b, g['bone'], piece.get('fingers'))] += x
                self.M.append([hd_face.moved(x, p, c['w']) for x in mouth] if mouth else np.zeros((4, 3)))
                if piece.get('decal'):
                    p += 1.5 * np.array(c['n'])
                self.V.append(p); self.N.append(hd_face.shaded(c['n'], self.M[-1]) if mouth else c['n']); self.UV.append(c['uv']); self.W.append(w)
                self.far.append(bool(piece.get('long')))
                self.wig.append('at' in piece or 'long' in piece)
            kept = [t for t in g['triangles'] if not stray_lock(g, t)]
            self.F += [[first + i for i in t] for t in kept]
            self.T += [(g['textures'][1], bool(g['flags'] & 0x1000))] * len(kept)  # flag: drawn with transparency

    def complete(self, film, piece, joints, game):
        """A piece of the film's head counts as head by its first corner. One whose first corner hangs on the spine was left out
        and tore a hole into Meryl's hair. So: what the game's head has, and is not here yet, comes from the rest of the film model."""
        middle = lambda g, t: np.mean([g['corners'][i]['p'] for i in t], 0)
        layer = lambda g: (g['textures'][1], bool(g['flags'] & 0x1000))  # hair has a solid layer and one of loose ends, close together
        here = np.array(self.V, float)[np.array(self.F)].mean(1)
        # a picture which the game has above the neck only, such as hair: all of it
        neck = game.bones[11]['world'][1]
        low = {g['textures'][1] for g in game.groups if any(g['corners'][i]['p'][1] < neck - 15 for t in g['triangles'] for i in t)}
        hair = {g['textures'][1] for g in game.groups if is_head(g)} - low
        use = {(k, j) for k, g in enumerate(film.groups) if g['textures'][1] in hair and not hd_face.of_head(film, g) for j in range(len(g['triangles']))}
        for kind in {None} | {layer(g) for g in game.groups if is_head(g)}:  # None: all of them, for heads with other pictures
            wanted = np.array([middle(g, t) for g in game.groups if is_head(g) and kind in (None, layer(g)) for t in g['triangles']]).reshape(-1, 3)
            mine = here[[i for i, t in enumerate(self.T) if kind in (None, t)]]
            if len(mine):
                wanted = wanted[nearest(wanted, mine) > 1.5]
            rest = [(k, j, middle(g, t)) for k, g in enumerate(film.groups) if kind in (None, layer(g)) and not hd_face.of_head(film, g) for j, t in enumerate(g['triangles'])]
            if len(wanted) and rest:
                use |= {(k, j) for (k, j, _), d in zip(rest, nearest(np.array([c for *_, c in rest]), wanted)) if d < 1.5}
        count = 0
        for k, g in enumerate(film.groups):
            mine = [t for j, t in enumerate(g['triangles']) if (k, j) in use]
            if mine:
                part = type('Part', (), {'bones': film.bones, 'groups': [{**g, 'triangles': mine}]})
                self.add(part, {**{x: y for x, y in piece.items() if x != 'face'}, 'pick': None}, joints, hd_face.shapes(film) if hd_face.talks(film) else None)
                count += len(mine)
        return count

    def welded(self, reach=1.6):
        """Head and body come from different models, whose edges at the neck lie one unit apart and follow the bones differently: a
        fine dark line, which opened when the head turned. Loose edges so close to each other become one. Not those of the mouth."""
        V, N, W, F, M = np.array(self.V, float), np.array(self.N, float), np.array(self.W), np.array(self.F), np.array(self.M)
        place = np.unique(np.round(V * 2).astype(int), axis=0, return_inverse=True)[1].ravel()
        edges = np.sort(np.concatenate([place[F[:, [a, b]]] for a, b in ((0, 1), (1, 2), (2, 0))]), 1)
        edges, times = np.unique(edges, axis=0, return_counts=True)
        loose = np.unique(edges[(times == 1) & (edges[:, 0] != edges[:, 1])])
        first = np.unique(place, return_index=True)[1]
        neck = np.zeros(len(first), bool)
        np.logical_or.at(neck, place, (W[:, [2, 11]].sum(1) > 0) & (np.abs(M[:, :3]).max((1, 2)) < .5))
        loose = [i for i in loose if neck[i]]
        count = 0
        for n, i in enumerate(loose):
            near = [j for j in loose[n + 1:] if np.linalg.norm(V[first[i]] - V[first[j]]) < reach]
            if not near:
                continue
            together = np.isin(place, [i, *near])
            V[together], W[together], M[together] = V[together].mean(0), W[together].mean(0), M[together].mean(0)
            way = N[together].sum(0)
            size = np.linalg.norm(N[together], axis=1)
            if np.linalg.norm(way) > .7 * size.sum():  # the light runs over the seam as well
                N[together] = way / np.linalg.norm(way) * size.mean()
            count += 1
        self.V, self.N, self.W, self.M = list(V), list(N), list(W), list(M)
        return count

    def arrays(self):
        return np.array(self.V, float), np.array(self.N, float), np.array(self.UV, float), np.array(self.W), np.array(self.F)


def nearest(a, b):
    """Distance from every point of a to the closest of b."""
    a, b = np.asarray(a, np.float32), np.asarray(b, np.float32)
    out, b2 = np.empty(len(a)), (b * b).sum(1)
    for i in range(0, len(a), 1024):
        p = a[i:i + 1024]
        out[i:i + 1024] = np.sqrt(np.maximum(((p * p).sum(1)[:, None] + b2 - 2 * (p @ b.T)).min(1), 0))
    return out


GROUPS = {'torso': (0, 1), 'head': (5, 6), 'arm': (2, 3, 4, 7, 8, 9), 'leg': (10, 11, 12, 13, 14, 15)}
class Fit:
    """How each Twin Snakes bone maps onto the original: heights by landmarks, sideways by scale and a slide."""
    def __init__(self, V, W, F, wig, bones, joints, faces, shape, tune=True):
        self.shape = shape
        role_of = {}
        for role in range(15, -1, -1):
            role_of[shape[role]] = role
        otris, owner = [], []
        for q, _, part, _ in faces:
            r = role_of.get(part, -1)
            otris += [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
            owner += [r, r]
        pts, which = surface(np.array(otris), 5)
        self.pts, self.owner = pts, np.array(owner)[which]
        hd, hw = surface(V[F], 2)
        self.hd, self.hbone = hd, W[F].sum(1).argmax(1)[hw]
        self.hrole = np.array(ROLE)[self.hbone]
        J = {r: joints[p] for r, p in enumerate(shape)}
        self.arms = shape[2] != shape[1]
        body = V[:, 1][W[:, 11:13].sum(1) < .5]
        ohigh = lambda roles, f: f(pts[np.isin(self.owner, roles)][:, 1])
        top, sole = V[F][W[F].argmax(2) == 12][:, 1].max(), body.min()
        otop, osole = ohigh((6,), np.max), ohigh((12, 15), np.min)
        self.scale = (otop - osole) / (top - sole)
        s, p = (top - sole) / 1852, (otop - osole) / 1720
        B = [b['world'] for b in bones]
        y = lambda r: J[r][1]
        shoulder, elbow, wrist = (7, 8, 9)
        low = lambda q, roles, of, at, other: np.percentile(q[np.isin(of, roles)][:, 1], at) if np.isin(of, roles).any() else other
        tip = low(hd, (4, 9), self.hrole, 1, B[10][1] - 140 * s)
        # Some guards have their hands in one part with the forearm, and only a stump at the wrist: nothing to measure a hand by.
        ends = pts[np.isin(self.owner, (4, 9))][:, 1]
        self.stump = self.arms and len(ends) > 0 and np.ptp(ends) < 60
        otip = low(pts, (3, 4, 8, 9) if self.stump else (4, 9), self.owner, 3, y(9) - 130 * p) if self.arms else y(9) - 130 * p
        high = y(shoulder) if self.arms else y(5) - 75 * p
        crotch, collar = y(10) - 17 * p, high + 32 * p
        jaw = V[(W[:, 12] > .95) & ~wig][:, 1].min()  # above it the head keeps its shape
        chin = otop - self.scale * (top - jaw)
        self.marks = {
            'torso': ([B[0][1] - 211 * s, B[1][1], B[8][1] + 34 * s, B[11][1] + 87 * s],
                      [crotch, crotch + .318 * (collar - crotch), collar, y(5) + 90 * p]),
            'head': ([min(B[11][1], jaw - 20), jaw, top], [min(y(5), chin - 15), chin, otop]),
            'arm': ([tip, B[10][1], B[9][1], B[8][1]], [otip, y(wrist), y(elbow), high]),
            'leg': ([sole, B[15][1], B[14][1], B[13][1]], [osole, y(12) + 52 * p, y(11), y(10) + 98 * p])}
        for name, (a, b) in self.marks.items():
            for i in range(1, len(b)):
                b[i], a[i] = max(b[i], b[i - 1] + 5), max(a[i], a[i - 1] + 5)
        self.before = self.error()
        if tune:
            free = {'torso': (0, 1, 2, 3), 'arm': (0,), 'leg': (1, 3)}
            for name, places in free.items():
                start = list(self.marks[name][1])
                best = self.cost(name, start)
                for step in (32, 16, 8, 32, 8):
                    for i in places:
                        for move in (-step, step):
                            old = self.marks[name][1][i]
                            limit = self.marks[name][1]
                            new = old + move
                            if (i and new < limit[i - 1] + 8) or (i + 1 < len(limit) and new > limit[i + 1] - 8):
                                continue
                            self.marks[name][1][i] = new
                            c = self.cost(name, start)
                            if c < best - 1e-3:
                                best = c
                            else:
                                self.marks[name][1][i] = old
        self.lines = [self.line(b) for b in range(len(ROLE))]
        self.slims = []

    def group(self, bone):
        return next(n for n, r in GROUPS.items() if ROLE[bone] in r)

    def heights(self, name, y):
        a, b = self.marks[name]
        out = np.interp(y, a, b)
        out = np.where(y < a[0], b[0] + (y - a[0]) * self.scale, out)
        return np.where(y > a[-1], b[-1] + (y - a[-1]) * self.scale, out)

    def line(self, bone):
        role, name = ROLE[bone], self.group(bone)
        near = {2: (2, 3), 3: (3, 2), 4: (4,), 5: (5, 6), 6: (6,), 7: (7, 8), 8: (8, 7), 9: (9,), 10: (10, 11), 11: (11, 10),
                12: (12,), 13: (13, 14), 14: (14, 13), 15: (15,)}.get(role, (role,))
        if not self.arms and role in (2, 3, 4):
            return self.line(2)
        a, o = self.hd[np.isin(self.hrole, near)], self.pts[np.isin(self.owner, (role - 1, role) if self.stump and role in (4, 9) else near)]
        middle = role in (0, 1, 5, 6)
        if len(a) < 8 or len(o) < 8:
            return np.zeros(2), np.zeros(2)
        ay = self.heights(name, a[:, 1])
        lo, hi = max(ay.min(), o[:, 1].min()), min(ay.max(), o[:, 1].max())
        if hi - lo < 5:
            return np.zeros(2), np.zeros(2)
        levels, slide = np.linspace(lo, hi, 9), []
        mid = lambda q: (q[:, [0, 2]].min(0) + q[:, [0, 2]].max(0)) / 2
        for y in levels:
            s, t = a[abs(ay - y) < (hi - lo) / 10], o[abs(o[:, 1] - y) < (hi - lo) / 10]
            slide.append(mid(t) - self.scale * mid(s) if len(s) > 3 and len(t) > 3 else (np.nan, np.nan))
        slide = np.array(slide)
        ok = ~np.isnan(slide[:, 0])
        if ok.sum() < 3:
            return np.zeros(2), np.nan_to_num(np.nanmean(slide, 0)) if ok.any() else np.zeros(2)
        if middle:  # the middle of the body stays centred, and the chest keeps its own depth curve
            return np.zeros(2), np.array([0.0, np.median(slide[ok, 1])])
        slope, base = np.polyfit(levels[ok], slide[ok], 1)
        slope = np.clip(slope, -.35, .35)
        return slope, np.median(slide[ok] - levels[ok, None] * slope, 0)

    def bone(self, bone, V, line=None):
        slope, base = line if line is not None else self.lines[bone]
        y = self.heights(self.group(bone), V[:, 1])
        return np.stack([self.scale * V[:, 0] + slope[0] * y + base[0], y, self.scale * V[:, 2] + slope[1] * y + base[1]], 1)

    def cost(self, name, start):
        total = 0
        roles = GROUPS[name]
        o = self.pts[np.isin(self.owner, roles)]
        placed = [self.bone(b, self.hd[self.hbone == b], self.line(b)) for b in range(len(ROLE))
                  if ROLE[b] in roles and (self.hbone == b).any()]
        if not len(o) or not placed:
            return 0
        h = np.concatenate(placed)
        total = np.minimum(nearest(h, o), 60).mean() + np.minimum(nearest(o, h), 60).mean()
        return total + .06 * np.abs(np.subtract(self.marks[name][1], start)).sum() / 4

    def error(self):
        return {n: self.cost(n, self.marks[n][1]) / 2 for n in GROUPS}

    def slimmer(self):
        """Twin Snakes' guards are thicker than the originals, most of all at the hip. Per part (trunk, each thigh with its shin) and
        height: how much narrower and flatter, and around which line. Fades out at the collar and the ankles."""
        self.slims = []
        for roles in ((0, 1), (10, 11), (13, 14)):
            bones = [b for b in range(len(ROLE)) if ROLE[b] in roles]
            h = np.concatenate([self.bone(b, self.hd[self.hbone == b]) for b in bones if (self.hbone == b).any()])
            o = self.pts[np.isin(self.owner, roles)]
            lo, hi = max(h[:, 1].min(), o[:, 1].min()), min(h[:, 1].max(), o[:, 1].max())
            levels, ratio, middle = np.linspace(lo, hi, 15), [], []
            for y in levels:
                s, r = (q[abs(q[:, 1] - y) < (hi - lo) / 20][:, [0, 2]] for q in (h, o))
                if len(s) < 8 or len(r) < 8:
                    ratio.append((np.nan, np.nan)), middle.append((np.nan, np.nan))
                    continue
                ratio.append(np.ptp(r, 0) / np.ptp(s, 0)), middle.append((s.min(0) + s.max(0)) / 2)
            ratio, middle = np.array(ratio), np.array(middle)
            for q in (ratio, middle):
                for k in (0, 1):
                    ok = ~np.isnan(q[:, k])
                    q[:, k] = np.interp(levels, levels[ok], q[ok, k])
            ratio = np.clip(ratio, .78, 1)
            ratio = np.stack([np.convolve(np.pad(ratio[:, k], 2, 'edge'), np.ones(5) / 5, 'valid') for k in (0, 1)], 1)
            end = np.clip((hi - levels) / (.25 * (hi - lo)), 0, 1) if roles[0] == 0 else np.clip((levels - lo) / (.15 * (hi - lo)), 0, 1)
            self.slims.append((bones, levels, 1 + (ratio - 1) * end[:, None], middle))

    def place(self, V, W):
        out = np.zeros_like(V)
        for b in range(len(ROLE)):
            if W[:, b].any():
                placed = self.bone(b, V)
                for bones, levels, ratio, middle in self.slims:
                    if b in bones:
                        for k, axis in enumerate((0, 2)):
                            r, m = (np.interp(placed[:, 1], levels, q[:, k]) for q in (ratio, middle))
                            placed[:, axis] = m + (placed[:, axis] - m) * r
                out += W[:, b:b + 1] * placed
        return out


LIMBS = ((1, (2, 3, 4), (4, 5, 6)), (1, (7, 8, 9), (8, 9, 10)), (0, (10, 11, 12), (13, 14, 15)), (0, (13, 14, 15), (17, 18, 19)))
FOOT = {15: 16, 19: 20}  # toes go with their foot


def turn(a, b):
    """The smallest turn which brings direction a to direction b."""
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b)
    v, c = np.cross(a, b), a @ b
    if c < -.999:
        return np.eye(3)
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + K + K @ K / (1 + c)


class Own:
    """The body in Twin Snakes' own shape. The original's joints lie elsewhere (thighs a quarter shorter, shins longer, the waist
    stretched): fitted to them the body lost its shape. Now it only gets the original's height, and its hands and feet go where the
    original's are, because they hold things and stand on the floor. The program bends arms and legs at the joints given here."""
    def __init__(self, fit, raw, W, bones, joints, shape):
        s = fit.scale
        self.move = np.array([0, fit.marks['leg'][1][0] - fit.marks['leg'][0][0] * s, fit.lines[0][1][1]])
        at = np.array([b['world'] for b in bones], float) * s + self.move
        self.ways = [(np.eye(3) * s, self.move)] * len(ROLE)
        owner, self.limbs, self.note = W.argmax(1), [], []
        native, fitted = raw * s + self.move, fit.place(raw, W)
        for root, roles, chain in LIMBS:
            parts = [shape[root]] + [shape[r] for r in roles]
            ends = [b for b in (chain[2], FOOT.get(chain[2])) if b is not None]
            here = np.isin(owner, ends)
            if len(set(parts)) < 4 or here.sum() < 8:
                continue
            box = lambda q: (q.min(0) + q.max(0)) / 2
            off = box(fitted[here]) - box(native[here])
            if root == 0:  # feet stand on the floor with their own height
                off[1] = 0
            a, k, e = at[list(chain)]
            new = e + off
            u, long = (e - a) / np.linalg.norm(e - a), np.linalg.norm(new - a) / np.linalg.norm(e - a)
            R = turn(e - a, new - a) @ (np.eye(3) + (long - 1) * np.outer(u, u))
            for b in chain[:2]:
                self.ways[b] = (R * s, a + R @ (self.move - a))
            for b in ends:
                self.ways[b] = (np.eye(3) * s, self.move + off)
            self.limbs.append((parts, (a, a + R @ (k - a), new)))
            self.note.append(f'{long:.2f} ({off.round().astype(int).tolist()})')

    def place(self, V, W):
        out = np.zeros_like(V, float)
        for b, (M, t) in enumerate(self.ways):
            if W[:, b].any():
                out += W[:, b:b + 1] * (V @ M.T + t)
        return out


def tucked(V, N, F, hem, deep=45.):
    """The trousers under a long coat lie only a finger's breadth below it and come through its back when he bends.
    What another surface covers from outside goes deeper, from the hem upwards; seen from below all stays closed."""
    from hd_rooms import ray
    F = np.array(F)
    tri, middle = V[F], V[F].mean(1)
    under = np.zeros(len(F), bool)
    for i in np.flatnonzero((tri[..., 1].max(1) > hem - 20) & (tri[..., 1].min(1) < 60) & (tri[..., 1].min(1) > hem - 120)):
        way = N[F[i]].mean(0) * (1, 0, 1)
        long = np.linalg.norm(way)
        if long > .3:
            far, hit = ray(tri, middle[i] + way / long, way / long, 90)
            under[i] = hit >= 0 and hit != i and (np.cross(tri[hit][1] - tri[hit][0], tri[hit][2] - tri[hit][0]) @ way != 0)
    # a corner goes only if all around it is covered; corners in the same place go together
    _, place = np.unique(np.round(V * 4).astype(int), axis=0, return_inverse=True)
    place = place.ravel()
    ring, free = np.bincount(place[F].ravel(), minlength=len(V)), np.bincount(place[F[~under & (tri[..., 1].max(1) > hem)]].ravel(), minlength=len(V))
    go = (free[place] == 0) & (np.bincount(place[F[under]].ravel(), minlength=len(V))[place] > 0)
    way = np.stack([np.bincount(place, N[:, k], len(V))[place] for k in range(3)], 1) * (1, 0, 1)
    way /= np.maximum(np.linalg.norm(way, axis=1), 1e-6)[:, None]
    by = deep * np.clip((V[:, 1] - (hem - 20)) / 80, 0, 1) * go
    print(f'  {(by > 0).sum()} corners under the coat go deeper')
    return V - way * by[:, None]


class Pane(np.ndarray):
    """A picture which is glass."""


class Hair(np.ndarray):
    """A picture with soft edges: hair, lashes."""


class Light(Pane):
    """A moving pattern of light, projected onto a hull; its brightness is its cover."""


hd_weapons.KINDS.update({8: Pane, 16: Hair, 64: Light})

# Meryl's face is paler and colder than her own arms, and than the original: it gets the colour of the arms.
PALE, ARM = (0x86B350, 0xA12C81, 0x3DCBB7), np.array([202., 158, 131])
# Her hair is red in the original (its median colour) and brown in Twin Snakes; the owner wants it red (2026-12-24).
RED = np.array([90., 41, 24])
RED_HAIR = (0x7F7AD5, 0x5472DD, 0xFBA00B, 0x218FFD, 0xAC1076)
LASHES = (0x7F7AD5, 0xFBA00B, 0x218FFD)  # these also hold her eyelashes, top right: they stay dark
NAVY = 0xEEFD39
NAPE = (0x842931, 0x96A758, 0xF5AF9C)  # her clothes, with a small patch of hair among them


def tanned(rgb):
    """The whole face a little warmer, by the same change everywhere: lips, cheeks and shadows keep their own shades. (Pulling every
    point to one skin colour, as before 2026-12-27, took the red from her lips and made her a shop window doll.)"""
    light = rgb @ (.3, .59, .11)
    skin = np.clip((light - 60) / 50, 0, 1) * np.clip((rgb[..., 0] - rgb[..., 2] - 8) / 15, 0, 1)
    tone = np.median(rgb[light > 150], 0) if (light > 150).any() else ARM
    aim = ARM / (ARM @ (.3, .59, .11)) * (tone @ (.3, .59, .11)) * .96
    warm = np.minimum(rgb * (1 + (aim / tone - 1) * .6), 232)
    out = rgb + (warm - rgb) * skin[..., None]
    red = np.clip((rgb[..., 0] / np.maximum(rgb[..., 1], 1) - 1.32) / .15, 0, 1) * np.clip((light - 85) / 25, 0, 1)  # lips
    return out * (1 + red[..., None] * (np.array([1.06, .84, .86]) - 1))


def reddened(rgb, texture):
    """Brown to red, as light as before; skin, teeth and buckles in the same picture stay."""
    h, w = rgb.shape[:2]
    light = rgb @ (.3, .59, .11)
    if texture in PALE:  # a face: only its hair, which comes in from the border; not the dark of eyes, brows, ears and nostrils
        dark, hair = light < 78, np.zeros((h, w), bool)
        hair[[0, -1]], hair[:, [0, -1]] = dark[[0, -1]], dark[:, [0, -1]]
        while True:
            grown = hair.copy()
            for step, axis in ((1, 0), (-1, 0), (1, 1), (-1, 1)):
                grown |= np.roll(hair, step, axis)
            grown &= dark
            if (grown == hair).all():
                break
            hair = grown
        ear = np.zeros((h, w), bool)
        if texture == PALE[0]:
            ear[int(.42 * h):int(.78 * h), int(.215 * w):int(.365 * w)] = True
        near = hair & ~ear
        for _ in range(max(3, h // 34)):  # its fine ends over the skin
            near = near | np.roll(near, 1, 0) | np.roll(near, -1, 0) | np.roll(near, 1, 1) | np.roll(near, -1, 1)
        share = np.clip((158 - light) / 100, 0, 1) * (near & ~ear)
        part, own = np.minimum(light, 64)[..., None], np.median(rgb[hair], 0) if hair.any() else np.array([48., 33, 22])
        return rgb + share[..., None] * part * (1.12 * RED / (RED @ (.3, .59, .11)) - own / max(own @ (.3, .59, .11), 1))
    brown = np.clip((rgb[..., 0] - rgb[..., 2] - 6) / 10, 0, 1) * np.clip((rgb[..., 0] / np.maximum(rgb[..., 1], 1) - 1.08) / .12, 0, 1)
    if texture in LASHES:
        brown[:int(.43 * h), int(.7 * w):] = 0
    if texture in NAPE:
        here = np.zeros_like(brown)
        here[int(.61 * h):int(.69 * h), int(.455 * w):int(.535 * w)] = 1
        brown = brown * here
    red = light[..., None] * 1.12 * RED / (RED @ (.3, .59, .11))
    return rgb + (red - rgb) * brown[..., None]


def firm(alpha):
    """Strands which are solid in the middle and soft at the edge: half clear all over, they look like mist against the sky."""
    return np.clip((alpha.astype(float) - 45) * 255 / 95, 0, 255).round().astype(np.uint8)


def picture(name, images):
    texture, transparent = name
    w, h, rgba, fmt = images[texture]
    a = np.frombuffer(rgba, np.uint8).reshape(h, w, 4).copy()
    if transparent and texture in SEE_THROUGH:
        a[..., 3] = np.clip(np.round(a[..., 3] * SEE_THROUGH[texture]), 0, 255)
        a[..., :3] = np.round(a[..., :3] * SMOKED.get(texture, 1))
        return a.view(Pane)
    rgb = a[..., :3].astype(float)
    if texture in SNAKE_SUITS:
        grey = np.clip(1 - (rgb[..., 0] - rgb[..., 2]) / 12, 0, 1)[..., None]
        rgb *= 1 + (np.array(SUIT_GAIN) - 1) * grey
    if texture == NAVY:  # the crew of the submarine: twice as light as the original, and nearly without folds
        cloth = np.clip((rgb[..., 2] - rgb[..., 0] - 4) / 10, 0, 1)[..., None]
        tone = np.median(rgb[cloth[..., 0] > .9], 0)
        dark = np.clip(np.array([33, 42, 58]) * np.clip(1 + (rgb @ (.3, .59, .11) / (tone @ (.3, .59, .11)) - 1) * 2.2, .3, 2.2)[..., None], 0, 255)
        rgb = rgb + (dark - rgb) * cloth
    if texture in PALE:
        rgb = tanned(rgb)
    if texture in PALE + RED_HAIR + NAPE:
        rgb = reddened(rgb, texture)
    if texture in CAPS:  # one dark blob, repeated round the head
        left, bottom = CAPS[texture]
        cap = rgb[:int(np.ceil(bottom * h)), int(left * w):]
        light = cap.sum(-1)
        dark = np.clip((np.median(light) * .8 - light) / (np.median(light) * .25), 0, 1)[..., None]
        cap += (np.median(cap.reshape(-1, 3), 0) * .85 - cap) * dark
    if texture == HAIR_CAP:
        rgb *= HAIR_LIFT
    if transparent and texture in SNAKE_HAIR:  # over the dark scalp the game shows the strands weaker than they are painted
        cap = np.frombuffer(images[HAIR_CAP][2], np.uint8).reshape(-1, 4)[:, :3].mean(0) * HAIR_LIFT if HAIR_CAP in images else 20
        k = HAIR_SOFTNESS if texture == HAIR_STRANDS else 1
        a[..., :3] = np.clip(np.round(rgb * k + cap * (1 - k)), 0, 255)
        a[..., 3] = firm(a[..., 3])
        return a.view(Hair)
    soft = transparent and ((a[..., 3] > 25) & (a[..., 3] < 230)).mean() > .01
    if soft:
        a[..., :3] = np.clip(np.round(rgb), 0, 255)
        if texture in CAPS:  # bare-chested Snake has his strands and the scalp in one picture
            a[..., 3] = firm(a[..., 3])
        return a.view(Hair)
    if not transparent:
        a[..., 3] = 255
    elif texture not in SNAKE_HAIR and max(a.shape[:2]) > 100:  # soft edges of hair fade to its own darker tone
        solid = rgb[a[..., 3] >= 128]
        if len(solid):
            dark = solid[solid.sum(1) <= np.percentile(solid.sum(1), 40)].mean(0)
            cover = np.clip(a[..., 3:4] / 255.0, 0, 1)
            rgb = rgb * cover + dark * (1 - cover)
    a[..., :3] = np.clip(np.round(rgb), 0, 255)
    return a


def pack(asset, joints, V, N, UV, P, F, T, pictures, first=False, one_sided=False):
    """V in the original's rest pose, N outward, P weights per part, T picture index per triangle."""
    P = np.pad(P, ((0, 0), (0, max(0, 4 - P.shape[1]))))
    order = np.argsort(-P, 1)[:, :4]
    weight = np.take_along_axis(P, order, 1)
    steps = 16 if np.abs(V).max() < 2000 else int(32000 // np.abs(V).max()) or -2  # large machines are stored more coarsely, a room which is too wide in steps of two
    weight = np.round(weight / weight.sum(1, keepdims=True) * 255).astype(int)
    weight[:, 0] += 255 - weight.sum(1)
    body = b''.join(struct.pack('<3f', *j) for j in joints)
    for i in range(len(V)):
        n = N[i] / max(1e-6, np.linalg.norm(N[i]))
        body += struct.pack('<4h2f4b4B4B', *np.round(V[i] * (steps if steps > 0 else 1 / -steps)).astype(int), 0 if steps == 16 else steps, *UV[i], *np.round(-n * 127).astype(int), 0,
                            *order[i], *weight[i])
    body += b''.join(struct.pack('<4I', *f, t) for f, t in zip(F, T))
    pixels = b''
    ends = [True] * len(pictures)  # pictures which no triangle repeats: at their border the opposite one must not shine in
    for f, t in zip(F, T):
        u = UV[list(f)]
        ends[t] = ends[t] and u.min() > -.002 and u.max() < 1.002
    for a, single in zip(pictures, ends):
        body += struct.pack('<4I', a.shape[1], a.shape[0], len(pixels), int(a[..., 3].min() < 100) + 2 * first + 4 * one_sided + 8 * isinstance(a, Pane) + 16 * isinstance(a, Hair) + 32 * bool(single) + 64 * isinstance(a, Light))
        pixels += a.tobytes()
    body += pixels
    return struct.pack('<8s6I', b'MGSHD001', asset, len(joints), len(V), len(F), len(pictures), len(body)) + body


def kept(kind, cache, assets, joints, faces, hd_colour):
    """Original faces which stay, moved to the joints of this body: corners, normals, uv, part, texture; tint per texture."""
    if kind == 'fins':
        fjoints, faces = cache.model(FINNED)
        _, boots = cache.model(BOOTED)
        tip = {p: max(c[2] for q, _, o, _ in boots if o == p for c in q) for p in (12, 15)}
        fins = {t for q, _, p, t in faces if p in tip and max(c[2] for c in q) > tip[p] + 20}
        return FINNED, [([c - fjoints[p] + joints[p] for c in q], uv, p, t) for q, uv, p, t in faces if p in tip and t in fins], None
    if kind == 'pack':  # what Raven has on his back and over the shoulder: pictures which he does not have without it
        bare = {t for _, _, _, t in cache.model(963)[1]}
        armed = [t not in bare for _, _, _, t in cache.model(12421)[1]]
        cache.model(assets[0])
        return assets[0], [f for f, own in zip(faces, armed) if own], None
    # Liquid's coat below the belt, without the trousers and boots
    return assets[0], [f for f in faces if f[2] in (0, 10, 11, 13, 14) and f[3] not in (0xE38A, 0xBE70)], hd_colour


def held(how, disc, groups, raw, placed, W, B, hand):
    """A thing in the hand goes through the same change as the hand itself: corners, normals, uv, triangles, pictures."""
    group, ident = how['model']
    files = groups.get(group) or groups.setdefault(group, disc.group(group))
    m = tts_model.Model(files[ident])
    images = dict(tts_model.textures(files[0x13000000 | m.archive]))
    v, n, uv, _, f, t = hd_machines.gather(m, None)
    if how.get('mirror'):
        v, n, f = v * (-1, 1, 1), n * (-1, 1, 1), f[:, ::-1]
    k = W[:, how['bone']] > .9
    s, at = np.array([np.polyfit((raw[k] - B[how['bone']])[:, i], (placed[k] - hand)[:, i], 1) for i in range(3)]).T
    at[1] += (how['along'] - s[1]) * hd_weapons.GRIP + how.get('slide', 0)  # the grip stays in the hand
    s[1] = how['along']
    s[2] = how.get('deep', s[2])
    ids = sorted(set(t))
    v = v * s + at
    print(f'  held: scale {s.round(2).tolist()}, box {v.min(0).round().tolist()} {v.max(0).round().tolist()} from the hand')
    return v + hand, n / s, uv, f, [ids.index(x) for x in t], [picture(x, images) for x in ids]


def mean_colour(uv, tris, tex, images):
    """Colour of some triangles, by area of texture sampled at their middles."""
    c = [images[t][int(v % 1 * images[t].shape[0]) % images[t].shape[0], int(u % 1 * images[t].shape[1]) % images[t].shape[1], :3]
         for (u, v), t in zip(uv[np.array(tris)].mean(1), tex)]
    c = np.array(c, float)
    return c[np.argsort(c.sum(1))[len(c) // 2]]


def with_film_heads(pieces):
    """The same pieces, but every head from the model which plays in the films: that one can move its mouth."""
    out = []
    for p in pieces:
        film = hd_face.FILM_HEADS.get((p['group'], p['id']))
        old = p['pick']
        if not film or p.keys() & {'to', 'at', 'shift'}:
            out.append(p)
            continue
        if old is not is_head:
            out.append({**p, 'pick': (lambda g, old=old: not is_head(g) and (not old or old(g)))})
        if old not in (NOT_HEAD, BANDAGED):
            out.append(P(*film, face=True, stands_for=(p['group'], p['id'])))
    return out


def game_head(piece, disc, groups):
    group, ident = piece['stands_for']
    if groups.get(group) is None:
        groups[group] = disc.group(group)
    return tts_model.Model(groups[group][ident])


def build(name, cache, disc, groups):
    assets, pieces, extra = CAST[name]
    pieces = with_film_heads(pieces)
    skeletons = []
    for a in assets:
        j, _ = cache.model(a)
        skeletons.append((cache.parents, j))
    for (q, j), a in zip(skeletons[1:], assets[1:]):
        if q != skeletons[0][0] or np.abs(j - skeletons[0][1]).max() > 3:
            raise ValueError(f'asset {a} has other joints than {assets[0]}')
    joints, faces = cache.model(assets[0])
    measured = cache.model(extra['like'])[1] if 'like' in extra else faces
    cache.model(assets[0])
    shape = SHAPES[cache.parents]
    images, models = {}, []
    for p in pieces:
        files = groups.setdefault(p['group'], None) or groups.__setitem__(p['group'], disc.group(p['group'])) or groups[p['group']]
        m = tts_model.Model(files[p['id']])
        m = models[-1][1] if models and models[-1][0] == (p['group'], p['id']) else m
        models.append(((p['group'], p['id']), m))
        key = 0x13000000 | m.archive
        if key not in files:
            for other in ('demo15a', 'r_dmo01', 'demo16c', 'r_open'):
                files = groups.get(other) or groups.setdefault(other, disc.group(other))
                if key in files:
                    break
        for t, v in tts_model.textures(files[key]).items():
            images.setdefault(t, v)
    bones = models[0][1].bones
    B = [np.array(b['world']) for b in bones]
    parts, base = Pieces(), Pieces()
    for p, (_, m) in zip(pieces, models):
        if not p.keys() & {'to', 'decal', 'shift'}:
            base.add(m, p, B)
            if 'stands_for' in p:
                base.complete(m, p, B, game_head(p, disc, groups))
    solid = base.arrays()
    for p, (_, m) in zip(pieces, models):
        if 'away' in p:  # only what this model adds to the first one, such as a coat skirt
            tail = Pieces()
            tail.add(m, p, B)
            v, _, _, _, f = tail.arrays()
            centre = v[f].mean(1)
            far = nearest(centre, surface(solid[0][solid[4]], 6)[0])
            use = {tuple(t) for t, d, c in zip(f, far, centre) if d > p['away'] and c[1] < p['below']}
            first = len(parts.V)
            tri = [i for i, t in enumerate(f) if tuple(t) in use]
            for k in ('V', 'N', 'UV', 'W', 'far', 'wig', 'M'):
                getattr(parts, k).extend(getattr(tail, k))
            parts.F += [[first + x for x in tail.F[i]] for i in tri]
            parts.T += [tail.T[i] for i in tri]
            print(f'  {len(tri)} of {len(f)} triangles added from {p["group"]} {p["id"]:08X}')
        else:
            parts.add(m, p, B)
            if 'stands_for' in p and (more := parts.complete(m, p, B, game_head(p, disc, groups))):
                print(f'  {more} triangles of the head found elsewhere in the film model')
    snake = name.startswith('snake') and name not in ('snake bare', 'snake wounded')
    fit = Fit(solid[0], solid[3], solid[4], np.array(base.wig), bones, joints, measured, shape)
    after = fit.error()
    if 'hem' in extra:  # the coat reaches as far down as the original's
        fit.marks['torso'][1][0], fit.marks['leg'][1][3] = extra['hem']
        fit.lines = [fit.line(b) for b in range(len(ROLE))]
    if any('stands_for' in p for p in pieces) and (seams := parts.welded()):
        print(f'  {seams} corners of the neck joined')
    raw, N, UV, W, F = parts.arrays()
    own = Own(fit, raw, W, bones, joints, shape)
    print('  arms and legs longer by', ', '.join(own.note))
    V = own.place(raw, W)
    ways = np.array(parts.M)  # raw ways of the mouth, then as they are on the fitted body
    ways = np.stack([own.place(raw + ways[:, i], W) - V for i in range(4)], 1)
    if 'hem' in extra:
        V = tucked(V, N, F, extra['hem'][0])
    if 'held' in extra:
        thing = held(extra['held'], disc, groups, raw, V, W, B, joints[shape[ROLE[extra['held']['bone']]]])
    if 'fold' in extra:  # his bandaged arm is held in front of the chest, and belongs to it
        w = W[:, 5:7].sum(1)
        fore = V[(w > .9)]
        elbow = joints[shape[3]][1]
        at = fore[fore[:, 1] > elbow - 60]
        c = np.array([(at[:, 0].min() + at[:, 0].max()) / 2, elbow, (at[:, 2].min() + at[:, 2].max()) / 2])
        hand = fore[fore[:, 1] < np.percentile(fore[:, 1], 10)].mean(0)
        a, b = (hand - c) / np.linalg.norm(hand - c), np.array(extra['fold']) / np.linalg.norm(extra['fold'])
        v, k = np.cross(a, b), a @ b
        K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
        R = np.eye(3) + K + K @ K / (1 + k)
        V += w[:, None] * ((V - c) @ R.T + c - V)
        N += w[:, None] * (N @ R.T - N)
        shape = (0, 1, 1, 1, 1) + tuple(shape[5:])
        own.limbs = [x for x in own.limbs if set(x[0][1:]) <= set(shape)]
    if 'legless' in extra:
        stay = [i for i, t in enumerate(F) if W[t, 13:].sum(1).max() < .5]
        F, parts.T = F[stay], [parts.T[i] for i in stay]
    ids = sorted({t for t in parts.T})
    pictures = [picture(t, images) for t in ids]
    T = [ids.index(t) for t in parts.T]
    PW = np.zeros((len(V), len(joints)))
    for b, r in enumerate(ROLE):
        PW[:, shape[r]] += W[:, b]
    far = np.array(parts.far)
    if far.any() and len(joints) == 17 and shape == COMMON:  # long hair: below the neck it follows the original's hair part
        neck = joints[5][1]
        t = np.clip((neck + 20 - V[:, 1]) / 90, 0, 1) * far
        PW *= (1 - t)[:, None]
        PW[:, 16] += t
    F = [list(f) for f in F]
    if 'held' in extra:
        v, n, uv, f, t, images = thing
        F += [[len(V) + int(x) for x in c] for c in f]
        T += [len(pictures) + x for x in t]
        pictures += images
        row = np.eye(len(joints))[extra['held']['part']]
        V, N, UV, PW = np.concatenate([V, v]), np.concatenate([N, n]), np.concatenate([UV, uv]), np.concatenate([PW, np.tile(row, (len(v), 1))])
    if 'keep' in extra:
        chest = [i for i, t in enumerate(F) if W[t, 2].mean() > .5]
        coat = mean_colour(UV, [F[i] for i in chest], [T[i] for i in chest], pictures) if extra['keep'] == 'skirt' else None
        source, stay, tint = kept(extra['keep'], cache, assets, joints, faces, coat)
        if extra['keep'] == 'pack':  # the belt lies on his skin; the drum hangs free
            skin, which = surface(V[np.array(F)], 10)
            out = N[np.array(F)].mean(1)[which]
            out /= np.maximum(np.linalg.norm(out, axis=1), 1e-6)[:, None]
            moved = []
            for q, uv, p, t in stay:
                q = np.array(q, float)
                near = np.linalg.norm(skin[None] - q[:, None], axis=2)
                k = near.argmin(1)
                if p in (0, 1) and near.min(1).max() < 130 and q[:, 2].min() > -60:
                    q += out[k] * np.maximum(9 - ((q - skin[k]) * out[k]).sum(1), 0)[:, None]
                moved.append((list(q), uv, p, t))
            stay = moved
        slots, more = {}, [[], [], [], []]
        if tint is not None:
            shade = np.mean([cache.image(source, t)[..., :3].mean((0, 1)) for _, _, _, t in stay], 0)
        for q, uv, p, t in stay:
            if t not in slots:
                slots[t] = len(pictures)
                image = cache.image(source, t).copy()
                if tint is not None:  # match the HD coat
                    image[..., :3] = np.clip(image[..., :3] * (.6 * tint.sum() / shade.sum()), 0, 255)
                pictures.append(image)
            n = np.cross(np.subtract(q[2], q[0]), np.subtract(q[1], q[0]))
            first = len(V) + len(more[0])
            for c, u in zip(q, uv):
                more[0].append(c); more[1].append(n); more[2].append(u); more[3].append(np.eye(len(joints))[p])
            F += [[first, first + 2, first + 1], [first, first + 3, first + 2]]
            T += [slots[t]] * 2
        if stay:
            V, N, UV, PW = (np.concatenate([a, np.array(b)]) for a, b in zip((V, N, UV, PW), more))
        print(f'  {len(stay)} original faces kept ({extra["keep"]})')
    chunk = pack(assets[0], joints, V, N, UV, PW, F, T, pictures)
    err = ' '.join(f'{n} {fit.before[n]:.0f}>{after[n]:.0f}' for n in GROUPS)
    print(f'{name:20} {assets}: {len(F)} triangles, scale {fit.scale:.2f}, distance {err}', flush=True)
    shown = (V[np.array(F)], UV[np.array(F)], N[np.array(F)], [pictures[t] for t in T], faces, assets[0])
    return labelled(assets, chunk, (), hd_face.speaker(name), ways, own.limbs), shown


def preview(name, shown, cache, folder):
    from draw_model import draw
    from PIL import Image
    v, uv, n, tex, faces, asset = shown
    ot, ou, oc = [], [], []
    for q, u, _, t in faces:
        ot += [(q[0], q[2], q[1]), (q[0], q[3], q[2])]
        ou += [(u[0], u[2], u[1]), (u[0], u[3], u[2])]
        oc += [cache.image(asset, t)] * 2
    ot, ou = np.array(ot), np.array(ou)
    box = (np.array([-420.0, ot[..., 1].min() - 20, -420]), np.array([420.0, ot[..., 1].max() + 30, 420]))
    if name not in CAST:
        both = np.concatenate([v, ot]).reshape(-1, 3)
        box = (both.min(0), both.max(0))
        sheet = Image.new('RGB', (1200, 420))
        for i, (args, yaw) in enumerate((((ot, ou, oc), .6), ((v, uv, tex), .6), ((ot, ou, oc), 1.57), ((v, uv, tex), 1.57), ((v, uv, tex), 2.6))):
            sheet.paste(draw(*args, yaw=yaw, box=box, size=(400, 210), nrm=n if args[0] is v else None), (i % 3 * 400, i // 3 * 210))
        sheet.paste(draw(np.concatenate([v, ot]), np.concatenate([uv, ou]), [(90, 140, 210)] * len(v) + [(230, 150, 60)] * len(ot), box=box, yaw=.6, size=(400, 210)), (800, 210))
        sheet.save(Path(folder) / f'{name.replace(" ", "_")}.png')
        return
    sheet = Image.new('RGB', (6 * 200, 420))
    for i, (args, yaw) in enumerate((((ot, ou, oc), 0.0), ((v, uv, tex), 0.0), ((v, uv, tex), 2.6), ((ot, ou, oc), 1.57), ((v, uv, tex), 1.57))):
        sheet.paste(draw(*args, yaw=yaw, box=box, size=(200, 420), nrm=n if args[0] is v else None), (i * 200, 0))
    both = np.concatenate([v, ot])
    sheet.paste(draw(both, np.concatenate([uv, ou]), [(90, 140, 210)] * len(v) + [(230, 150, 60)] * len(ot), box=box, size=(200, 420)), (1000, 0))
    sheet.save(Path(folder) / f'{name.replace(" ", "_")}.png')


def labelled(assets, chunk, partial=(), speaker=0, ways=None, limbs=()):
    """partial: the parts of the original which this replaces; the others stay. None: everything.
    ways: for each of the first vertices, how far open, wide, round and shut eyes carry it. limbs: arms and legs with joints of their own."""
    mask = sum(1 << p for p in partial)
    move = np.zeros((0, 4, 3)) if ways is None or not speaker else np.round(ways * 16).astype(int)
    use = np.nonzero(np.abs(move).max((1, 2)) > 0)[0] if len(move) else []
    if len(use) == 0:
        speaker = 0
    tail = struct.pack('<2I', speaker, len(use)) + b''.join(struct.pack('<I12h', i, *move[i].ravel()) for i in use)
    tail += struct.pack('<I', len(limbs)) + b''.join(struct.pack('<4I9f', *p, *np.ravel(q)) for p, q in limbs)
    return struct.pack(f'<{len(assets) + 4}I', len(assets), *assets, mask & 0xFFFFFFFF, mask >> 32, len(chunk)) + chunk + tail


def job(name):
    import io
    from contextlib import redirect_stdout
    log = io.StringIO()
    with redirect_stdout(log):
        cache, disc = Cache(sys.argv[1], sys.argv[2]), tts_extract.Discs(*sys.argv[3].split('|'))
        if name in hd_machines.MACHINES:
            chunk, shown = hd_machines.build(name, cache, disc, picture, pack)
            chunk = labelled(hd_machines.MACHINES[name]['assets'], chunk, hd_machines.MACHINES[name].get('partial', ()))
        elif name in hd_weapons.WEAPONS:
            chunk, shown = hd_weapons.build(name, cache, disc, picture, pack, lambda wearer: build(wearer, cache, disc, {})[0])
            chunk = labelled(hd_weapons.WEAPONS[name]['assets'], chunk)
        elif name in hd_pose.POSED:
            chunk, shown = hd_pose.build(name, cache, disc, sys.modules[__name__])
            chunk = labelled(hd_pose.POSED[name]['assets'], chunk)
        elif name in hd_limbs.LIMBS:
            chunk, shown = hd_limbs.build(name, cache, disc, sys.modules[__name__])
            chunk = labelled(hd_limbs.LIMBS[name]['assets'], chunk)
        else:
            chunk, shown = build(name, cache, disc, {})
        if len(sys.argv) > 5:
            sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'model-validator'))
            preview(name, shown, cache, sys.argv[5])
    return chunk, log.getvalue()


ALL = list(CAST) + list(hd_machines.MACHINES) + list(hd_weapons.WEAPONS) + list(hd_pose.POSED) + list(hd_limbs.LIMBS)


def main():
    """With names, only those bodies are made again; the others come from the parts of the last run."""
    from concurrent.futures import ProcessPoolExecutor, as_completed
    parts = Path(sys.argv[4] + '.parts')
    parts.mkdir(parents=True, exist_ok=True)
    if len(sys.argv) > 5:
        Path(sys.argv[5]).mkdir(parents=True, exist_ok=True)
    names, failed = sys.argv[6:] or ALL, []
    with ProcessPoolExecutor(int(os.environ.get('JOBS', 5))) as pool:
        jobs = {pool.submit(job, n): n for n in names}
        for done in as_completed(jobs):
            try:
                chunk, log = done.result()
            except Exception as error:
                failed.append(jobs[done])
                print(jobs[done], 'FAILED:', repr(error), flush=True)
                continue
            print(log, end='', flush=True)
            (parts / f'{jobs[done]}.bin').write_bytes(chunk)
    missing = [n for n in ALL if not (parts / f'{n}.bin').exists()]
    if failed or missing:
        raise SystemExit(f'not written; failed: {failed}, missing: {missing}')
    speech = parts.parent / 'speech.bin'
    out = struct.pack('<8sI', b'MGSHD007', len(ALL)) + b''.join((parts / f'{n}.bin').read_bytes() for n in ALL)
    out += speech.read_bytes() if speech.exists() else b''
    Path(sys.argv[4]).write_bytes(out)
    print(f'{len(ALL)} bodies, {len(out) / 1e6:.1f} MB')


if __name__ == '__main__':
    main()
