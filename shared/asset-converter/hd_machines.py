"""Animals, machines and posed bodies for the HD file: each Twin Snakes mesh follows one part of the original.

Used by hd_cast.py, which writes the file. A model is laid onto its original in one of these ways:
  move   one scale per axis and one shift for everything (both games mostly share the layout)
  boxes  each part is scaled evenly and centred on the box of its original part (Metal Gear REX)
  bones  each bone is carried from joint to joint, so legs of other proportions still meet (wolf, raven)
  yaw    turned about the vertical axis and shifted until both surfaces lie closest (bodies lying or sitting)
  free   like yaw, with any rotation (Raven's gun on the ground)
`first` marks a hull with crew and glass of its own inside (the glass of the HD model is left out).
"""
import itertools

import numpy as np

import hd_face
import hd_weapons
import tts_model

LEG = {15: 1, 16: 2, 17: 3, 18: 4, 19: 5, 20: 5, 23: 7, 25: 8, 26: 8, 29: 9, 30: 10, 27: 11, 28: 12}
LEG_R = {31: 1, 32: 2, 33: 3, 34: 4, 35: 5, 36: 5, 39: 7, 41: 8, 42: 8, 45: 9, 46: 10, 43: 11, 44: 12}
HIND = {17: 1, 1: 1, 18: 2, 3: 3, 4: 4, 19: 4, 20: 5, 21: 6, 22: 7, 23: 8}  # rotors, gun, missiles; the rest is hull
TANK = {1: 0, 2: 0, 3: 0, 4: 3, 5: 5, 6: 5, 7: 4, 9: 4, 10: 4, 11: 6, 13: 8, 12: 9, 14: 11, 15: 4, 16: 12, 17: 12, 18: 13,
        19: 13, 20: 14, 21: 14}
# Twin Snakes bone: original part, bone where it starts, bone where it ends, original joints of both (None: free end)
BODY = (0, 15, 7, 4, 13)  # trunk: from the neck to the hips
WOLF = {0: BODY, 1: BODY, 2: BODY, 3: BODY, 18: BODY, 23: BODY,
        4: (16, 4, 6, 16, 17), 5: (16, 4, 6, 16, 17), 6: (17, 6, None, 17, None),  # tail
        15: (4, 15, 16, 4, 5), 16: (5, 16, None, 5, None), 17: (6, 17, None, 6, None),  # neck, head, jaw
        7: (13, 7, 8, 13, 14), 8: (14, 8, 9, 14, 15), 9: (15, 9, None, 15, None), 10: (15, 9, None, 15, None),
        11: (10, 11, 12, 10, 11), 12: (11, 12, 13, 11, 12), 13: (12, 13, None, 12, None), 14: (12, 13, None, 12, None),
        19: (1, 19, 20, 1, 2), 20: (2, 20, 21, 2, 3), 21: (3, 21, None, 3, None), 22: (3, 21, None, 3, None),
        24: (7, 24, 25, 7, 8), 25: (8, 25, 26, 8, 9), 26: (9, 26, None, 9, None), 27: (9, 26, None, 9, None)}
RAVEN = {0: (0, 0, None, 0, None), 1: (6, 1, None, 6, None), 2: (1, 2, None, 1, None), 3: (1, 2, None, 1, None),
         4: (1, 2, None, 1, None), 5: (4, 5, 7, 4, 5), 6: (4, 5, 7, 4, 5), 7: (5, 7, None, 5, None),
         8: (2, 8, 10, 2, 3), 9: (2, 8, 10, 2, 3), 10: (3, 10, None, 3, None)}


ARM = {8: (0, 8, 9, 0, 1), 9: (1, 9, 10, 1, 2), 10: (2, 10, None, 2, None)}
FIN_L, FIN_R, VEST = ('demo01a', 0x0A4EC423), ('demo01a', 0x0AAEC423), ('demo02a', 0x0AA52C5C)
GEAR = (1.7, 1.7, 1.7)

SNOWMOBILE = dict(scale=.94, shift=(0, 0, 324), drop=lambda m: m == 13)  # its windshield is a see-through model of its own
# Deer: the trunk runs from the first neck joint to the hips; the hooves (their own lengths in `stretch`) meet the ground.
TRUNK = lambda part: (part, 0, 3, 6, 0)
TYRE = 0xB7C1CC
HANGING = {4: -70}  # degrees: they walk with the tail down
DEER = {0: TRUNK(1), 1: TRUNK(1), 2: TRUNK(0), 3: TRUNK(0), **{b: (20, 4, None, 20, None) for b in (4, 5, 6)},
        15: (6, 15, 16, 6, 7), 16: (7, 16, None, 7, None), 17: (7, 16, None, 7, None)}
for first, joint in ((18, 8), (23, 2)):  # front legs
    DEER[first] = TRUNK(1)
    DEER.update({first + 1 + i: (joint + i, first + 1 + i, first + 2 + i if i < 3 else None, joint + i, joint + i + 1 if i < 3 else None)
                 for i in range(4)})
for first, joint in ((7, 16), (11, 12)):  # hind legs
    DEER.update({first + i: (joint + i, first + i, first + 1 + i if i < 3 else None, joint + i, joint + i + 1 if i < 3 else None)
                 for i in range(4)})


# The frame around the helicopter's glass and its wipers: only the film model has them apart from the seats.
CANOPY_FRAME = ('demo02a', 0x0A74882E, dict(drop=lambda m: m not in (25, 37, 38, 39, 40), parts={},
                                            only=lambda c: (np.abs(c[:, 0]) < 700) & (c[:, 2] > 3700)))
CANOPY_GLASS = ('demo02a', 0x0A74882E, dict(drop=lambda m: m != 42, parts={}))


def jeep_post(V):
    """The post of the machine gun stands a little further forward in the original, and the gun with it."""
    k = (np.abs(V[:, 0]) < 60) & (V[:, 1] > 580) & (V[:, 2] > -1080) & (V[:, 2] < -920)
    V[k, 2] += 97
    V[k & (V[:, 1] > 1300), 1] += 72  # and higher: up to the mount


WRECK_A, WRECK_B = (0, 1, 2, 3, 4, 5, 6, 7, 8, 36), (9, 10, 11, 12, 13, 14, 37)
PARKED = (0, 1, 2, 3, 4, 5, 6, 7, 8, 32)


def M(assets, pieces, way, **how):
    return dict(assets=assets, pieces=pieces, way=way, **how)


# Twin Snakes' capsule has more room than the original's, and Snake is as big in both. Fittings which would stand in his
# chest and arms go outwards, just as far as he needs in the film, or away: middle of the piece, then its way or None.
MACHINES = {
    'wolf dog': M((9380, 9384), [('area14a', 0x0A913BA4)], 'bones', bones=WOLF, scale=1.32),
    'raven bird': M((7304,), [('demo08a', 0x0A2137BA)], 'bones', bones=RAVEN, scale=1.1, stretch={5: 1.56, 7: 1.56, 8: 1.56, 10: 1.56},
                    drop=lambda m: 11 <= m <= 16),  # it flies: the original has no legs either
    # The ground under Wolf is a model of its own, with her blood and without it. Twin Snakes' snow covers both by a hand's breadth;
    # seen from high above the old rectangle came through.
    'wolf blood': M((11309,), [], 'spill', above=10),
    # The snow under her: in shots from above the game hides the field and shows only this piece. It lies just below the new snow,
    # covered where the field is there (above it, it was a light rectangle around her).
    'wolf snow': M((11310,), [], 'spill', above=-60, whole=True),
    # The live floor before the laboratory lies in one plane with the grating over it; it glows through from below.
    'live floor': M((8772,), [], 'spill', above=-40, whole=True),
    'mouse': M((379,), [('area01a', 0x0A713A4F)], 'move', scale=.638, shift=(0, 51, -37), part=0),
    'gun camera': M((4539,), [('area05a', 0x0A01A8CD)], 'boxes', parts={1: 0}, drop=lambda m: m == 0),
    'tank': M((7301,), [('area08a', 0x0A3750D1)], 'move', scale=.918, shift=(0, 341, 0), parts=TANK),
    'parked tank': M((3041,), [('area08a', 0x0A3750D1)], 'move', scale=(.918, .918, .865), shift=(0, -1549, -5385), part=1,
                     drop=lambda m: m < 4),  # the hull belongs to the room
    'helicopter': M((710,), [('area19a', 0x0A747828, dict(drop=lambda m: m in (16, 29))), CANOPY_FRAME], 'move', scale=1, shift=(0, -250, 0),
        parts=HIND, part=0, first=True, blades=(1, 2)),
    # In the fight nobody sits inside and the glass is painted on the hull: dark panes which hide the empty cockpit.
    'helicopter fight': M((10640,), [('area19a', 0x0A747828, dict(drop=lambda m: m in (16, 29))), CANOPY_FRAME, CANOPY_GLASS], 'move', scale=1, shift=(0, -250, 0),
        parts=HIND, part=0, first=True, blades=(1, 2), dark_glass=(27, 29, 33)),
    'rex': M((14488,), [('area25a', 0x0AA155F8)], 'boxes',
             parts={12: 0, 1: 1, 2: 2, 4: 3, 5: 4, 6: 5, 7: 5, 8: 6, 9: 7, 10: 7, 11: 8, 13: 9, 14: 9}),
    'rex left leg': M((14489,), [('area25a', 0x0AA155F8)], 'boxes', parts=LEG),
    'rex right leg': M((14490,), [('area25a', 0x0AA155F8)], 'boxes', parts=LEG_R),
    # The submarine stays the original's: its light of the water is a second skin which moves over a textured hull. Twin Snakes' hull was
    # a black shape in the opening, and with that light laid on it pieces of both jumped from picture to picture (seen by the owner, 2026-12-28).
    # Only the closed pod: the films are staged for the original's cabin and hatch, and Snake goes through walls and pipes of this one.
    'pod closed': M((19154,), [('demo50a', 0x0A81738D)], 'move', scale=(5.26, 5.26, 6.25), shift=(1927.8, -565.5, 2060), part=0, gain=1.9,
        rail=(1, (0, 0, 1800), -23.3)),
    'pod far': M((19157,), [('demo50a', 0x0A81738D)], 'move', scale=(5.26, 5.26, 6.25), shift=(1927.8, -565.5, 2060), part=0, gain=1.9),
    # The moving light on both hulls is a model of its own (19143, 19160), just outside: these stay a little smaller.
    'raven gun': M((967, 12425), [('area23a', 0x0AB44798), ('area23a', 0x0A8438CD)], 'free', onto=((0, 1), (6, 7, 8, 9)),
                   keep=(2, 3, 4, 5)),
    'chief lying': M((965,), [('area05a', 0x0AA61074)], 'yaw', scale=.98),
    'johnny lying': M((4536,), [('area05a', 0x0ABB4645)], 'yaw', scale=1, turn=-90),
    # Things in the rooms. `yaw` finds how they are turned; `onto` names the original parts which each piece replaces.
    # The gear he leaves at the lift: Twin Snakes' is nearly black, and on the dark grating of the new dock it could hardly be seen
    # (owner, 2026-12-28). The original's lies on a light floor; brightened to about what the console shows.
    'fins': M((382,), [FIN_L, FIN_R], 'yaw', onto=((0,), (1,)), scale=1.1, tint=GEAR),
    'fins with shadow': M((378,), [FIN_L, FIN_R], 'yaw', onto=((0,), (1,)), scale=1.1, keep=(2,), tint=GEAR),
    'diving vest': M((383,), [VEST], 'yaw', scale=.83, tint=GEAR),
    'diving vest with shadow': M((380,), [VEST], 'yaw', onto=((0,),), scale=.83, keep=(1,), tint=GEAR),
    'diving goggles': M((384,), [('demo01a', 0x0AD8FC85)], 'yaw', onto=((1,),), scale=1.15, tint=GEAR),
    'diving gear': M((375,), [VEST, FIN_L, FIN_R, ('demo01a', 0x0AD8FC85)], 'yaw', onto=((0,), (4,), (3,), (2,)), scale=(.83, 1.1, 1.1, 1.15), tint=GEAR),
    'missile': M((715, 10646), [('area19a', 0x0A0CE62A)], 'move', scale=1, shift=(0, 0, 140), part=0, gain=1.8),
    'missile in flight': M((10371,), [('area19a', 0x0A0CE62A)], 'move', scale=.75, shift=(0, 0, 105), part=0, gain=1.8),
    'camera': M((1558,), [('area02a', 0x0A7F8D0A)], 'move', scale=(1, 1, 1.2), shift=(-19, -205, -339), parts={1: 0}, drop=lambda m: m == 0),
    'camera arm': M((1562,), [('area02a', 0x0A7F8D0A)], 'move', scale=(1, 1, 1.6), shift=(0, -180, 0), parts={0: 0}, drop=lambda m: m == 1),
    'torture machine': M((4930,), [('area16a', 0x0A1BBCA3)], 'move', scale=1, shift=(0, -10, 65), part=1),
    'red crate': M((4932,), [('area16a', 0x0AEDA95F)], 'boxes', part=0),
    'handset': M((4934,), [('demo16b', 0x0A3321EC)], 'yaw', scale=.95),
    'ketchup': M((5310,), [('demo16d', 0x0AEB9976)], 'yaw', scale=.64),
    'johnny kneeling': M((5625,), [('area05a', 0x0ABB4645)], 'yaw', scale=1),
    'mantis mask': M((8097,), [('demo10a', 0x0A67E68F)], 'free', onto=(None,), scale=1.1),
    'bust': M((8099,), [('area13a', 0x0A4A5C2D)], 'yaw', scale=1.04),
    'broken bust': M((8106,), [('area13a', 0x0A0D67A0)], 'yaw', scale=1.04),
    'trophy': M((8104,), [('area13a', 0x0A764532)], 'yaw', scale=1),
    'arm chair': M((8105,), [('area13a', 0x0A34E12B)], 'yaw', scale=.98),
    'book': M((8112,), [('area13a', 0x0A48A6C8)], 'yaw', scale=1.03),
    'desk chair': M((9031,), [('area12b', 0x0A659198)], 'yaw', scale=.73),
    'monitor': M((9035,), [('area12b', 0x0AEFD0FD)], 'yaw', scale=1.02),
    'broken monitor': M((9036,), [('area12b', 0x0AE849FD)], 'yaw', scale=1.02),
    'parked tank hull': M((3042,), [('area08a', 0x0A3750D1)], 'boxes', parts={1: 2, 2: 2, 3: 2}, reverse=True),  # the gun points over the engine
    'rex cockpit': M((14498,), [('demo24c', 0x0A2CB6E6)], 'move', scale=1, shift=(0, -700, 581), floor=-950, part=0, gain=1.6),
    'rex cockpit with liquid': M((14491,), [('area25a', 0x0AB98D6F)], 'move', scale=1, shift=(0, -700, 581), floor=-950, part=0, head=1),
    'rex missile': M((14510,), [('area25a', 0x0AB15EE4)], 'boxes', part=0, limit=2.2),
    'bomb': M((1968,), [('area26a', 0x0A517843)], 'yaw', scale=1.2),
    'cut off arm': M((14493,), [('nj2_dmo', 0x0AA530FF)], 'bones', bones=ARM, scale=.95),
    'cut off arm red': M((18350,), [('nR2_dmo', 0x0AA530FF)], 'bones', bones=ARM, scale=.95),
    'pod in the distance': M((19159,), [('demo50a', 0x0A18ACE3)], 'boxes', part=0),
    'meryl lying': M((1949,), [('mrl_lie', 0x0AA7AF24)], 'yaw', onto=((1, 2, 3, 4),), scale=1, keep=(0,), mirror=True, settle=(.82, 30),
                     asleep=('mrd_ttp', 0x0AF13A39)),
    # From the second disc.
    'jeep': M((15112,), [('2:area27a', 0x0A844D1C)], 'move', scale=.83, shift=(0, 387, -110), part=0, touch=jeep_post, tint=(1.5, 1.45, 1.27)),
    'jeep wheels': M((15115,), [('2:area27a', 0x0A844D2E)], 'boxes', parts={1: 2, 5: 2, 2: 1, 6: 1, 3: 4, 7: 4, 4: 3, 8: 3}),
    'jeep gun': M((15116,), [('2:area27a', 0x0A34951F)], 'move', scale=.83, shift=(0, 160, 14), part=0),
    'drum': M((15121,), [('2:area27b', 0x0A0765DB)], 'move', scale=(1.95, 2.5, 1.95), shift=(0, 0, 0), part=0),
    'stag': M((19331,), [('2:demo51b', 0x0A23D137)], 'bones', bones=DEER, scale=.96, tilt=HANGING, lift=50, stretch={22: .66, 27: .66, 10: .78, 14: .78}),
    'deer': M((19332,), [('2:demo51b', 0x0A063237)], 'bones', bones=DEER, scale=.95, tilt=HANGING, lift=70, stretch={22: .62, 27: .62, 10: .66, 14: .66}),
    'snowmobile': M((19334,), [('2:demo51b', 0x0A513AA6)], 'move', parts={3: 3, 10: 3, 4: 6, 11: 6, 6: 7, 12: 7}, part=0, **SNOWMOBILE),
    'snowmobile standing': M((19333,), [('2:demo51b', 0x0A513AA6)], 'move', part=1, **SNOWMOBILE),
    'snowmobile far': M((19335,), [('2:demo51b', 0x0A513AA6)], 'move', part=1, **SNOWMOBILE),
    'crane hook': M((12004,), [('2:area21a', 0x0ACD5A89)], 'move', scale=1, shift=(-12, 0, 0), part=3),
    'crane': M((12006,), [('2:area21a', 0x0AC47DC9)], 'move', scale=1, shift=(0, 0, 0), part=0),
    'raven gun barrels': M((12427,), [('2:demo23a', 0x0A96E520)], 'move', scale=1.14, shift=(0, -790, -145), part=1),
    'liquid at the controls': M((14492,), [('area25a', 0x0AB98D6F)], 'move', scale=1, shift=(0, -700, 581), floor=-950, part=0,
                                without=(0x6A6E03,), head=1),
    'baker sitting': M((6948,), [('area06c', 0x0ACB21D1)], 'yaw', scale=1.02, turn=45, still=True),
    # Found through the cast lists of the films (see film_cast.py).
    'dock lift': M((381,), [('demo01a', 0x0A64CE19)], 'move', scale=1, shift=(0, -250, 0), part=1),
    'canopy': M((713, 10643), [('demo02a', 0x0A74882E)], 'move', scale=1, shift=(0, -250, 0), part=0, drop=lambda m: m != 42, tint=(1.7, 1.4, 1.3)),
    'windshield': M((19338, 19339), [('2:demo51b', 0x0A513AA6)], 'move', scale=.94, shift=(0, 0, 324), part=0, drop=lambda m: m != 13),
    'nose wheels': M((714,), [('demo02a', 0x0A74882E)], 'move', scale=(1.1, 1.15, 1.1), shift=(0, 3823, -4588), part=0,
                     drop=lambda m: m not in (18, 19, 36)),
    'left wheel': M((716,), [('demo02a', 0x0A74882E)], 'move', scale=.83, shift=(-877, 2533, 763), part=0, drop=lambda m: m != 8),
    'right wheel': M((717,), [('demo02a', 0x0A74882E)], 'move', scale=.83, shift=(877, 2533, 763), part=0, drop=lambda m: m != 9),
    'tracks left': M((7305, 7307, 7308), [('demo08a', 0x0ACBB217), ('demo08a', 0x0AF3B537)], 'move', scale=(.918, 1, .9), shift=(0, 500, -120), part=0),
    'tracks right': M((7306, 7309, 7310), [('demo08a', 0x0A1B4D79), ('demo08a', 0x0A1C8D92)], 'move', scale=(.918, 1, .9), shift=(0, 500, -120), part=0),
    'open cockpit': M((1547,), [('2:demo24b', 0x0ABFCB50, dict(scale=(1, .906, .847), shift=(0, -777, -23))),
                                ('2:demo24a', 0x0A2CB6E6, dict(scale=(1.274, 1.154, 1.079), shift=(0, 572, -2588)))], 'move', part=2),
    'suit on the floor': M((1956,), [('2:demo26a', 0x0A2F15DC)], 'yaw'),
    'mask': M((969,), [('2:demo05b', 0x0A0CC58A)], 'yaw', scale=1.15),
    'level card': M((4540,), [('demo05a', 0x0A2B1AFF)], 'move', scale=(1.33, 1.16, 1), shift=(0, 32.5, 0), part=0),
    'gold card': M((8447, 14127), [('demo10a', 0x0A57941E)], 'move', scale=(1.33, 1.16, 1), shift=(0, 32.5, 0), part=0),
    'blue card': M((8448, 14126), [('demo10a', 0x0A579407)], 'move', scale=(1.33, 1.16, 1), shift=(0, 32.5, 0), part=0),
    'gold card shown': M((14124,), [('demo10a', 0x0A57941E)], 'move', scale=(1.33, 1.16, 1), shift=(0, 32.5, 0), part=0, like=(8447, (0,))),
    'ration': M((5308,), [('demo16d', 0x0AA602F4)], 'yaw', scale=1.3),
    'handkerchief': M((5309,), [('demo16d', 0x0A596E3E)], 'yaw', scale=1.1),
    'dome': M((14499,), [('2:demo25a', 0x0A85F970)], 'move', scale=(.94, .94, .65), shift=(-642, 46, 1023), part=0, keep_pictures=(34029,)),
    'dome shot off': M((14503,), [('2:demo25a', 0x0A85F970)], 'move', scale=(.87, .87, .5), shift=(-546, 41, 1430), part=0),
    'tank drum': M((7311,), [('demo08a', 0x0A268B6E)], 'boxes', part=0),
    'burst drum': M((15118, 15119), [('2:area27b', 0x0A0765DB)], 'move', scale=(1.95, 2.5, 1.95), shift=(0, 240, 0), part=0, torn=(330, 45)),
    'stealth device': M((19337,), [('2:demo51b', 0x0A4CD786)], 'free', turn=180),
    'bandana': M((19336,), [('r_sna', 0x0A265239, dict(strand=(0, 1, 2, 3), lay=33)), ('r_sna', 0x0A26523A, dict(strand=(0, 4, 5, 6), lay=-31))],
                 'move', scale=.98, shift=(0, 0, 0), part=0, keep=(0,)),
    # The jeeps after the chase are part of the room, which keeps the rest of its own.
    'jeep wrecks': M((15656,), [('2:demo51a', 0x0A13D0D2, dict(like=(15112, WRECK_A))),
                                ('2:demo51a', 0x0A13D0D2, dict(like=(15112, WRECK_B), drop=lambda m: m in (5, 12)))],
                     'move', scale=.83, shift=(0, 387, -110), part=0, tint=(2.5, 2.4, 2.0), partial=WRECK_A + WRECK_B),
    'jeep parked': M((15111,), [('2:demo51a', 0x0A13D0D2, dict(like=(15112, PARKED)))], 'move', scale=.83, shift=(0, 387, -110),
                     part=0, tint=(1.5, 1.45, 1.27), partial=PARKED),
}
# Drawn before everything else in the scene, so that explosions and smoke, which know their distance, come out on top of them.
DRAWN_FIRST = {
    'tank', 'parked tank', 'parked tank hull', 'tank drum', 'dome', 'dome shot off', 'tracks left', 'tracks right', 'burst drum',
    'rex', 'rex left leg', 'rex right leg', 'open cockpit', 'left wheel', 'right wheel', 'nose wheels',
}
# The originals never draw a face from behind; a film's camera may stand behind the wall of a lift and look through it. These
# closed bodies do the same (shown from 26 sides, less than 3% of them would be missing); the lift is a cage in both games.
ONE_SIDED = {
    'arm chair', 'baker sitting', 'bandana', 'blue card', 'bomb', 'book', 'broken bust', 'broken monitor', 'burst drum', 'bust',
    'camera', 'chief lying', 'crane', 'crane hook', 'cut off arm', 'cut off arm red', 'deer', 'desk chair', 'diving goggles',
    'dock lift', 'dome', 'dome shot off', 'gold card', 'gold card shown', 'gun camera', 'handset', 'jeep', 'jeep gun',
    'jeep parked', 'jeep wrecks', 'johnny kneeling', 'johnny lying', 'ketchup', 'left wheel', 'level card',
    'liquid at the controls', 'monitor', 'mouse', 'nose wheels', 'parked tank', 'parked tank hull', 'pod closed', 'pod far',
    'ration', 'raven gun', 'raven gun barrels', 'red crate', 'rex', 'rex left leg', 'rex missile', 'rex right leg',
    'right wheel', 'stag', 'stealth device', 'tank', 'tank drum', 'torture machine',
    'tracks left', 'tracks right', 'wolf dog',
}


# Shadows on the floor which belong to a kept model: number of the picture: how dark. The original takes the first one away from the
# floor and mixes the second one with it, half and half; as solid pictures they are a black square and a blue rag.
FLOOR_SHADOWS = {0x3A13: .45, 0x207D: .5, 0x9C54: .45}  # the last one: Meryl's on REX


def floor_shadow(a, dark):
    cover = a[..., :3].max(-1).astype(float)
    cover = cover / cover.max() if (a[..., 3] > 0).all() else (a[..., 3] > 0).astype(float)
    cover = cover.repeat(4, 0).repeat(4, 1)
    for axis in (0, 1):
        for _ in range(3):
            cover = sum(np.roll(cover, k, axis) for k in range(-3, 4)) / 7
    return np.dstack([np.zeros((*cover.shape, 3)), cover * dark * 255]).astype(np.uint8).view(hd_weapons.KINDS[8])


def gather(model, drop, without=()):
    V, N, UV, B, F, T = [], [], [], [], [], []
    for g in model.groups:
        if drop and drop(g['mesh']) or g['textures'][1] in without:
            continue
        first = len(V)
        for c in g['corners']:
            V.append(c['p']); N.append(c['n']); UV.append(c['uv']); B.append((g['mesh'], g['bone'], c['w']))
        F += [[first + i for i in t] for t in g['triangles']]
        T += [(g['textures'][1], bool(g['flags'] & 0x1000))] * len(g['triangles'])
    return np.array(V, float), np.array(N, float), np.array(UV, float), B, np.array(F), T


def unwrapped(V, N, UV, B, F, repeats):
    """Texture coordinates are stored up to 8 repeats, and 8 becomes -8. Long plates with 16 repeats then have the same value at both ends
    and one smeared picture. Adds the lost 16 where that comes closest to the usual number of repeats per unit along z."""
    V, N, UV, B, F, n = list(V), list(N), list(UV), list(B), np.array(F), 0
    for f in F:
        z = np.array([V[k][2] for k in f])
        if np.ptp(z) < 1000:
            continue
        a, b = int(z.argmin()), int(z.argmax())
        for axis in (0, 1):
            d = UV[f[b]][axis] - UV[f[a]][axis]
            wanted = repeats * (z[b] - z[a])
            turn = min((0, 16, -16), key=lambda x: abs(abs(d + x) - wanted))
            if turn == 0 or abs(d) > 1.01 or max(abs(UV[k][axis]) for k in f) < 4.9:
                continue
            for i in range(3):  # corners nearer to the far end get the lost turn
                if abs(z[i] - z[b]) < abs(z[i] - z[a]):
                    k = f[i]
                    V.append(V[k]); N.append(N[k]); B.append(B[k])
                    UV.append(UV[k] + np.array([turn, 0] if axis == 0 else [0, turn]))
                    f[i] = len(V) - 1
            n += 1
    print(f'  {n} long plates with their lost repeats')
    return np.array(V), np.array(N), np.array(UV), B, F


def samples(tri, step):
    """Points spread over triangles, for distances."""
    tri = np.asarray(tri, float)
    out = []
    for t in tri:
        n = int(np.clip(np.ptp(t, 0).max() / step, 1, 24))
        for i in range(n + 1):
            for j in range(n + 1 - i):
                out.append(t[0] + (t[1] - t[0]) * i / n + (t[2] - t[0]) * j / n)
    return np.array(out)


def closest(a, b):
    """For each point of a: distance to b and index there."""
    d, k = np.empty(len(a)), np.empty(len(a), int)
    b2 = (b * b).sum(1)
    for i in range(0, len(a), 1024):
        p = a[i:i + 1024]
        q = (p * p).sum(1)[:, None] + b2 - 2 * (p @ b.T)
        k[i:i + 1024] = q.argmin(1)
        d[i:i + 1024] = np.sqrt(np.maximum(q.min(1), 0))
    return d, k


def thin(p, n=700):
    return p[np.random.default_rng(1).permutation(len(p))[:n]]


def register(a, b, starts, upright, scale=None, still=False):
    """Turn, scale and shift a onto b; from several starts, the closest result."""
    a, b = thin(a), thin(b, 1100)
    best = None
    for R in starts:
        s = scale or np.linalg.norm(np.ptp(b, 0)) / np.linalg.norm(np.ptp(a, 0))
        t = b.mean(0) - s * (R @ a.mean(0))
        for _ in range(25):
            p = s * a @ R.T + t
            _, k = closest(p, b)
            _, m = closest(b, p)
            x, y = np.concatenate([a, a[m]]), np.concatenate([b[k], b])
            xc, yc = x - x.mean(0), y - y.mean(0)
            if still:
                pass
            elif upright:
                h = xc[:, [0, 2]].T @ yc[:, [0, 2]]
                g = np.arctan2(h[0, 1] - h[1, 0], h[0, 0] + h[1, 1])
                c, z = np.cos(g), np.sin(g)
                R = np.array([[c, 0, -z], [0, 1, 0], [z, 0, c]])
            else:
                u, w, v = np.linalg.svd(xc.T @ yc)
                e = np.diag([1, 1, np.sign(np.linalg.det(v.T @ u.T))])
                R = v.T @ e @ u.T
                if scale is None:
                    s = float(np.clip((w * np.diag(e)).sum() / (xc ** 2).sum(), .6 * s, 1.5 * s))
            t = y.mean(0) - s * (R @ x.mean(0))
        p = s * a @ R.T + t
        e = closest(p, b)[0].mean() + closest(b, p)[0].mean()
        if best is None or e < best[0]:
            best = (e, R, s, t)
    return best


def turn(g):
    return np.array([[np.cos(g), 0, -np.sin(g)], [0, 1, 0], [np.sin(g), 0, np.cos(g)]])


def turns(upright):
    if upright:
        return [turn(g) for g in np.arange(0, 2 * np.pi, np.pi / 8)]
    out = []
    for perm in itertools.permutations(range(3)):
        for sign in itertools.product((1, -1), repeat=3):
            R = np.zeros((3, 3))
            for i, (p, s) in enumerate(zip(perm, sign)):
                R[i, p] = s
            if np.linalg.det(R) > 0:
                out.append(R)
    return out + [turn(.8) @ R for R in out]


def same(cache, one, other, parts):
    """Rotation and shift from one original to the copy of it inside another: the same faces with the same pictures."""
    key = lambda uv, t: (t, tuple(np.round(np.ravel(uv), 4).tolist()))
    faces = {}
    for q, uv, _, t in cache.model(one)[1]:
        faces.setdefault(key(uv, t), []).append(q)
    pairs = [(np.array(faces[key(uv, t)], float), np.array(q, float)) for q, uv, p, t in cache.model(other)[1]
             if p in parts and key(uv, t) in faces]
    if len(pairs) < 3:
        raise ValueError(f'{other} holds no copy of {one}: {len(pairs)} faces')

    def rigid(x, y):
        u, _, v = np.linalg.svd((x - x.mean(0)).T @ (y - y.mean(0)))
        R = v.T @ np.diag([1, 1, np.sign(np.linalg.det(v.T @ u.T))]) @ u.T
        return R, y.mean(0) - R @ x.mean(0)

    def matched(R, t):  # a picture can be used twice, as on both sides of a card: take the closer face
        a, b = [], []
        for options, q in pairs:
            a.append(options[np.linalg.norm(options @ R.T + t - q, axis=2).sum(1).argmin()])
            b.append(q)
        a, b = np.concatenate(a), np.concatenate(b)
        return a, b, np.linalg.norm(a @ R.T + t - b, axis=1)

    best = min((rigid(x, y) for options, y in sorted(pairs, key=lambda k: -np.ptp(k[1], axis=0).sum())[:8] for x in options),
               key=lambda m: np.median(matched(*m)[2]))
    for _ in range(4):
        a, b, far = matched(*best)
        keep = far <= max(np.median(far) * 3, 4)
        best = rigid(a[keep], b[keep])
    (R, t), far = best, matched(*best)[2]
    return R, t, np.median(far)


def torn(V, N, UV, P, F, T, height, rough):
    """Burst open: small triangles, those above a ragged line are gone, and the inside shows."""
    tri = [(V[f], N[f], UV[f], P[f], t) for f, t in zip(np.array(F), T)]
    for _ in range(4):
        more = []
        for v, n, u, p, t in tri:
            half = [np.concatenate([x, (x + x[[1, 2, 0]]) / 2]) for x in (v, n, u, p)]
            more += [tuple(x[list(k)] for x in half) + (t,) for k in ((0, 3, 5), (3, 1, 4), (5, 4, 2), (3, 4, 5))]
        tri = more
    g = lambda a: height + rough * (np.sin(3 * a) * .4 + np.sin(7 * a + 1) * .5 + np.sin(17 * a + 2) * .45 + np.sin(31 * a) * .3)
    out = []
    for v, n, u, p, t in tri:
        top = g(np.arctan2(v[:, 0], v[:, 2]))
        if abs(n[:, 1]).mean() > .8 and v[:, 1].mean() > 0 or (v[:, 1] >= top).all():
            continue
        v = v.copy()
        v[:, 1] = np.minimum(v[:, 1], top)
        out.append((v, n, u, p, t))
    tri = out
    inside = [(v[::-1] * (.985, 1, .985), -n[::-1], u[::-1], p[::-1], t) for v, n, u, p, t in tri]
    tri += inside
    V, N, UV, P = (np.concatenate([x[i] for x in tri]) for i in range(4))
    return V, N, UV, P, np.arange(len(V)).reshape(-1, 3), [x[4] for x in tri]


def build(name, cache, disc, picture, pack):
    m = MACHINES[name]
    joints, faces = cache.model(m['assets'][0])
    for a in m['assets'][1:]:
        if np.abs(cache.model(a)[0] - joints).max() > 3:
            raise ValueError(f'asset {a} has other joints than {m["assets"][0]}')
    joints, faces = cache.model(m['assets'][0])
    if m['way'] == 'hide':  # a clear speck in its place: only bodies of glass may stand for see-through originals
        clear = np.zeros((4, 4, 4), np.uint8).view(hd_weapons.KINDS[8])
        V = joints[0] + np.array([[0, 0, 0], [.1, 0, 0], [0, .1, 0]])
        P = np.eye(len(joints))[[0, 0, 0]]
        chunk = pack(m['assets'][0], joints, V, np.tile([0., 0, 1], (3, 1)), np.zeros((3, 2)), P, [[0, 1, 2]], [0], [clear])
        print(f'{name:20} hidden')
        return chunk, (V[None], np.zeros((1, 3, 2)), np.tile([0., 0, 1], (1, 3, 1)), [clear], faces, m['assets'][0])
    if m['way'] == 'spill':  # of a piece of ground with blood on it only the blood, with soft edges: it lies on Twin Snakes' ground
        V, N, UV, P, F, T, slots, pictures = [], [], [], [], [], [], {}, []
        for t in dict.fromkeys(face[3] for face in faces):
            slots[t] = len(pictures)
            a = cache.image(m['assets'][0], t)
            if not m.get('whole'):
                a = a[..., :3].astype(float).repeat(4, 0).repeat(4, 1)
                for axis in (0, 1):
                    a = sum(np.roll(a, k, axis) * w for k, w in ((-2, .15), (-1, .2), (0, .3), (1, .2), (2, .15)))
                red = np.clip((a[..., 0] / np.maximum(a[..., 1:].max(-1), 1) - 1.08) * 6, 0, 1)
                a = np.dstack([a, red * 235]).astype(np.uint8).view(hd_weapons.KINDS[8])
            pictures.append(a)
        for q, uv, p, t in faces:
            first = len(V)
            V += [np.add(c, (0, m['above'], 0)) for c in q]
            N += [np.array([0., 1, 0])] * 4
            UV += [(u, 1 - v) if m.get('flip') else (u, v) for u, v in uv]
            P += [np.eye(len(joints))[p]] * 4
            F += [[first, first + 2, first + 1], [first, first + 3, first + 2]]
            T += [slots[t]] * 2
        V, N, UV, P = (np.array(x, float) for x in (V, N, UV, P))
        chunk = pack(m['assets'][0], joints, V, N, UV, P, F, T, pictures)
        print(f'{name:20} {len(F)} triangles, {"as they are" if m.get("whole") else "only what is red"}, {m["above"]} higher; covered {np.mean([(a[..., 3] > 60).mean() for a in pictures]):.2f}')
        return chunk, (V[np.array(F)], UV[np.array(F)], N[np.array(F)], [pictures[t] for t in T], faces, m['assets'][0])
    box = {}
    for q, _, p, _ in faces:
        q = np.array(q)
        lo, hi = box.get(p, (q.min(0), q.max(0)))
        box[p] = (np.minimum(lo, q.min(0)), np.maximum(hi, q.max(0)))
    tris = lambda parts: np.array([t for q, _, p, _ in faces if parts is None or p in parts for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3]))])
    out = [[], [], [], [], [], []]
    images, note, files = {}, [], {}
    for i, (group, ident, *own) in enumerate(m['pieces']):
        whole, m = m, {**m, **(own[0] if own else {})}
        files = files if group in files else {group: disc.group(group)}
        model = tts_model.Model(files[group][ident])
        for t, v in tts_model.textures(files[group][0x13000000 | model.archive]).items():
            images.setdefault(t, v)
        V, N, UV, B, F, T = gather(model, m.get('drop'), m.get('without', ()))
        if 'asleep' in m:  # unconscious, but Twin Snakes' sculpture has its eyes open
            film, head = m['asleep']
            V, said = hd_face.asleep(V, UV, F, T, tts_model.Model(disc.group(film)[head]))
            note.append(said)
        if 'repeats' in m:
            V, N, UV, B, F = unwrapped(V, N, UV, B, F, m['repeats'])
        if 'only' in m:
            here = m['only'](V[F].mean(1))
            F, T = F[here], [a for a, k in zip(T, here) if k]
        if 'inside' in m:  # without the outer skin: everything that faces away from the long axis, far from it
            (x, y), far = m['inside']
            t = V[F]
            n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
            d = t.mean(1)[:, :2] - (x, y)
            size = np.linalg.norm(d, axis=1)
            skin = ((n[:, :2] * d).sum(1) > .2 * np.linalg.norm(n, axis=1) * size) & (size > far)
            F, T = F[~skin], [a for a, k in zip(T, skin) if not k]
        P = np.zeros((len(V), len(joints)))
        part = np.array([m.get('parts', {}).get(b[0], m.get('part', -1)) for b in B])
        if m.get('mirror'):  # she lies on her other side
            V, N, F = V * (1, 1, -1), N * (1, 1, -1), np.array([f[::-1] for f in F])
        if m.get('reverse'):
            V, N = V * (-1, 1, -1), N * (-1, 1, -1)
        if m['way'] == 'move':
            s = np.broadcast_to(np.array(m['scale'], float), 3)
            V, N = V * s + m['shift'], N / s
            if 'floor' in m:  # its lower box would show below REX's head
                V[:, 1] = np.maximum(V[:, 1], m['floor'])
            if 'touch' in m:
                m['touch'](V)
            # The camera at the tip runs on a rail round the nose: here it stands in the middle, the original's begins aside. It goes with
            # the first arm of the original's three, which turns about the rail's middle: the camera stays on this nose and square to it.
            # With the original's own camera part it stood up to 60 units before this rounder nose and 29 degrees askew (owner, 2026-12-28).
            if 'rail' in m:
                p, middle, angle = m['rail']
                tip = (np.abs(V[F][..., :2]) < 56).all((1, 2)) & (V[F][..., 2] > 2227).all(1)
                k, g = np.unique(F[tip]), np.radians(angle)
                turned = np.array([[np.cos(g), 0, np.sin(g)], [0, 1, 0], [-np.sin(g), 0, np.cos(g)]])
                V[k], N[k], part[k] = (V[k] - middle) @ turned.T + middle, N[k] @ turned.T, p
                note.append(f'camera of {tip.sum()} triangles on part {p}')
            if 'head' in m:  # it turns: everything above the neck, whatever mesh it is in
                part[(V[:, 1] > -335) & (np.abs(V[:, 0]) < 145) & (V[:, 2] < 2345)] = m['head']
        elif m['way'] == 'boxes':
            for p in sorted(set(part) - {-1}):
                k = part == p
                a, b = (V[k].min(0), V[k].max(0)), box[p]
                r = (b[1] - b[0]) / np.maximum(a[1] - a[0], 1)
                s = np.clip(np.exp(np.log(r).mean()), .75, m.get('limit', 1.4))
                s = np.clip(r, s * .88, s * 1.14)  # nearly even: parts keep their shape
                V[k] = (V[k] - (a[0] + a[1]) / 2) * s + (b[0] + b[1]) / 2
                N[k] /= s
                note.append(f'{p}:' + '/'.join(f'{x:.2f}' for x in s))
        elif m['way'] == 'bones':
            J = np.array([b['world'] for b in model.bones], float)
            out_v, out_n = np.zeros_like(V), np.zeros_like(N)
            carry = {}
            for b, (p, a0, a1, o0, o1) in m['bones'].items():
                s = m.get('stretch', {}).get(a0, m['scale'])
                g = np.radians(m.get('tilt', {}).get(a0, 0))
                A = s * np.array([[1, 0, 0], [0, np.cos(g), -np.sin(g)], [0, np.sin(g), np.cos(g)]])
                if a1 is not None:
                    d, e = J[a1] - J[a0], joints[o1] - joints[o0]
                    A += np.outer(e - s * d, d) / (d @ d)
                carry[b] = (p, A, joints[o0] - A @ J[a0] + (0, m.get('lift', 0) if (a0, a1) == (0, 3) else 0, 0), np.linalg.inv(A).T)
            for i_v, (_, own, w) in enumerate(B):
                for b, x in w:
                    if b not in carry:  # finger bones of the left hand; helper bones follow their mesh
                        b = 10 if max(b, own) >= 70 else max(own, 0)
                        b = b if b in carry else min(carry)
                    p, A, t, G = carry[b]
                    out_v[i_v] += x * (A @ V[i_v] + t)
                    out_n[i_v] += x * (G @ N[i_v])
                    P[i_v, p] += x
            V, N, part = out_v, out_n, None
        else:
            up = m['way'] == 'yaw'
            where = m['onto'][i] if 'onto' in m else None
            size = m.get('scale')
            size = size[i] if isinstance(size, tuple) else size
            target = tris(where)
            step = np.ptp(target.reshape(-1, 3), 0).max() / 40
            a, b = samples(V[F], step), samples(target, step)
            e, R, s, t = register(a, b, turns(up), up, size)
            if m.get('turn'):  # the closest pose had head and feet mixed up: go on from there
                e, R, s, t = register(a, b, [turn(np.radians(m['turn'])) @ R], up, size, m.get('still'))
            V, N = s * V @ R.T + t, N @ R.T
            if up:
                V[:, 1] += target[..., 1].min() - V[:, 1].min()
            if 'settle' in m:  # flatter on the floor and a little aside: a film camera stands right beside her
                flat, aside = m['settle']
                low = V[:, 1].min()
                V, N = (V - (0, low, 0)) * (1, flat, 1) + (0, low, aside), N / (1, flat, 1)
                N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-6)
            note.append(f'distance {e / 2:.0f} scale {s:.2f}')
            part = np.full(len(V), where[0] if where else 0)
        if part is not None:
            P[np.arange(len(V)), np.maximum(part, 0)] = 1
            F_ok = [k for k, f in enumerate(F) if (part[f] >= 0).all()]
            F, T = F[F_ok], [T[k] for k in F_ok]
        if 'like' in m:  # laid out like another original, of which this one holds a copy
            R, t, far = same(cache, *m['like'][:1], m['assets'][0], m['like'][1])
            V, N = V @ R.T + t, N @ R.T
            P[:] = 0
            P[:, m['like'][1][0]] = 1
            note.append(f'copy {far:.0f}')
        if 'lay' in m:  # Twin Snakes hangs it down from the knot, the original lays it backwards
            top = V[:, 1].max()
            V = np.stack([V[:, 1] - top, -80 + V[:, 0] - V[:, 0].mean(), m['lay'] + V[:, 2] - V[:, 2].mean()], 1)
            N = np.stack([N[:, 1], N[:, 0], N[:, 2]], 1)
            F = [f[::-1] for f in F]
        if 'strand' in m:  # a ribbon along x: every corner between the two nearest joints of its half
            P[:] = 0
            along = joints[list(m['strand'])][:, 0]
            for k, x in enumerate(V[:, 0]):
                w = np.maximum(1 - np.abs(along - x) / 90, 0)
                w = w / w.sum() if w.sum() > 0 else np.eye(len(along))[np.abs(along - x).argmin()]
                P[k, list(m['strand'])] = w
        if 'torn' in m:
            V, N, UV, P, F, T = torn(V, N, UV, P, F, T, *m['torn'])
        N = N / np.maximum(np.linalg.norm(N, axis=1), 1e-6)[:, None]
        first = sum(len(x) for x in out[0])
        for o, x in zip(out[:4], (V, N, UV, P)):
            o.append(x)
        out[4] += [[first + k for k in f] for f in F]
        out[5] += T
        m = whole
    V, N, UV, P = (np.concatenate(x) for x in out[:4])
    F, T = out[4], out[5]
    ids = sorted(set(T))
    pictures = [picture(t, images) for t in ids]
    if 'dark_glass' in m:
        for i, a in enumerate(pictures):
            if isinstance(a, hd_weapons.KINDS[8]):
                clear = 1 - a[..., 3:].astype(float) / 255
                rgb = a[..., :3].mean(-1, keepdims=True) * (1 - clear) + clear * np.array(m['dark_glass'])
                pictures[i] = np.dstack([rgb, np.full(a.shape[:2], 255)]).astype(np.uint8).view(np.ndarray)
    if 'gain' in m:  # Twin Snakes has it dark blue, the original is steel grey
        for a in pictures:
            rgb = a[..., :3].astype(float)
            a[..., :3] = np.clip((rgb * .4 + rgb.mean(-1, keepdims=True) * .6) * m['gain'], 0, 255)
    if 'tint' in m:
        for (t, _), a in zip(ids, pictures):
            if t != TYRE:
                a[..., :3] = np.clip(a[..., :3] * np.array(m['tint']), 0, 255)
    T = [ids.index(t) for t in T]
    if 'light' in m:  # the original's pattern; the program moves it across the hull (u), 2048 units for one repeat
        a = cache.image(m['assets'][0], m['light']).astype(float)
        bright = (a[..., :3] @ (.2126, .7152, .0722) / 255)[..., None] ** 1.35
        rgb = np.clip(a[..., :3] * 1.65 + bright * (18, 32, 40), 0, 255)  # as the program draws the original skin
        # The pane pipeline shows colour * cover: the light is the cover, its hue the colour.
        most = np.maximum(rgb.max(-1, keepdims=True), 1)
        cover = np.clip((most - 40) * .5, 1, 95)  # the dark ground of the pattern stays clear
        pictures = [np.dstack([rgb / most * 255, cover]).astype(np.uint8).view(hd_weapons.KINDS[64])]
        T = [0] * len(T)
        UV = np.stack([V[:, 0] / 2048 + .5, V[:, 2] / 2048], 1)
    if 'blades' in m:
        # A rotor blade is a strip 4 pixels wide in a picture with white next to it. From afar the smaller copies of
        # that picture mix both and the blades flash white, so they get a plain picture of their own colour.
        own = P.argmax(1)
        long = [k for k, f in enumerate(F) if own[f[0]] in m['blades'] and np.ptp(V[f], 0).max() > 1000]
        at = [(pictures[T[k]], UV[F[k]].mean(0) % 1) for k in long]
        tone = np.median([a[int(v * len(a)), int(u * a.shape[1])] for a, (u, v) in at], 0).astype(np.uint8)
        for k in long:
            T[k] = len(pictures)
        pictures.append(np.tile(tone, (4, 4, 1)))
        note.append(f'{len(long)} blade triangles in {tone[:3].tolist()}')
    if m.get('keep') or m.get('keep_pictures'):
        slots, more = {}, [[], [], [], []]
        for q, uv, p, t in faces:
            if p not in m.get('keep', ()) and t not in m.get('keep_pictures', ()):
                continue
            if t not in slots:
                slots[t] = len(pictures)
                pictures.append(cache.image(m['assets'][0], t).copy())
                if t in FLOOR_SHADOWS:
                    pictures[-1] = floor_shadow(pictures[-1], FLOOR_SHADOWS[t])
            n = np.cross(np.subtract(q[2], q[0]), np.subtract(q[1], q[0]))
            first = len(V) + len(more[0])
            for c, u in zip(q, uv):
                more[0].append(np.add(c, (0, 4, 0)) if t in FLOOR_SHADOWS else c); more[1].append(n); more[2].append(u); more[3].append(np.eye(len(joints))[p])
            F += [[first, first + 2, first + 1], [first, first + 3, first + 2]]
            T += [slots[t]] * 2
        V, N, UV, P = (np.concatenate([a, np.array(b)]) for a, b in zip((V, N, UV, P), more))
    used = np.zeros(len(V), bool)
    used[np.array(F)] = True
    where = np.cumsum(used) - 1
    V, N, UV, P, F = V[used], N[used], UV[used], P[used], [[int(where[i]) for i in f] for f in F]
    chunk = pack(m['assets'][0], joints, V, N, UV, P, F, T, pictures, m.get('first', False) or name in DRAWN_FIRST, 'inside' in m or name in ONE_SIDED)
    print(f'{name:20} {m["assets"]}: {len(F)} triangles, {m["way"]} ' + ' '.join(note), flush=True)
    return chunk, (V[np.array(F)], UV[np.array(F)], N[np.array(F)], [pictures[t] for t in T], faces, m['assets'][0])
