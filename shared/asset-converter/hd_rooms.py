"""Rooms of The Twin Snakes in the light of the original, for the HD file of rooms.

    python3 hd_rooms.py make <mgsone-recomp/scripts> <cache folder> <Twin Snakes images, "|" between> <folder of states> <work folder> [stage ...]
    python3 hd_rooms.py join <work folder> <rooms.mgshd>

Needs numpy; run it in WSL. The states lie in <folder>/rs_<stage>/states/quick_slot_0.ps1s, one in each stage (tests/room_states.sh).
The output holds game data: keep it on the owner's machines.

Twin Snakes built its rooms on the original's plan: same scale, and the same coordinates or moved as a whole. Its pictures are
bright and lit while the game runs; the original has its mood in dark pictures and in the light of each corner, which the game
works out when it loads a stage. That light is read from the memory of a saved state, so it is the console's own. Around every
new corner the mean colour of the original's surfaces and that of the new pictures are compared; the new light is what turns
one into the other. Bright signs on dark walls stay bright signs: only the region counts, not the single picture.

A room of the original is made of several models. Each new triangle goes to the one it lies nearest to, so that whatever the
game shows or leaves out, the new surfaces follow.
"""
import ctypes
import hashlib
import json
import multiprocessing
import os
import pickle
import struct
import subprocess
import sys
import tempfile
import traceback
from pathlib import Path

os.environ.setdefault('OPENBLAS_NUM_THREADS', '2')
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hd_cast
import hd_machines
import tts_extract
import tts_model

ROOM = 128  # texture flag: the vertex holds a colour in place of a normal
SHARED = 256  # texture flag: the picture is stored once for all stages
FLAT = 512  # texture flag: see-through and lying on a surface (paint, snow), not standing free (a pane)
# stage: (Twin Snakes group, how far it is moved), ...; the largest model of a group is its room, what else fits the original comes along.
#   deep: below this height it is under water, so much light is left there. zones: models which the state does not show.
#   drop: things which the original has as models of their own. dead: pictures of the original which stay with all their surfaces, and those of which only the blood does.
#   gap: as GAP, for a room with gaps in its walls.
CORRIDOR = ((0x3554, 0x3556, 0xEA0D, 0x3555, 0x350E, 0x3553, 0xA0B7, 0xA0B6, 0xEA0E, 0xEA0F, 0x51B8, 0xCE89, 0x4671, 0x372C, 0x372B, 0x51B6, 0x51B7,
             0x4672, 0xCCB6, 0xCCB8, 0xCCB7, 0xCCB5, 0x4673, 0x5E91, 0xA0B5, 0xD982, 0xE498, 0xE499),
            (0x36EC, 0x36EA, 0x76FA, 0x00EB, 0x423A, 0x423D))  # the soldiers whom Gray Fox met are part of the room
# The DARPA chief's body in the cell is part of the room as well.
CHIEF = ((0xF089, 0x8FCB, 0x8FCC, 0x759E, 0x832E, 0xCC1A, 0xCE74, 0xCC1B, 0xF08B, 0xCE73, 0x832C, 0xCE71, 0xCC1E, 0xCE72, 0xF08A, 0xF08C, 0xCDF0, 0xF088, 0x3FCF,
          0xCC1C, 0x3478, 0xCE2C, 0xF3AC, 0x832D, 0x3FCE, 0xF3AD, 0xCC1D, 0xF3AE), ())
# What stands before a film's camera and is not in the original: corners of boxes. There the original's own surfaces stay.
STALLS = [((7200, -10, -20520), (9540, 3950, -15400))]  # the ladies' room has other cubicles, one between the camera and Meryl
# The cells: a rod holds the bed, a hand's breadth before the camera which looks at Meryl; a black seat lies on the toilet, in which another camera
# stands, and comes through the white rim. The original has neither.
CELLS = dict(rods=(0x6CAC4F,), less=(0x2E568A,))
# The pillar beside the door where Wolf catches Snake: wider, and a wall before the last camera. Pulled to the original's line.
PILLAR = (((6500, -30100, -27500), (10200, -26400, -22500)), [((-285, 0, 0), ((8500, 0), (8784, 1))), ((0, 0, -282), ((-10000, 1), (30000, 1)), ((-40000, 1), (0, 1)), ((-23976, 0), (-23694, 1)))], True)
# The fallen mast on the roof: its foot stands on a block as high as a man, right before the camera when the helicopter comes. The original's stands on the floor.
MAST = (((300, -20, 16400), (2100, 3950, 18100)), [((0, -800, 0), ((-1e5, 1), (1e5, 1)), ((0, 0), (900, 1), (930, 1), (3800, 0)))])
SNOW = [((9900, -700, -4600), (18100, 100, 1000)), ((-10950, 300, -21100), (-8900, 2700, -20000))]  # the end: a hole in the snow before the camera, and the tank beside the pipes
TOWER = [((-3050, 950, 5450), (-1950, 4050, 6550))]  # the tower of beams over Baker
CABINET = [((5440, 740, -2770), (5885, 1510, -2150))]  # right under the camera when Otacon hears music
PIPES = [((2200, 1400, 1650), (2390, 1560, 10350)), ((2100, 1160, 1400), (2250, 1310, 10420))]  # before Ocelot at the end of Baker's film
# The walkway of tower A: the railings of Twin Snakes are a third higher and stand before Snake and the helicopter; boxes hang in the air.
RAILS = ((2690, 240, 13030), (7520, 1265, 13115))
FLOATING = [((2600, 1280, 15090), (3390, 2000, 16390)), ((380, 3680, 17260), (1110, 4400, 17990)), ((-6125, 6390, 11260), (-5395, 7110, 11990)), ((-6110, 6390, -1990), (-5385, 7110, -1260)),
            ((380, 6390, 11260), (1110, 7110, 11990)), ((390, 3680, -7990), (1120, 4395, -7260)), ((390, 6390, -1990), (1120, 7110, -1260)),
            ((-6140, 3990, 20370), (-2730, 4260, 27150))]  # the last: the edge of the hut's roof, before the helicopter
# The balcony before REX: closed panels there, open bars in the original, and a film shows Liquid through them. The original's stand there.
BALCONY = [((-7560, -5, 4450), (2160, 1060, 4640)), ((-9100, -5, 4450), (-7400, 1060, 6100))]
# The grating on which Snake lies in the duct over the tank hangar: a close mesh there, nearly black; the original's is open and lit from below.
# The tank hangar: the top of the wall between walkway and office, and a beam over the office, reach up to the game's camera; the original has
# nothing there. And a camera stands below the corner of the walkway.
EDGE = [((12400, 6880, -5600), (13650, 7750, 700)), ((12400, 6880, -4850), (21100, 7750, -3350))]
LEDGE = [((-14300, -1300, 12990), (14300, 700, 32500)), ((-14300, -700, 400), (-13500, 700, 23000)), ((13500, -700, 400), (14300, 700, 23000))]  # round the hangar outside, a lit band in the dark
OUTSIDE = [((-14400, -700, 300), (-11650, 900, 23000)), ((11650, -700, 300), (14400, 900, 23000)), ((-14400, -700, 12900), (14400, 900, 23000))]  # s02b and s02d: the original ends at its walls
CORNER = [((7400, 2500, 1600), (10600, 3900, 6300))]
GRATING = [((9900, 7480, 8720), (10640, 7530, 9500))]
# The tower wall Snake climbs down: Twin Snakes has frames with struts and hoses standing out of it, he would pass through them. The original's wall is bare.
SCAFFOLD = [((6240, -12800, -13160), (6248, -12420, -12780)), ((30, -12700, -15714), (6256, -12516, -12862)),
            ((404, -12616, -12908), (3160, -12216, -12612)), ((-1554, -12260, -18656), (3202, -12152, -12546)),
            ((6240, -9124, -13160), (6248, -8744, -12780)), ((30, -9028, -15714), (6256, -8844, -12862)),
            ((404, -8944, -12908), (3160, -8544, -12612)), ((-1554, -8588, -18656), (3202, -8480, -12546)),
            ((-7718, -2838, -13156), (-7708, -2456, -12776)), ((-7748, -2734, -15714), (-1522, -2552, -12862)),
            ((-4780, -2612, -12944), (-2568, -1660, -12572)), ((6240, -2300, -13160), (6248, -1918, -12780)),
            ((-1052, -2200, -17144), (6256, -2018, -12862)), ((-366, -2112, -12908), (4882, -1658, -12576)),
            ((-4816, -1696, -18654), (4924, -1582, -12546)), ((6240, 4996, -13160), (6248, 5378, -12778)),
            ((2936, 5100, -15714), (6312, 5280, -12862)), ((3376, 5190, -12924), (5788, 5670, -12514)), ((2732, 5610, -18656), (6096, 5718, -12456)),
            ((-7718, 11514, -13156), (-7708, 11896, -12776)), ((-7748, 11616, -15714), (-4100, 11796, -12862)),
            ((-6356, 11720, -12920), (-4494, 12536, -12594)), ((6240, 12012, -13044), (6248, 12394, -12664)),
            ((-1052, 12116, -17030), (6256, 12296, -12748)), ((-692, 12224, -12804), (5284, 12540, -12602)),
            ((-6380, 12504, -18654), (5304, 12618, -12546)), ((-7784, 20656, -15600), (-2088, 20836, -12748)),
            ((-6622, 20792, -12784), (-2848, 21108, -12582)), ((-7696, 21080, -18654), (-1688, 21188, -12544))]
# REX's wreck before the last films: longer at two ends than the original's. A film's camera begins inside the one, the other hides Meryl
# who climbs down and the two of them seen from above. The ends are pulled to the original's line: pieces wholly in the box; then shifts, each
# with its weight along x, y and z.
REX_LEG = ((3300, 0), (4300, 1), (8600, 1), (9400, 0))
REX_BACK = (((-7100, -100, -11000), (8700, 14500, 7000)),
            [((600, 0, 0), ((-800, 1), (800, 0)), ((6800, 0), (8000, 1)), ((0, 0), (2632, 1))),
             ((0, 0, -1250), ((1000, 1), (1900, 0)), ((6800, 0), (8000, 1)), ((0, 0), (2632, 1))),
             ((900, 0, 0), ((-5700, 1), (-2700, 0)), REX_LEG, ((-7000, 1), (7000, 1))),
             ((0, 0, -700), ((-4600, 1), (-2600, 0)), REX_LEG, ((-4400, 0), (-1500, 1), (0, 1), (1500, 0)))])
# REX's railgun stands there twice: with the room, where the original has it, and with the wreck beside it, twice as thick. The film which looks
# at Liquid from behind it saw nothing else. A corner of the one that goes, with all that hangs together with it.
REX_GUN = ((-7240, 3096, 3604),)
# The one which stays is two bare rails: its sides were the other's. The original's sides close it: a place on its line, the way along it, how
# far around, from where to where.
REX_RAILS = ((-5772, 1981, 2916), (.311, .761, -.569), 1500, -2600, 9500)
LANDING = [((-5800, -5, -1080), (-3500, 1060, -960))]  # the railing right before the camera when the game begins; the original has none
PANEL = [((-3560, -1010, -1100), (-3490, 5, 5))]  # and the one at the edge of the landing where Snake takes off his fins
WORN = {0xC70A2E}  # the frame of the dock's forklift, 32 dots wide: close up its worn edges looked torn (owner, 2026-12-28)
PUDDLES = {0x169D84}  # their pictures hold concrete of their own around the water, another grey than the floor's, and there is no floor below: a square lay there
POOL = 374  # walls and floor under the water: the game waves its corners, and it went up and down through the new pool, which stood still
# The furnace: Twin Snakes has a wall across the way beside the melt. In the original one walks there, and its camera stood behind the wall.
BEHIND = [((3860, -10, -12060), (5600, 3990, -11690))]
BLOCK = [((3400, 0, -12600), (5600, 3100, -10000))]
GATE = [((-6450, -5, -1850), (5600, 4050, -1360))]  # the escape garage: a sliding gate, the original's floor is open there
# The dock's lift is the original's, 3000 deep and flush with the original's back wall. Twin Snakes' shaft is some 250 shallower: its
# rails and two beams on the back wall stood inside the cage as it came down (owner, 2026-12-28).
LIFT = [((-1100, -1600, -30300), (3100, 19700, -30200)), ((-1100, 8700, -30850), (3100, 9100, -30250)), ((-700, 12500, -30700), (2700, 12950, -30400))]
# A guard looks down the aisle to the lift, and the film's camera glides along the railing of the pool, over a thick beam and into the gap
# which the original has in the middle. Twin Snakes' railing runs on without one, and of its front the rule for what stands before a camera
# had left only the thin upper face: a line across the whole picture (owner, 2026-12-28). The gap is cut, the rest stays whole.
RAILING = [((-3700, 380, -7700), (3700, 1050, -6000))]
QUAY = [((-687, 20, -7640), (1500, 1040, -7510))]
# Where the dock's old and new surfaces shared a place and flickered: the crate on Twin Snakes' higher one (1000, not 875), the wall beside the
# landing 3 before the new one, a ledge under the vault 1 before a new beam. From, to, which way (x, y, z), where it goes.
MEETING = [((-1505, 870, -10005), (-495, 880, -8995), 1, 1000), ((-9002, -1510, -5), (-8998, 4260, 2130), 0, -9012), ((-6010, 4240, -21502), (8010, 5010, -21497), 2, -21512)]
# Puddles with a mirrored world below them: the original's floor has holes there, and under it hang a mirrored lamp with its glow, walls and the
# front of the lift. Our floor went on below Twin Snakes' puddles and hid all that (owner, 2026-12-28: "opaque").
SHINES = [((-800, -50, -25200), (2700, 50, -22800)), ((5450, -50, -20100), (7850, 50, -16500))]
# By the lift door the original's containers are 1750 high, Twin Snakes has wooden crates of 1000 there: the old lid and the side at the aisle
# hung in the air above them (owner, 2026-12-28, "floating box").
OLD_BOX = [((-4600, 1700, -21600), (5600, 1800, -19990)), ((-520, 300, -21600), (-480, 1760, -19990))]
# The dock's crane is Twin Snakes' box beam with its trolleys. The original's lattice beam, kept with the vault, stood around it, and between
# its struts one saw the box as flat grey panels (owner, 2026-12-28).
CRANE = [((-9100, 3480, -5050), (8490, 4300, -4200))]
VAULT = [((-12000, 3600, -30000), (12000, 9000, 1000))]  # the dock's stone vault: Twin Snakes has none, one looked into the dark
# Things made for hd_machines.py which are part of a room: their body, and where nothing of the original stays.
WRECKS = [('jeep wrecks', ((3250, 25, -7990), (5420, 1450, -4800))), ('', ((8300, 25, -6300), (10250, 1300, -3000)))]
# The mirror of the commander's room: Twin Snakes' reflects the room and is only a hole in its frame here, the original's is a picture of
# broken glass. Where the original's stands; the opening it goes to; which part of its picture is the glass, without the painted frame.
MIRROR = [(((5800, 1250, -2050), (5900, 3050, -950)), ((5900, 5900), (1405, 2895), (-1920, -1080)), ((.104, .896), (.0625, .9375)))]
MOUND = [((7440, 1500, -16060), (8560, 1660, -14940))]  # snow round a tree, right under the camera when Wolf tells where she was born
# A door which stands further along the same wall there: the two stretches of wall change places. Across from, to; along from, middle, to.
LAB = [(0, 5240, 5660, 2, 5850, 6850, 9150)]
STAGES = {
    # The dock's pool: below the quay Twin Snakes has no walls, only painted mirror images of the dock for its own water. Seen from under
    # water they stood where the original has its lit wall, and its lamps were dark (owner, 2026-12-28). Below the quay both stages of the
    # dock are the original's: the pool which the game waves, with its lamps, under the original's water.
    's00a': dict(of=[('area01a', (0, 0, 0))], state='dock', dry=-30, away=LANDING, whole_away=PANEL + LIFT, own=VAULT, fresh=CRANE + OLD_BOX, shifted=MEETING, shines=SHINES),
    's01a': dict(of=[('area02a', (0, 0, 0))], reach=5000),
    's02a': dict(of=[('area04a', (0, 0, 0))], away=EDGE, through=CORNER, beyond=LEDGE),
    's02b': dict(of=[('area04a', (0, 0, 0))], away=GRATING + EDGE, own=GRATING, through=CORNER, beyond=LEDGE, whole_away=OUTSIDE),
    's02c': dict(of=[('area07a', (0, 0, 0))], away=EDGE, through=CORNER, beyond=LEDGE),
    's02d': dict(of=[('area07a', (0, 0, 0))], away=EDGE, through=CORNER, beyond=LEDGE, whole_away=OUTSIDE),
    's02e': dict(of=[('area07a', (0, 0, 0))], away=EDGE, through=CORNER, beyond=LEDGE),
    's03a': dict(of=[('area05a', (0, 0, 0))], **CELLS),
    's03b': dict(of=[('area16a', (6550, 0, 0))]),
    's03c': dict(of=[('area16a', (6550, 0, 0))], dead=CHIEF),
    's03d': dict(of=[('area05a', (0, 0, 0))], **CELLS),
    's03e': dict(of=[('area05a', (0, 0, 0))], **CELLS),
    's04a': dict(of=[('area06a', (0, 0, 0))]),
    's04b': dict(of=[('area06b', (0, 0, 0))], away=PIPES, fill=TOWER),
    's04br': dict(of=[('area06b', (0, 0, 0))], fill=TOWER),
    's04c': dict(of=[('area06c', (0, 0, 0))], fill=TOWER),
    's05a': dict(of=[('area08a', (0, -1000, 0))]),
    's06a': dict(of=[('area09a', (-6500, 0, -6200))]),
    's07a': dict(of=[('area10a', (0, 0, 0))], swap=LAB, away=STALLS),
    's07b': dict(of=[('area13a', (0, 0, 0))], panels=MIRROR),
    's07c': dict(of=[('area10a', (0, 0, 0))], swap=LAB, away=STALLS),
    's08a': dict(of=[('area11a', (0, 0, 0))]),
    's08b': dict(of=[('area12b', (0, 0, 0))], away=CABINET),
    's08br': dict(of=[('area12b', (0, 0, 0))], away=CABINET),
    's08c': dict(of=[('area12c', (2250, 0, -6000))], dead=CORRIDOR, gap=250),
    's08cr': dict(of=[('area12c', (2250, 0, -6000))], dead=CORRIDOR, gap=250),
    's09a': dict(of=[('area14a', (0, 0, 0))], zones=(9379, 9381, 9382, 9383, 9385, 9386), drop=(0x0AD6451B,), lids=True),
    's10a': dict(of=[('area15a', (0, -8100, -50))], bend=PILLAR, more={0x0A8B6257: (1500, -8100, -24600)}),
    's10ar': dict(of=[('area15a', (0, -8100, -50))], bend=PILLAR, more={0x0A8B6257: (1500, -8100, -24600)}),
    's11b': dict(of=[('2:area17b', (0, 0, 0))], rails=RAILS, away=FLOATING),
    's11d': dict(of=[('2:area17d', (-250, -9075, 0))], away=SCAFFOLD),
    's11g': dict(of=[('2:area17c', (0, 0, 0))], rails=RAILS, away=FLOATING, bend=MAST),
    # The roof: Twin Snakes has other holes in the floor. Hut, walls, pillars and rails stand in the same place; the floor is the
    # original's, with Twin Snakes' concrete and plates on it: number of the original's picture: (picture, size of one).
    # The boxes stay the original's: the hut's door is elsewhere in Twin Snakes, a duct is broken.
    's11h': dict(of=[], fixed=[('area19a', 0x0A8164AB, (0, 0, 0), None, None, [((-4400, -50, -8200), (-3600, 3990, -1300)), ((3200, 20, -1200), (6480, 1600, 2050))])], gap=260, floors=True,
                 skin={0x997A: (0xAF9CD4, 2450), 0x997C: (0xAF9CD4, 2450), 0x2F94: (0xAF9CD4, 2450), 0x6B69: (0xAF9CD4, 2450), 0x6B68: (0x54AB66, 1500)}),
    's11i': dict(of=[('2:area17e', (225, -9075, -225))], calm=.12),
    's12a': dict(of=[('area20a', (0, 17875, 0))], away=MOUND, wood=True),
    's12b': dict(of=[('area20a', (0, 17875, 0))], wood=True),
    's12c': dict(of=[('area20a', (0, 17875, 0))], wood=True),
    's13a': dict(of=[('2:area21a', (0, 0, 0))], away=BEHIND, through=BLOCK),
    's14e': dict(of=[('2:area22a', (0, 0, 0)), ('2:area22c', (0, 0, 0)), ('2:area22d', (0, 0, 0))]),
    's15a': dict(of=[('area23a', (0, 0, 0))]),
    's15b': dict(of=[('2:area23b', (0, 0, 0))]),
    's15c': dict(of=[('area23a', (0, 0, 0))]),
    's16a': dict(of=[('2:area24a', (0, 10500, -4325))]),
    's16b': dict(of=[('2:area24a', (0, 4500, -4325))]),
    's16c': dict(of=[('2:area24a', (0, 0, -4325))]),
    's16d': dict(of=[('2:area24b', (0, 0, -4325))]),
    's17a': dict(of=[('area25a', (500, 0, 0))], drop=(0x0A079B6F,)),
    's17ar': dict(of=[('area25a', (500, 0, 0))], drop=(0x0A079B6F,)),
    's18a': dict(of=[('area26a', (0, 0, 15000))], more={0x0A7211E9: (3600, 0, 50), 0x0A81684B: (0, 0, 15000)}, bend=REX_BACK, twice=REX_GUN, sides=REX_RAILS, fill=[((-100, 8800, -8900), (5400, 12600, -1800))]),
    's19a': dict(of=[('2:area27a', (0, 0, 0))], away=GATE),
    's20a': dict(of=[('2:demo51a', (0, 0, 0))], things=WRECKS, fill=SNOW),
    # The film of the arrival: its camera dives. The new pool, waving with the game's water, rose in black spikes before the lens.
    'd00a': dict(of=[('area01a', (0, 0, 0))], dry=-30, away=LANDING, whole_away=PANEL + LIFT, own=VAULT, fresh=CRANE + OLD_BOX, shifted=MEETING, shines=SHINES, opened=QUAY, stands=RAILING),
    'd01a': dict(of=[('area02a', (0, 0, 0))], reach=5000),
    'd03a': dict(of=[('area05a', (0, 0, 0))], **CELLS),
    'd16e': dict(of=[('2:area24a', (0, 0, -4325))], away=BALCONY, own=BALCONY),
    'd18a': dict(of=[('area26a', (0, 0, 15000))], more={0x0A7211E9: (3600, 0, 50), 0x0A81684B: (0, 0, 15000)}, bend=REX_BACK, twice=REX_GUN, sides=REX_RAILS, fill=[((-100, 8800, -8900), (5400, 12600, -1800))]),
    'ending': dict(of=[('2:demo51b', (4225, 0, -1325))]),
}
# Rooms made of pieces which repeat: stairs of storeys, a tunnel. (originals), (Twin Snakes group, model, shift, lowest, highest middle of a triangle), ...
# A stack of storeys in Twin Snakes is cut into the original's single ones; the rail of the last one goes on above it.
# Its flights have steps of the same height but 250 deep instead of 350: `fit` stretches them, so that feet stand on them.
# Sides of the tower: the outer wall there, the way which goes up along it, from the lowest edge to the highest one.
SIDES = {'z-': (2, -1, 0, -1), 'x+': (0, 1, 2, -1), 'z+': (2, 1, 0, 1), 'x-': (0, -1, 2, 1)}
FLIGHT = ((-4000, -2750, 750, 4000), (-4000, -2400, 2500, 4000))  # along the flight: corner, first step, last step, corner; there and here
ALL = tuple((side, -9999, 99999) for side in SIDES)


def on_side(p, side):
    """Of the points of one triangle: along the flight, whether it belongs to the stairs of this side (and not to the wall)."""
    axis, sign, way, up = SIDES[side]
    p = np.asarray(p, float) - [500 if axis == 0 or way == 0 else 0, 0, -500]  # the middle of the tower
    depth, along = p[:, axis] * sign, p[:, way] * up
    if depth.min() < 3850 or depth.max() > 6010:
        return along, False
    if depth.min() > 5700:  # flat on the wall: only what goes along with the steps
        line = np.interp(along, FLIGHT[0][1:3], (250, 4000))
        return along, any(np.abs(p[:, 1] - 4000 * k - line).max() < 700 for k in range(-1, 5))
    return along, True


def fitted(model, fit=(), only=None, without=None):
    """The model with its flights as deep as the original's; only the stairs of one side, or without them (below their last step)."""
    for g in model.groups:
        kept, moved = [], {}
        for t in g['triangles']:
            p = np.array([g['corners'][i]['p'] for i in t], float)
            if only and not on_side(p, only)[1] or without and on_side(p, without)[1] and p[:, 1].mean() < 3700:
                continue
            new = p.copy()
            for side, low, high in fit:
                along, stairs = on_side(p, side)
                if stairs and p[:, 1].min() >= low and p[:, 1].max() <= high:
                    way, up = SIDES[side][2:]
                    new[:, way] += (np.interp(along, FLIGHT[0], FLIGHT[1]) - along) * up * (np.abs(along) < 4000)
            if (new != p).any():
                out = []
                for i, q in zip(t, new):
                    key = i, *np.round(q, 2)
                    if key not in moved:
                        moved[key] = len(g['corners'])
                        g['corners'].append({**g['corners'][i], 'p': type(g['corners'][i]['p'])(q.tolist())})
                    out.append(moved[key])
                t = type(t)(out)
            kept.append(t)
        g['triangles'] = kept


def storeys(group, model, *assets):
    last = len(assets) - 1
    return [((a,), [(group, model, (0, -4000 * i, 0), 4000 * i - 250 if i else None, 4000 * i + 3750 if i < last else None, dict(fit=ALL))])
            for i, a in enumerate(assets)]


def tower_b(low, landing, b, c, d, e, *plain, top):
    whole = (0, 0, 0), None, None
    return [((low,), [('2:area18a', 0x0A5052E3, *whole, dict(fit=[('z-', 3700, 5300)]))]),
            ((landing,), [('2:area18a', 0x0AE81290, *whole, dict(fit=[('x+', -9999, 5300)]))]),
            # with the lift's shaft; there its flight is blown up, so that comes from the storeys without it
            ((b,), [('2:area18a', 0x0ACF60A8, *whole, dict(fit=ALL, without='z-')), ('2:area18a', 0x0ACF60A9, (0, 0, 0), None, 3750, dict(fit=ALL, only='z-'))]),
            *storeys('2:area18a', 0x0ACF60A6, c, d), ((e,), [('2:area18a', 0x0ACF60A7, *whole, dict(fit=ALL))]),
            *storeys('2:area18a', 0x0ACF60A9, *plain), ((top,), [('2:area18a', 0x0AE97498, *whole, dict(fit=[('z-', -9999, 5300)]))])]


tunnel = lambda *assets, model, shift=0: (assets, [('2:area27b', model, (0, 0, shift))])
TILES = {
    's11a': [((9843,), [('2:area17a', 0x0A4F52E3)]), *storeys('2:area17a', 0x0A287E63, 9844, 9845), *storeys('2:area17a', 0x0A981A62, 9846, 9847),
             ((9848,), [('2:area17a', 0x0AE71290, (0, 0, 0), -300, 5300, dict(fit=[('x+', -9999, 5300)]))]),
             ((9849,), [('2:area17a', 0x0AE8F076, (0, 0, 0), None, None, dict(fit=[('z-', -9999, 5300)]))])],
    's11c': tower_b(10219, 10224, 10220, 10221, 10222, 10223, 10225, 10226, 10227, 10228, top=10229),
    'd11c': tower_b(1176, 1177, 1182, 1179, 1180, 1181, 1186, 1183, 1184, 1185, top=1175),
    's11e': [((10432,), [('2:area18b', 0x0A64CEB5, (0, 0, 250)), *(('2:area18b', 0x0A81648C, (0, y, 250)) for y in (0, 4000))])],
    's19b': [tunnel(15399, model=0x0A8833F2), tunnel(15394, model=0x0A8833F3), tunnel(15397, model=0x0A8837F2), tunnel(15402, model=0x0A8837F3),
             tunnel(15398, model=0x0A8837F4), tunnel(15396, model=0x0A883BF2, shift=-1317), tunnel(15393, model=0x0A883BF3),
             tunnel(15395, model=0x0A883BF4, shift=1317), tunnel(15401, model=0x0A883FF2), tunnel(15404, model=0x0A883FF3),
             tunnel(15392, 15403, model=0x0AF86208), tunnel(15400, model=0x0A883FF2)],
}
TILE_SWAP = {('s11c', 10224): [(0, -3050, -2950, 2, -12125, -11805, -8719)]}  # the painted door of tower B, a little further along its wall
REX = (0x0AE96B98, 0x0AA155F8)  # is no room
GAP = 500.  # an original wall which mostly has nothing new nearer than this stays
REACH = 450.  # units: how far around a corner the colours are compared
EDGE, STEP = 1500., 26.  # an edge gets a corner in its middle if it is longer than this and the light there is off by so much


class Original:
    """The room as it lies in memory: corners, their light, pictures."""
    def __init__(self, scripts, cache, state, zones=(), tiles=()):
        sys.path.insert(0, str(scripts))
        from mgs_assets import kmd, zmd
        self.cache = data = (cache / 'assets.mgsc').read_bytes()
        man = json.loads((cache / 'manifest.json').read_text())
        self.sec = {}
        for i in range(9):
            tag, off, _, _ = struct.unpack_from('<4sIII', data, 16 + i * 16)
            self.sec[tag.decode()] = off
        ram = state.read_bytes()[476:476 + 0x200000]
        word = lambda a, f='I': struct.unpack_from('<' + f, ram, a & 0x1FFFFF)[0]
        self.stage = stage = ram[0xADB34:0xADB3C].split(b'\0')[0].decode()
        here = [o for o in man['occurrences'] if o['stage'] == stage]
        self.tex = {int(o['id'], 16): man['assets'][o['asset']]['texture_index'] for o in here if man['assets'][o['asset']]['type'] == 'p'}
        source = {}  # the head as it lies in memory, the parts
        for asset in {o['asset'] for o in here if man['assets'][o['asset']]['type'] == 'k'}:
            rec = struct.unpack_from('<8I', data, self.sec['ASST'] + asset * 64 + 32)
            raw = data[self.sec['SRCE'] + rec[4]:self.sec['SRCE'] + rec[4] + rec[5]]
            if raw[:4] != b'KMDa':
                source[asset] = raw[:32], lambda raw=raw: kmd(raw, True)['models']
                continue
            own, at = man['assets'][asset]['embedded_id'], 16  # several models in one file
            while struct.unpack_from('<I', raw, at)[0] != own:
                at += 36 + struct.unpack_from('<I', raw, at + 8)[0] * 88
            source[asset] = raw[at + 4:at + 36], lambda raw=raw, own=own: next(m['parsed']['models'] for m in zmd(raw, True)['models'] if int(m['id'], 16) == own)
        models = source
        if tiles:
            source = {a: source[a] for a in source if a in tiles}
        found = {}
        for i in range(word(0x800AE21C) if not tiles else 0):  # the objects which make up the stage
            objs = word(0x800B9FF8 + i * 4)
            for asset, (head, _) in source.items():
                if word(objs + 46, 'H') == struct.unpack_from('<I', head)[0] and ram[(word(objs + 36) & 0x1FFFFF) + 8:][:24] == head[8:32]:
                    found.setdefault(asset, [objs])
        words = np.frombuffer(ram, '<u4')
        for asset in tiles or zones:  # their objects are somewhere in memory, with their light
            (head, _), at, every = source[asset], -1, []
            while (at := ram.find(head, at + 1)) >= 0:
                for i in np.flatnonzero((words & 0x9FFFFFFF) == (0x80000000 | at)):
                    objs = int(i) * 4 - 36
                    if objs > 0 and word(objs + 46, 'H') == struct.unpack_from('<I', head)[0] and any(
                            word(objs + 72 + m * 92 + 68) >> 24 == 0x80 for m in range(word(objs + 46, 'H'))):
                        every.append(objs | 0x80000000)
            if every:
                found[asset] = every if tiles else every[:1]
        self.doors = self.closed_doors(ram, word, models)
        self.hanging = [] if tiles else self.hung(ram, word)
        found = {a: o for a, o in found.items() if man['assets'][a]['faces'] > 8}
        if not found:
            raise SystemExit(f'nothing of a room in this state (stage {stage})')
        self.objects = {a: [(np.array(struct.unpack_from('<9h', ram, o & 0x1FFFFF), float).reshape(3, 3) / 4096, np.array(struct.unpack_from('<3i', ram, (o & 0x1FFFFF) + 20), float)) for o in all_] for a, all_ in found.items()}
        world, self.doors = self.doors, [] if tiles else self.doors
        self.assets, self.places = list(found), []
        Q, L, U, K, O, M, C, B = [], [], [], [], [], [], [], []
        for number, asset in enumerate(self.assets):
            place = []
            for m, part in enumerate(source[asset][1]()):
                base = place[part['parent']] if 0 <= part['parent'] < m else np.zeros(3)
                place.append(base + np.array(part['translation']))
                if not part['faces']:
                    continue
                pos = np.array([v[:3] for v in part['positions_i16']], float) + place[-1]
                n = part['faces']
                lights = [word(objs + 72 + m * 92 + 68) for objs in found[asset]]  # a piece which repeats: the mean of all its places
                rgb = np.mean([np.frombuffer(ram, np.uint8, n * 16, light & 0x1FFFFF).reshape(n, 4, 4)[..., :3] for light in lights if light]
                              or [np.full((n, 4, 3), 128)], 0)
                Q.append(pos[np.array(part['corner_vertex_indices']).reshape(n, 4)])
                L.append(rgb.astype(float))
                U.append(np.array(part['corner_uv_u8'], float).reshape(n, 4, 2) / 256 if part['corner_uv_u8'] else np.zeros((n, 4, 2)))
                K += part['face_texture_ids'] or [-1] * n
                O += [number] * n
                M += [m] * n
                C += [bool(int(part['flags'], 16) & 2)] * n
                B += [bool(int(part['flags'], 16) & 0x400)] * n
            self.places.append(np.array(place))
        self.quads, self.light, self.uv, self.ids, self.owner = np.concatenate(Q), np.concatenate(L), np.concatenate(U), K, np.array(O)
        self.part = np.array(M)  # of its model
        self.clear = np.array(C)  # see-through where the picture says so
        self.both = np.array(B)  # drawn from both sides
        if tiles:  # doors in the piece's own measure, from all the places where it stands
            every = [p for all_ in self.objects.values() for p in all_]
            low_, high_ = self.quads.reshape(-1, 3).min(0) - 300, self.quads.reshape(-1, 3).max(0) + 300
            near = {}
            for m, at in [p for p in every if p[1].any()] or every:  # a pattern of every piece lies at zero
                for low, high, turn, place in world:
                    p = m.T @ (place - at)
                    if ((p > low_) & (p < high_)).all():
                        near[tuple(np.round(p / 100))] = low, high, m.T @ turn, p
            self.doors = list(near.values())

    @staticmethod
    def hung(ram, word):
        """Places of the small models which the stage has put up: lamps, sirens, cameras."""
        known = {word(0x800AF668 + i * 8 + 4) for i in range(128)} - {0}
        out = set()
        for i in np.flatnonzero(np.isin(np.frombuffer(ram, '<u4'), list(known))):
            o = int(i) * 4 - 36
            if o < 0 or o + 80 > len(ram) or word(o + 46, 'H') != word(word(o + 36)) or not 0 < word(o + 46, 'H') < 6:
                continue
            turn = np.abs(np.frombuffer(ram, '<i2', 9, o)).reshape(3, 3)
            if turn.max() <= 4100 and turn.sum(1).min() > 3000:
                out.add(struct.unpack_from('<3i', ram, o + 20))
        return [np.array(p, float) for p in sorted(out - {(0, 0, 0)})]

    @staticmethod
    def closed_doors(ram, word, source):
        """The doors of the stage (door.c), as they stand when it begins: box of the model, turn, place."""
        heads, out = {head[8:32]: a for a, (head, _) in source.items()}, {}
        good = lambda p: p >> 21 == 0x400 and p & 3 == 0 and (p & 0x1FFFFF) < 0x1FFF00
        for level in range(9):
            head = 0x800AF390 + level * 68
            actor, guard = word(head + 4), 0
            while actor != head + 32 and good(actor) and guard < 1024:
                name = word(actor + 20) & 0x1FFFFF
                objs = word(actor + 156)
                if ram[name:name + 7] == b'door.c\0' and good(objs) and good(word(objs + 36)):
                    asset = heads.get(ram[(word(objs + 36) & 0x1FFFFF) + 8:][:24])
                    if asset is not None:
                        at, points = {-1: np.zeros(3)}, []
                        for m, part in enumerate(source[asset][1]()):
                            at[m] = at[part['parent'] if 0 <= part['parent'] < m else -1] + np.array(part['translation'], float)
                            if part['faces']:
                                points.append(np.array([p[:3] for p in part['positions_i16']], float) + at[m])
                        p, o = np.concatenate(points), objs & 0x1FFFFF
                        place = struct.unpack_from('<3i', ram, o + 20)
                        out[asset, place] = p.min(0), p.max(0), np.array(struct.unpack_from('<9h', ram, o), float).reshape(3, 3) / 4096, np.array(place, float)
                actor, guard = word(actor + 4), guard + 1
        return list(out.values())

    def picture(self, tid):
        t = self.tex.get(tid)
        if t is None:
            return np.full((1, 1, 4), 128, np.uint8)
        w, h, fp, _, fc, _, _, _ = struct.unpack_from('<8I', self.cache, self.sec['TEXR'] + t * 32)
        ix = np.frombuffer(self.cache, np.uint8, w * h, self.sec['TEXI'] + fp).reshape(h, w).astype(int)
        c = np.frombuffer(self.cache, '<u4', ix.max() + 1, self.sec['PLTE'] + fc * 4)[ix]
        return np.stack([(c >> k & 31) * 255 // 31 for k in (0, 5, 10)] + [(c != 0) * 255], -1).astype(np.uint8)


    def see_through(self, tid):
        """The picture of a see-through face as glass: the console adds, subtracts or halves where a colour is marked."""
        a, t = self.picture(tid), self.tex.get(tid)
        if t is None:
            return a
        w, h, fp, _, fc, _, flags, _ = struct.unpack_from('<8I', self.cache, self.sec['TEXR'] + t * 32)
        ix = np.frombuffer(self.cache, np.uint8, w * h, self.sec['TEXI'] + fp).reshape(h, w).astype(int)
        marked = np.frombuffer(self.cache, '<u4', ix.max() + 1, self.sec['PLTE'] + fc * 4)[ix] >> 15 & 1
        if not marked.any():
            return a
        how, rgb = flags >> 4 & 3, a[..., :3].astype(float)
        most = rgb.max(-1)
        cover = [np.full_like(most, 128), most, most, most / 4][how]
        colour = [rgb, rgb * 255 / np.maximum(most, 1)[..., None], rgb * 0, rgb * 255 / np.maximum(most, 1)[..., None]][how]
        on = marked.astype(bool)
        a[on] = np.dstack([colour, cover]).round().astype(np.uint8)[on]
        a = a.view(hd_cast.Pane)
        a.lying = False
        return a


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
    return np.array(V), np.array(UV), np.array(L), np.array(done), done_kinds


def ray(tri, start, way, far):
    """How far the first triangle is, and which."""
    a, b = tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]
    p = np.cross(way, b)
    q = (a * p).sum(1)
    ok = np.abs(q) > 1e-6
    q = np.where(ok, q, 1)
    s = start - tri[:, 0]
    u, c = (s * p).sum(1) / q, np.cross(s, a)
    v, t = (c @ way) / q, (b * c).sum(1) / q
    t = np.where(ok & (u >= -1e-4) & (v >= -1e-4) & (u + v <= 1.0001) & (t > 0) & (t < far), t, far)
    i = int(t.argmin()) if len(t) else -1
    return (float(t[i]), i) if len(t) and t[i] < far else (far, -1)


def bent(V, F, box, shifts, walls=False):
    """The corners with the pieces which lie wholly in the box pulled over by the shifts; or all walls in it, face by face."""
    piece, (low, high) = together(V[F]), box
    inside = ((V[F] > low) & (V[F] < high)).all((1, 2))
    n = np.cross(V[F][:, 1] - V[F][:, 0], V[F][:, 2] - V[F][:, 0])
    whole = inside & (np.abs(n[:, 1]) < .5 * np.linalg.norm(n, axis=1)) if walls else np.bincount(piece, ~inside, piece.max() + 1)[piece] == 0
    k, move = np.unique(F[whole]), np.zeros_like(V)
    for shift, *axes in shifts:
        weight = np.ones(len(k))
        for a, ramp in enumerate(axes):
            weight *= np.interp(V[k, a], [p for p, _ in ramp], [w for _, w in ramp])
        move[k] += weight[:, None] * np.array(shift, float)
    print(f'  {(np.abs(move[F]).max((1, 2)) > 1).sum()} triangles pulled over', flush=True)
    return V + move


def swapped(V, UV, F, T, where):
    """Two stretches of a wall change places: `where` = axis across, from, to, axis along, from, middle, to."""
    across, a0, a1, along, z0, z1, z2 = where
    keep = ~((V[F][:, :, across] > a0) & (V[F][:, :, across] < a1)).all(1)
    keep |= (V[F][:, :, along] >= z2).all(1) | (V[F][:, :, along] <= z0).all(1)
    pieces_, new = [np.concatenate([V[F[i]], UV[F[i]]], 1) for i in np.flatnonzero(~keep)], []
    names = [T[i] for i in np.flatnonzero(~keep)]
    def cut(poly, at, side):
        out = []
        for i in range(len(poly)):
            a, b = poly[i], poly[(i + 1) % len(poly)]
            da, db = side * (a[along] - at), side * (b[along] - at)
            if da >= 0:
                out.append(a)
            if da * db < 0:
                out.append(a + (b - a) * (da / (da - db)))
        return out
    for poly, name in zip(pieces_, names):
        for low, high, move in ((-1e9, z0, 0), (z0, z1, z2 - z1), (z1, z2, z0 - z1), (z2, 1e9, 0)):
            part = cut(cut(list(poly), low, 1), high, -1)
            for i in range(1, len(part) - 1):
                t = np.array([part[0], part[i], part[i + 1]])
                if np.linalg.norm(np.cross(t[1, :3] - t[0, :3], t[2, :3] - t[0, :3])) > 1:
                    t[:, along] += move
                    new.append((t, name))
    base = len(V)
    V, UV = np.concatenate([V, *(t[:, :3] for t, _ in new)]), np.concatenate([UV, *(t[:, 3:] for t, _ in new)])
    F = np.concatenate([F[keep], base + np.arange(3 * len(new)).reshape(-1, 3)])
    print(f'  {len(pieces_)} triangles of a wall change places', flush=True)
    return V, UV, F, [t for t, k in zip(T, keep) if k] + [n for _, n in new]


def built_in(doors, V, F, old, holes=None):
    """Closed doors which are part of the new room, where the original leaves the way open: which triangles they are."""
    out = np.zeros(len(F), bool)
    for low, high, turn, place in doors:
        w = 0 if high[0] - low[0] >= high[2] - low[2] else 2
        k = 2 - w
        middle = (low + high) / 2
        mine = np.flatnonzero((np.abs(V[F].mean(1) - place) < 5000).all(1))
        t, was = V[F[mine]], old[(np.abs(old.mean(1) - place) < 5000).all(1)]
        for side in (1, -1):
            way, hits, deep = np.zeros(3), [], []
            way[k] = side
            for a in (.15, .35, .5, .65, .85):
                for b in (.3, .6, .85):
                    p = middle.copy()
                    p[w], p[1] = low[w] + a * (high[w] - low[w]), low[1] + b * (high[1] - low[1])
                    start = turn @ p + place
                    d, i = ray(t, start, turn @ way, 450)
                    if i >= 0 and ray(was, start, turn @ way, 700)[1] < 0:
                        hits.append(i)
                        deep.append(d)
            if len(hits) < 12:
                continue
            q = (t - place) @ turn
            flat = np.abs((q[:, :, k] - middle[k]) * side - np.median(deep)).max(1) < 100
            flat &= (np.abs(q[:, :, w] - middle[w]).max(1) < (high[w] - low[w]) / 2 + 600) & (q[:, :, 1].min(1) > low[1] - 100)
            own = np.flatnonzero(flat)
            groups = together(t[own])
            leaf = own[np.isin(groups, groups[np.isin(own, hits)])]
            if high[k] - low[k] > 50:  # no locker: a door painted on the wall
                if holes is not None:
                    holes.append((low, high, turn, place, w, float(np.median(deep)) * side + middle[k]))
                continue
            box = q[leaf].reshape(-1, 3)
            print(f'  a door built in at {np.round(place).astype(int).tolist()}: {len(leaf)} triangles, {np.ptp(box[:, w]):.0f} wide, {np.ptp(box[:, 1]):.0f} high, goes', flush=True)
            out[mine[leaf]] = True
    return out


def cut_way(hole, V, UV, L, F, which):
    """Cuts a doorway of the size of the door out of the wall in front of it."""
    low, high, turn, place, w, deep = hole
    k = 2 - w
    q = (V[F] - place) @ turn
    flat = (np.abs(q[:, :, k] - deep) < 30).all(1) & (q[:, :, w].max(1) > low[w]) & (q[:, :, w].min(1) < high[w]) & (q[:, :, 1].max(1) > low[1]) & (q[:, :, 1].min(1) < high[1])
    def cut(poly, axis, at, side):
        out = []
        for i in range(len(poly)):
            a, b = poly[i], poly[(i + 1) % len(poly)]
            da, db = side * (a[axis] - at), side * (b[axis] - at)
            if da >= 0:
                out.append(a)
            if da * db < 0:
                out.append(a + (b - a) * (da / (da - db)))
        return out
    new, names = [], []
    for i in np.flatnonzero(flat):
        poly = list(np.concatenate([q[i], UV[F[i]], L[F[i]]], 1))
        inner = cut(cut(poly, w, low[w], 1), w, high[w], -1)
        for part in (cut(poly, w, low[w], -1), cut(poly, w, high[w], 1), cut(inner, 1, low[1], -1) if inner else [], cut(inner, 1, high[1], 1) if inner else []):
            for j in range(1, len(part) - 1):
                t = np.array([part[0], part[j], part[j + 1]])
                if np.linalg.norm(np.cross(t[1, :3] - t[0, :3], t[2, :3] - t[0, :3])) > 1:
                    new.append(t)
                    names.append(which[i])
    print(f'  a doorway cut at {np.round(place).astype(int).tolist()}: {flat.sum()} triangles become {len(new)}', flush=True)
    if not new:
        return V, UV, L, F[~flat], which[~flat]
    t, base = np.concatenate(new), len(V)
    return (np.concatenate([V, t[:, :3] @ turn.T + place]), np.concatenate([UV, t[:, 3:5]]), np.concatenate([L, t[:, 5:]]),
            np.concatenate([F[~flat], base + np.arange(len(t)).reshape(-1, 3)]), np.append(which[~flat], names).astype(which.dtype))


def door_frames(doors, V, UV, F, which, plain, others, old, pictures):
    """Twin Snakes has wider doors: beside and above the game's own ones its openings leave a strip through which one looks into the dark. The new
    wall goes on there up to the door, where the original's wall is. `plain`: which pictures are solid; `others`: what else stands there. The piece of
    wall which goes on is the one whose picture has nothing dark at the new place and the colour of the wall around.
    Returns corners, texture coordinates, normals and pictures of quads."""
    out, notes = [], []
    unit = lambda n: n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9)
    for low, high, turn, place in doors:
        w = 0 if high[0] - low[0] >= high[2] - low[2] else 2  # across the door
        k = 2 - w
        half, middle = (high[k] - low[k]) / 2, (low + high) / 2
        near = lambda t: (np.abs(t.mean(1) - place) < 7000).all(1)
        mine = np.flatnonzero(near(V[F]))
        new, was = V[F[mine]], old[near(old)]
        new = np.concatenate([new, others[near(others)]])
        world = lambda p: turn @ p + place
        for front in (1, -1):  # seen from there
            way = np.zeros(3); way[k] = -front
            def strip(axis, sign):
                wide, depth = 0, []
                for off in range(12, 1300, 25):
                    free = 0
                    for part in (.2, .5, .8):
                        p = middle.copy()
                        if axis == w:
                            p[w] = high[w] + off if sign > 0 else low[w] - off
                            p[1] = low[1] + part * (high[1] - low[1])
                        else:
                            p[w], p[1] = low[w] + part * (high[w] - low[w]), high[1] + off
                        start, far = world(p - way * (500 + half)), 900 + 2 * half
                        then = ray(was, start, turn @ way, far)[0]
                        if then < 520 + 2 * half and ray(new, start, turn @ way, far)[0] > max(then + 2 * half + 60, 530):
                            free += 1
                            depth.append(then - 500)
                    if free < 2:
                        break
                    wide = off + 13
                return wide, float(np.median(depth)) if depth else 0.
            left, right, top = strip(w, -1), strip(w, 1), strip(1, 1)
            left, right, top = (a if 30 < a[0] <= limit else (0, 0.) for a, limit in ((left, 620), (right, 620), (top, 920)))
            if not (left[0] or right[0] or top[0]):
                continue
            face = middle[k] + front * half
            level = max(min([-a[1] for a in (left, right, top) if a[0]]), 5)  # the original's wall stands so far before the door
            plane = face + front * (level - 6)  # a little behind the new wall, which it runs into
            # the picture with the most wall around this door, and the triangle of it which is nearest
            t = V[F[mine]]
            n = unit(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])) @ turn
            c = (t.mean(1) - place) @ turn
            area = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) / 2
            good = (n[:, k] * front > .9) & (np.abs(c[:, k] - plane) < 420) & (np.abs(c[:, w] - middle[w]) < (high[w] - low[w]) / 2 + 2500) & (c[:, 1] > low[1]) & (c[:, 1] < high[1] + 1500)
            good &= plain[which[mine]] & (area > 2e4)
            if not good.any():
                notes.append('no wall to go on with')
                continue
            pick = np.flatnonzero(good)
            pick = pick[np.argsort(-area[pick])][:160]
            spread = np.bincount(which[mine][good], area[good])
            def seen(image, uv):
                h, wd = image.shape[:2]
                return image[(np.floor(uv[..., 1] * h).astype(int)) % h, (np.floor(uv[..., 0] * wd).astype(int)) % wd, :3].astype(float)
            grid = np.array([(1 - i - j, i, j) for i in (.1, .3, .5, .7) for j in (.1, .3, .5, .7) if i + j < .95])
            looks = np.array([seen(pictures[which[mine[i]]], grid @ UV[F[mine[i]]]).mean(0) for i in pick])
            wall = (looks * area[pick][:, None]).sum(0) / area[pick].sum()
            lies = [np.linalg.lstsq(np.column_stack([((t[i] - place) @ turn)[:, [w, 1]], np.ones(3)]), UV[F[mine[i]]], rcond=None)[0] for i in pick]
            quads = []  # across, up, depth of the four corners; normal
            a, b, up = low[w] - left[0] - 30 * bool(left[0]), high[w] + right[0] + 30 * bool(right[0]), high[1] + top[0] + 30 * bool(top[0])
            inner = face - front * 5
            def panel(x0, x1, y0, y1):
                for y in np.linspace(y0, y1, max(1, int(np.ceil((y1 - y0) / 600))) + 1)[:-1]:
                    y2 = y + (y1 - y0) / max(1, int(np.ceil((y1 - y0) / 600)))
                    quads.append(([(x0, y, plane), (x1, y, plane), (x1, y2, plane), (x0, y2, plane)], (0, 0, front)))
            if left[0]:
                panel(a, low[w], low[1], high[1])
                quads.append(([(low[w], low[1], plane), (low[w], low[1], inner), (low[w], high[1], inner), (low[w], high[1], plane)], (1, 0, 0)))
            if right[0]:
                panel(high[w], b, low[1], high[1])
                quads.append(([(high[w], low[1], plane), (high[w], low[1], inner), (high[w], high[1], inner), (high[w], high[1], plane)], (-1, 0, 0)))
            if top[0]:
                panel(a, b, high[1], up)
                quads.append(([(low[w], high[1], plane), (high[w], high[1], plane), (high[w], high[1], inner), (low[w], high[1], inner)], (0, -1, 0)))
            ready = []
            for corners, (nx, ny, nz) in quads:
                p = np.zeros((4, 3)); p[:, w], p[:, 1], p[:, k] = np.array(corners).T
                normal = np.zeros(3); normal[w], normal[1], normal[k] = nx, ny, nz
                # the picture goes on round the corner
                flat = np.column_stack([p[:, w] + (p[:, k] - plane) * (nx != 0), p[:, 1] + (p[:, k] - plane) * (ny != 0), np.ones(4)])
                m = np.linspace(.04, .96, 9)
                m, o = (g.reshape(-1, 1) for g in np.meshgrid(m, m))
                inside = (flat[0] * (1 - m) + flat[1] * m) * (1 - o) + (flat[3] * (1 - m) + flat[2] * m) * o
                cost = []
                for j, i in enumerate(pick):
                    c_ = seen(pictures[which[mine[i]]], inside @ lies[j])
                    cost.append(4 * (c_.max(1) < .3 * wall.max()).mean() + np.abs(c_.mean(0) - wall).mean() / max(wall.max(), 1) + .5 * c_.std(0).mean() / max(wall.max(), 1)
                                + np.linalg.norm((c[i] - p.mean(0))[[w, 1]]) / 8000)
                ready.append((p, flat, normal, np.array(cost)))
            of = which[mine[pick]]
            total = {q_: sum(r_[3][of == q_].min() for r_ in ready) / len(ready) - .3 * spread[q_] / spread.max() for q_ in set(of.tolist())}
            picture = min(total, key=total.get)  # one picture for the whole frame
            last = None
            for p, flat, normal, cost in ready:
                cost = np.where(of == picture, cost, 1e9)
                if last is not None and np.abs(flat[0] - last[0][3]).max() < 1:  # goes on above the piece before: so does the picture
                    step = np.array([np.abs((d_ + .5) % 1 - .5).max() for d_ in (flat[0] @ (l_ - last[1]) for l_ in lies)])
                    cost = cost + np.minimum(step * 6, 1.5)
                j = int(cost.argmin())
                last = flat, lies[j]
                out.append((p @ turn.T + place, flat @ lies[j], turn @ normal, picture))
            notes.append(f'{left[0]}/{right[0]}/{top[0]}')
    if notes:
        print(f'  doors: {len(doors)}, frames ' + ' '.join(notes), flush=True)
    return out


def cut_paint(V, UV, L, F, T):
    """Paint and snow in pieces, one for each triangle they lie on. The game draws by depth, whole triangles at a time: a long bar of paint
    over several slabs would be drawn after the last of them, and a searchlight on the first would not fall on it."""
    lying = np.array([bool(t[2]) for t in T])
    solid = np.flatnonzero([not t[1] for t in T])
    if not lying.any() or not len(solid):
        return V, UV, L, F, T
    unit = lambda n: n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9)
    S = V[F[solid]]
    way, low, high = unit(np.cross(S[:, 1] - S[:, 0], S[:, 2] - S[:, 0])), S.min(1) - 45, S.max(1) + 45
    V, UV, L = list(V), list(UV), list(L)
    out, kinds = [], []
    for f, t, l in zip(F, T, lying):
        P = np.array([V[i] for i in f])
        if not l:
            out.append(tuple(f)); kinds.append(t)
            continue
        n = np.cross(P[1] - P[0], P[2] - P[0])
        area = np.linalg.norm(n) / 2
        n = unit(n)
        under = np.flatnonzero((P.min(0) < high).all(1) & (P.max(0) > low).all(1) & (way @ n > .97) & (np.abs(((P.mean(0) - S[:, 0]) * way).sum(1)) < 45))
        if len(under) < 2:
            out.append(tuple(f)); kinds.append(t)
            continue
        x = unit(P[1] - P[0]); y = np.cross(n, x)
        flat = lambda p: np.column_stack([(p - P[0]) @ x, (p - P[0]) @ y])
        base = np.linalg.inv(np.column_stack([flat(P), np.ones(3)]).T)  # place in the plane to shares of the corners
        pieces, covered = [], 0
        for u in under:
            poly, clip = flat(P), flat(S[u])
            for k in range(3):
                a, d = clip[k], clip[(k + 1) % 3] - clip[k]
                side = (poly - a) @ np.array([-d[1], d[0]])
                new = []
                for i in range(len(poly)):
                    j = (i + 1) % len(poly)
                    if side[i] >= 0:
                        new.append(poly[i])
                    if side[i] * side[j] < 0:
                        new.append(poly[i] + (poly[j] - poly[i]) * side[i] / (side[i] - side[j]))
                poly = np.array(new)
                if len(poly) < 3:
                    break
            if len(poly) >= 3:
                size = abs(sum(np.cross(poly[i] - poly[0], poly[i + 1] - poly[0]) for i in range(1, len(poly) - 1))) / 2
                if size > 400:
                    pieces.append(poly)
                covered += size
        if len(pieces) < 2 or not .97 < covered / area < 1.03:  # not all of it lies on something, or slabs overlap
            out.append(tuple(f)); kinds.append(t)
            continue
        for poly in pieces:
            share = np.column_stack([poly, np.ones(len(poly))]) @ base.T
            first = len(V)
            for w in share:
                V.append(w @ P); UV.append(w @ np.array([UV[i] for i in f])); L.append(w @ np.array([L[i] for i in f]))
            for i in range(1, len(poly) - 1):
                out.append((first, first + i, first + i + 1)); kinds.append(t)
    print(f'  paint: {lying.sum()} triangles in {sum(bool(t[2]) for t in kinds)} pieces', flush=True)
    return np.array(V), np.array(UV), np.array(L), np.array(out), kinds


def resting(tri, on, reach):
    """Which triangles lie on others, no further above or below them than this."""
    unit = lambda t: (lambda n: n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9))(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]))
    out = np.zeros(len(tri), bool)
    if not len(on):
        return out
    n, m, c = unit(on), unit(tri), tri.mean(1)
    for a in range(0, len(tri), 64):
        p = c[a:a + 64]
        d = np.einsum('ijk,jk->ij', p[:, None] - on[None, :, 0], n)
        i, j = np.nonzero((np.abs(d) < reach) & (m[a:a + 64] @ n.T > .98))
        inside = np.ones(len(i), bool)
        for k in range(3):
            e, v = on[j, (k + 1) % 3] - on[j, k], p[i] - on[j, k]
            inside &= np.einsum('ij,ij->i', np.cross(e, v), n[j]) >= -1
        out[a + i[inside]] = True
    return out


def compiled():
    """down.c beside this file, a hundred times as fast as Python."""
    source, place = Path(__file__).resolve().with_name('down.c'), Path(tempfile.gettempdir()) / f'mgs-down-{os.getpid()}.so'
    try:
        subprocess.run(['cc', '-O2', '-shared', '-fPIC', '-o', place, source, '-lm'], check=True, capture_output=True)
        lib = ctypes.CDLL(str(place))
        place.unlink()
    except (OSError, subprocess.CalledProcessError):
        return None
    number, place = ctypes.c_long, ctypes.c_void_p
    lib.down.argtypes, lib.down.restype = [number, place] * 2 + [place] * 2, None
    lib.nearest.argtypes, lib.nearest.restype = [number, place, place, number, place, place, ctypes.c_double, place], None
    lib.in_the_way.argtypes, lib.in_the_way.restype = [number, place, place, number, place, number, place, place], None
    lib.look.argtypes, lib.look.restype = [number, place, place, number, place, place, place], None
    lib.whose.argtypes, lib.whose.restype = [number, place, place, number] + [place] * 4, None
    return lib


DOWN = compiled()


def open_floor(q, floors, ground, size=375., above=60, limit=1500):
    """Where these floors of the original have nothing new below them: face, the share of its corners in the patch's, how much lower
    it lies. A face stays when most of it is open; of a floor with only a corner open that corner was missing, and one looked into
    nothing there: the last cubicle of the ladies' room, the hall where Wolf waits. A patch which overlaps the new floor lies lower."""
    spots, cells, out = [], [], []
    corners = lambda u, v, u2, v2: np.array([[(1 - x) * (1 - y), x * (1 - y), x * y, (1 - x) * y] for x, y in ((u, v), (u2, v), (u2, v2), (u, v2))])
    inner = np.array([[(1 - x) * (1 - y), x * (1 - y), x * y, (1 - x) * y] for x in (.04, .5, .96) for y in (.04, .5, .96)])
    for i in floors:
        a, b = (max(1, min(12, int(np.ceil(np.linalg.norm(q[i][k] - q[i][0]) / size - .2)))) for k in (1, 3))
        cells.append((i, a, b))
        spots += [inner @ corners(u / a, v / b, (u + 1) / a, (v + 1) / b) @ q[i] for u in range(a) for v in range(b)]
    if not spots:
        return []
    _, deep = highest(np.concatenate(spots) + [0, above, 0], ground)
    empty, at = deep.reshape(-1, 9) > limit, 0
    for i, a, b in cells:
        e = empty[at:at + a * b].reshape(a, b, 9)
        at += a * b
        kind = e.any(2).astype(int) + e.all(2)  # 0 covered, 1 partly, 2 open
        if (kind == 2).all():
            out.append((i, np.eye(4), 0))
            continue
        # the open ones where they were; below them the lower ones go on, or one would look through the step between the two
        for lower, wanted in ((4, kind > 0), (0, kind == 2)) if (kind == 1).any() else ((0, kind == 2),):
            for u in range(a):
                v = 0
                while v < b:
                    n = v + 1
                    while n < b and wanted[u, n] == wanted[u, v]:
                        n += 1
                    if wanted[u, v]:
                        out.append((i, corners(u / a, v / b, (u + 1) / a, n / b), lower))
                    v = n
    return out


def highest(where, tri):
    """Down from each place: the first surface of these and how deep it is, or -1."""
    out, depth = np.full(len(where), -1), np.full(len(where), np.inf)
    if DOWN and len(where) and len(tri):
        p, t = np.ascontiguousarray(where, float), np.ascontiguousarray(tri, float)
        out = out.astype(np.int64)
        DOWN.down(len(p), p.ctypes.data, len(t), t.ctypes.data, out.ctypes.data, depth.ctypes.data)
        return out, depth
    for i, t in enumerate(tri):
        box = np.flatnonzero((where[:, [0, 2]] >= t[:, [0, 2]].min(0)).all(1) & (where[:, [0, 2]] <= t[:, [0, 2]].max(0)).all(1))
        n = np.cross(t[1] - t[0], t[2] - t[0])
        if not len(box) or abs(n[1]) < 1e-3:
            continue
        p = where[box]
        side = np.array([(t[(k + 1) % 3, 0] - t[k, 0]) * (p[:, 2] - t[k, 2]) - (t[(k + 1) % 3, 2] - t[k, 2]) * (p[:, 0] - t[k, 0]) for k in range(3)])
        d = p[:, 1] - (t[0, 1] - ((p[:, 0] - t[0, 0]) * n[0] + (p[:, 2] - t[0, 2]) * n[2]) / n[1])
        ok = ((side >= 0).all(0) | (side <= 0).all(0)) & (d > 1) & (d < depth[box])
        out[box[ok]], depth[box[ok]] = i, d[ok]
    return out, depth


def together(tri):
    """Number of the group for each triangle: those which touch belong together."""
    _, corner = np.unique(np.round(tri.reshape(-1, 3) / 4).astype(int), axis=0, return_inverse=True)
    corner = corner.reshape(-1, 3)
    name = np.arange(corner.max() + 1)
    while True:
        low = name[corner].min(1)
        new = name.copy()
        for k in range(3):
            np.minimum.at(new, corner[:, k], low)
        if (new == name).all():
            return name[corner[:, 0]]
        name = new


def planes(where, normals, wide=False):
    """Cells of space for each direction, thin along it: two surfaces in the same place share them."""
    axis = np.abs(normals).argmax(1)
    around = np.array(np.meshgrid(*[(-1, 0, 1)] * 3)).reshape(3, -1).T if wide else np.zeros((1, 3), int)
    out = []
    for k in range(3):
        size = np.where(np.arange(3) == k, 50, 500)
        cell = np.floor((where[axis == k] + 40000) / size).astype(np.int64)
        out.append((axis == k, np.concatenate([(cell + a) @ np.array([1, 4000, 16000000]) for a in around])))
    return out


def open_above(face, tri):
    """Whether one looks past most of this face of a ceiling into nothing, from below."""
    middle = face.mean(0)
    near = tri[((tri.max(1) > np.minimum(face.min(0), middle) - 50) & (tri.min(1) < np.maximum(face.max(0), middle) + 50))[:, [0, 2]].all(1)]
    near = near[(near[..., 1].max(1) > middle[1] - 900) & (near[..., 1].min(1) < middle[1] + 1300)]
    places = [middle] + [middle + (c - middle) * .6 for c in face]
    return not len(near) or sum(ray(near, p + (3, -900, 3), np.array([0, 1., 0]), 2200)[1] < 0 for p in places) >= 3


def sawn(g, level, tall=1000):
    """Tall triangles cut through at this height. A piece of two storeys is shared out by whole triangles, and the game does not always
    draw both storeys: a wall which reaches into the next one would leave a hole there. Small ones, steps and rails, stay whole."""
    out = []
    for t in g['triangles']:
        y = [g['corners'][i]['p'][1] - level for i in t]
        if min(y) > -1 or max(y) < 1 or max(y) - min(y) < tall:
            out.append(t)
            continue
        ring = []
        for k in range(3):
            i, j, a, b = t[k], t[(k + 1) % 3], y[k], y[(k + 1) % 3]
            ring.append((i, a))
            if a * b < 0:
                f, c, d = a / (a - b), g['corners'][i], g['corners'][j]
                new = dict(c)
                for name in ('p', 'n', 'uv'):
                    if name in c:
                        new[name] = type(c[name])([u + (v - u) * f for u, v in zip(c[name], d[name])])
                ring.append((len(g['corners']), 0))
                g['corners'].append(new)
        for side in (1, -1):
            part = [i for i, a in ring if a * side >= 0]
            out += [type(t)((part[0], part[k], part[k + 1])) for k in range(1, len(part) - 1)]
    g['triangles'] = out


def pieces(how, discs, tri):
    """The room and what else of its group lies on the original's surfaces: (model, pictures, shift)."""
    which, w, _ = points(tri, 200.)
    known = [np.unique(c) for _, c in planes(np.einsum('ij,ijk->ik', w, tri[which]), np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])[which], True)]
    if 'fixed' in how:
        out = []
        for group, ident, *place in how['fixed']:
            files = discs.group(group)
            model = tts_model.Model(files[ident])
            shift, low, high, change = place + [(0, 0, 0), None, None, {}][len(place):]
            for g in model.groups:
                for level in (low, high):
                    if level is not None:
                        sawn(g, level)
                y = lambda t: sum(g['corners'][i]['p'][1] for i in t) / 3
                g['triangles'] = [t for t in g['triangles'] if (low is None or y(t) >= low) and (high is None or y(t) < high)]
            if isinstance(change, list):
                beside(model, tri, change)
            else:
                fitted(model, **change)
            out.append((model, files[0x13000000 | model.archive], np.array(shift, float)))
        return out
    taken, out = set(), []
    for group, shift in how['of']:
        files, found = discs.group(group), []
        for ident in files:
            if ident is None or ident >> 24 != 0x0A or ident in REX + tuple(how.get('drop', ())) or ident in taken:
                continue
            model = tts_model.Model(files[ident])
            t = [[g['corners'][i]['p'] for i in f] for g in model.groups for f in g['triangles']]
            if len(t) < 10:
                continue
            if len({g['textures'][1] for g in model.groups if g['triangles']}) == 1:
                continue  # a volume in which something happens, not a surface: it would lie in the very place of floor and walls
            t = np.array(t, float)
            size, middle = np.ptp(t.reshape(-1, 3), axis=0), (t.reshape(-1, 3).max(0) + t.reshape(-1, 3).min(0)) / 2
            at = np.array(how.get('more', {}).get(ident, shift), float)
            which, w, _ = points(t + at, 200.)
            cells = planes(np.einsum('ij,ijk->ik', w, (t + at)[which]), np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])[which])
            hit = sum(np.isin(c, k).sum() for (_, c), k in zip(cells, known)) / len(which)
            found.append((len(t) if size.max() > 14000 else 0, ident, model, hit, size, middle, at, len(t)))
        room = max(found, key=lambda f: f[0])[1]
        for _, ident, model, hit, size, middle, at, count in sorted(found, key=lambda f: -f[-1]):
            own = np.hypot(middle[0], middle[2]) > 1500 or size.max() > 8000  # a door or a man lies at the origin until it is placed
            if ident == room or ident in how.get('more', ()) or hit > .3 and own and size.max() > 1500:
                out.append((model, files[0x13000000 | model.archive], at))
                taken.add(ident)
                print(f'  {ident:08X} {count} triangles, {hit:.2f} on the original{" (the room)" if ident == room else ""}', flush=True)
    return out


def beside(model, tri, boxes, cell=250.):
    """Only what stands where the original has a surface, without the floor and what lies in these boxes."""
    def cells(t, wide):
        which, w, _ = points(t, 150.)
        n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
        at, axis, out = np.einsum('ij,ijk->ik', w, t[which]), np.abs(n).argmax(1)[which], []
        for step in np.array(np.meshgrid(*[(-1, 0, 1)] * 3)).reshape(3, -1).T if wide else [np.zeros(3, int)]:
            c = np.floor(at / cell).astype(np.int64) + 500 + step
            out.append(((c[:, 0] * 1000 + c[:, 1]) * 1000 + c[:, 2]) * 3 + axis)
        return which, np.unique(np.concatenate(out)) if wide else out[0]
    _, known = cells(tri, True)
    for g in model.groups:
        if not g['triangles']:
            continue
        t = np.array([[g['corners'][i]['p'] for i in f] for f in g['triangles']], float)
        which, own = cells(t, False)
        share = np.bincount(which, np.isin(own, known), len(t)) / np.maximum(np.bincount(which, minlength=len(t)), 1)
        n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
        floor = (np.abs(n[:, 1]) > .9 * np.maximum(np.linalg.norm(n, axis=1), 1e-9)) & (np.abs(t[:, :, 1]).max(1) < 100)
        for low, high in boxes:
            floor |= ((t.mean(1) > low) & (t.mean(1) < high)).all(1)
        g['triangles'] = [f for f, a, b in zip(g['triangles'], share, floor) if a > .7 and not b]


def standing_out(V, F, tri):
    """For each corner how far it stands out before a wall of the original, as one byte: direction of the wall (3 bits, steps of 45 degrees
    from +x to +z) and depth in 32 units (5 bits). One can walk there, so whoever leans on the original's wall stands inside the new one.
    The program sorts these corners as if they lay on the wall; where they are in the picture does not change."""
    out = np.zeros(len(V), np.uint8)
    unit = lambda n: n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    n = np.cross(V[F][:, 1] - V[F][:, 0], V[F][:, 2] - V[F][:, 0])
    N, level = np.zeros_like(V), np.zeros_like(V)
    for k in range(3):
        np.add.at(N, F[:, k], n)
        np.add.at(level, F[:, k], np.abs(n))  # a grating has a face for each side: together they point nowhere
    N, level = unit(N), unit(level)[:, 1] > .7
    which, w, _ = points(tri, 120.)
    at, way = np.einsum('ij,ijk->ik', w, tri[which]), -unit(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]))[which]
    cell = lambda p: (np.floor(p / 400).astype(np.int64) + 1000) @ np.array([1, 4096, 4096 ** 2])
    lowest = {}  # the original's floors, by place
    for x, z, y in at[way[:, 1] > .9][:, [0, 2, 1]]:
        key = int(x // 400), int(z // 400)
        lowest[key] = min(lowest.get(key, 1e9), y)
    before = at + way * 350
    free = np.array([lowest.get((int(x // 400), int(z // 400)), 1e9) < y + 100 for x, y, z in np.column_stack([before[:, 0], at[:, 1], before[:, 2]])], bool)
    flat = np.abs(way[:, 1]) < .3
    # Only walls which go up from the floor to well above a man: not the sides of a fork-lift or a crate.
    column = np.column_stack([np.floor(at[:, [0, 2]] / 400), np.round(np.degrees(np.arctan2(way[:, 2], way[:, 0])) / 45) % 8]).astype(int)
    _, column = np.unique(column, axis=0, return_inverse=True)
    column = column.ravel()
    low, high = np.full(column.max() + 1, 1e9), np.full(column.max() + 1, -1e9)
    np.minimum.at(low, column[flat], at[flat, 1])
    np.maximum.at(high, column[flat], at[flat, 1])
    free &= (high - low)[column] > 2300
    groups = {}
    ground = np.array([lowest.get((int(x // 400), int(z // 400)), 1e9) for x, z in at[:, [0, 2]]])
    thing = ~(flat & ((high - low)[column] > 2300)) & ~((way[:, 1] > .9) & (at[:, 1] < ground + 60)) & (way[:, 1] > -.9)
    for name, use in (('wall', flat), ('flat', ~flat), ('free', flat & free), ('thing', thing)):
        order = np.argsort(cell(at[use]), kind='stable')
        a, b = at[use][order], way[use][order]
        keys, first = np.unique(cell(a), return_index=True)
        groups[name] = a, b, free[use][order], dict(zip(keys.tolist(), zip(first.tolist(), np.append(first[1:], len(a)).tolist())))
    # Pipes and the like, made of small faces: where the original has one beside the wall, nobody leans, and the new one stays where it is.
    # Moved back to the wall, half of the pipe at the landing lay below the floor.
    _, whole_ = np.unique(together(tri), return_inverse=True)
    face = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1) / 2
    low_, high_, widest = np.full((whole_.max() + 1, 3), np.inf), np.full((whole_.max() + 1, 3), -np.inf), np.zeros(whole_.max() + 1)
    np.minimum.at(low_, whole_, tri.min(1)); np.maximum.at(high_, whole_, tri.max(1)); np.maximum.at(widest, whole_, face)
    fine = (np.bincount(whole_) >= 16) & (widest < 1.3e6) & ((high_ - low_).max(1) < 7000)
    pipes = at[fine[whole_][which]]
    known = {}
    for p_ in pipes:
        known.setdefault(tuple(np.floor(p_ / 300).astype(int)), []).append(p_)
    known = {k_: np.array(v_) for k_, v_ in known.items()}
    def beside_pipe(p):
        c_ = np.floor(p / 300).astype(int)
        found_ = [known[k_] for k_ in ((c_[0] + a, c_[1] + b, c_[2] + c) for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1)) if k_ in known]
        return any((((f_ - p) ** 2).sum(1) < 260 ** 2).any() for f_ in found_)
    offsets = np.array(np.meshgrid(*[range(-3, 4), (0,), range(-3, 4)])).reshape(3, -1).T
    near = np.array(np.meshgrid(*[(-1, 0, 1)] * 3)).reshape(3, -1).T
    def around(kind, p, steps):
        a, b, c, index = groups[kind]
        base = np.floor(p / 400).astype(np.int64) + 1000
        found = [index[k] for k in ((base + steps) @ np.array([1, 4096, 4096 ** 2])).tolist() if k in index]
        pick = np.concatenate([np.arange(*f) for f in found]) if found else np.zeros(0, int)
        return a[pick], b[pick], c[pick]
    done = {}
    for i in range(len(V)):
        lies = level[i]
        key = (*np.round(V[i]).astype(int), *np.round(N[i]).astype(int), bool(lies))
        if key not in done:
            done[key] = 0
            a, b, c = around('free', V[i], offsets)
            if not len(a):
                continue
            d = ((V[i] - a) * b).sum(1)
            aside = np.linalg.norm(V[i] - a - d[:, None] * b, axis=1)
            good = c & (d > 60) & (d < 950) & (aside < 170)
            if good.any() and not beside_pipe(V[i]):
                there, facing, _ = around('flat' if lies else 'wall', V[i], near)
                if lies and len(there) and ((np.abs(there[:, 1] - V[i][1]) < 40) & (np.hypot(*(there - V[i])[:, [0, 2]].T) < 250) & (np.abs(facing[:, 1]) > .7)).any():
                    continue  # its floor lies as high there, grating or not
                if len(there) and ((((there - V[i]) ** 2).sum(1) < 100 ** 2) & (facing @ N[i] > .5)).any():
                    continue  # the original has the same surface
                k = np.flatnonzero(good)[d[good].argmin()]
                turn = int(round(np.arctan2(b[k][2], b[k][0]) / (np.pi / 4))) % 8
                done[key] = turn << 5 | int(np.clip(round((d[k] - 40 - .08 * d[k]) / 32), 0, 31))
                done[key] = done[key] if done[key] & 31 else 0
        out[i] = done[key]
    # A thing which the original has in the same place, a toilet, a desk, stays whole: moved corner by corner it broke into splinters.
    piece = together(V[F])
    for n in np.unique(piece[(out[F] > 0).any(1)]):
        mine = np.unique(F[piece == n])
        if np.ptp(V[mine][:, [0, 2]], axis=0).max() < 1600 and np.ptp(V[mine][:, 1]) < 2000:
            some = mine[np.linspace(0, len(mine) - 1, min(len(mine), 60)).astype(int)]
            same = [len(p := around('thing', V[i], near)[0]) > 0 and ((p - V[i]) ** 2).sum(1).min() < 200 ** 2 for i in some]
            # And one which stands free, a barrel: its sides sank into the floor. What is flat hangs on the wall.
            if np.mean(same) > .5 or np.ptp(V[mine][:, [0, 2]], axis=0).min() > 450:
                out[mine] = 0
    return out


def not_into_walls(V, F, out):
    """A panel, a grille, a sign lies on a wall: it must not go back further than that wall does, or half of it is gone in the wall."""
    out = out.copy()
    t = V[F]
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
    upright = np.flatnonzero(np.abs(n[:, 1]) < .5)
    w = np.array([[.98, .01, .01], [.01, .98, .01], [.01, .01, .98], [.5, .49, .01], [.01, .5, .49], [.49, .01, .5], [1 / 3, 1 / 3, 1 / 3]])
    low, high = t.min(1), t.max(1)
    lower = 0
    for _ in range(3):  # a sign on a panel on a wall
        before = out.copy()
        for i in upright[(out[F[upright]] > 0).any(1)]:
            c = upright[((low[upright] < high[i] + 200) & (high[upright] > low[i] - 200)).all(1)]
            c = c[n[c] @ n[i] > .97]
            if not len(c):
                continue
            p = w @ t[i]
            ahead = np.einsum('ijk,jk->ij', p[:, None] - t[c][None, :, 0], n[c])
            inside = (ahead > 1.5) & (ahead < 200)
            part = np.empty((len(p), len(c), 3))
            twice = np.maximum(np.linalg.norm(np.cross(t[c][:, 1] - t[c][:, 0], t[c][:, 2] - t[c][:, 0]), axis=1), 1e-9)
            for k in range(3):
                a, b = t[c][:, (k + 1) % 3], t[c][:, (k + 2) % 3]
                part[..., k] = np.einsum('ijk,jk->ij', np.cross((b - a)[None], p[:, None] - a[None]), n[c]) / twice
                inside &= part[..., k] >= -.001
            if not inside.any():
                continue
            wall = np.where(inside, (part * (out[F[c]] & 31)[None]).sum(2), 99).min(1)
            over = (w @ (out[F[i]] & 31).astype(float) - wall).max()
            if over > .05:
                for k in F[i]:
                    depth = max(int(out[k] & 31) - int(np.ceil(over - .05)), 0)
                    out[k] = (out[k] & 224) | depth if depth else 0
        lower += (out != before).sum()
        if (out == before).all():
            break
    print(f'  {lower} corners of what lies on walls go back no further than these', flush=True)
    return out


def backs_go_back(V, F, out, backs):
    """How far the backs which we add go back in the order of depth: a little further than the fronts around them do."""
    front = np.setdiff1d(np.unique(F[np.setdiff1d(np.arange(len(F)), backs)]), np.flatnonzero((out & 31) == 0))
    at, far = V[front], (out[front] & 31).astype(int)
    t = V[F[backs]]
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])  # wound the other way: this looks at whoever sees them
    n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
    byte = np.zeros(len(backs), np.uint8)
    for i in np.flatnonzero(np.abs(n[:, 1]) < .5):
        near = ((at > t[i].min(0) - 700) & (at < t[i].max(0) + 700)).all(1)
        if near.any():
            byte[i] = int(round(np.arctan2(n[i, 2], n[i, 0]) / (np.pi / 4))) % 8 << 5 | min(far[near].max() + 6, 31)
    print(f'  {(byte > 0).sum()} of {len(backs)} backs go back with the fronts near them', flush=True)
    return np.repeat(byte, 3)


def out_of_reach(V, F, old, out, hanging=()):
    """Triangles so high above the original's floor that nobody leans on them, over a door for one: their corners stay in their place.
    One corner moved alone let the black behind a door's head come through. Not where a lamp, a siren or a camera hangs: the new wall would hide it."""
    feet = {}
    for t in old[-facing_(old)[:, 1] > .9]:
        for x, z in {(int(x // 400), int(z // 400)) for x, _, z in points(t[None], 150.)[1] @ t}:
            feet[x, z] = min(feet.get((x, z), 1e9), t[:, 1].min())
    foot = lambda p: min((feet.get((int(p[0] // 400) + a, int(p[2] // 400) + b), 1e9) for a in (-1, 0, 1) for b in (-1, 0, 1)))
    high = [i for i in np.flatnonzero((out[F] > 0).any(1)) if V[F[i]][:, 1].min() > foot(V[F[i]].mean(0)) + 1850]
    if len(hanging) and high:
        t = V[F[high]]
        beside_ = np.zeros(len(high), bool)
        for at in hanging:
            beside_ |= (np.maximum(np.maximum(t.min(1) - at, at - t.max(1)), 0) < 450).all(1)
        print(f'  {beside_.sum()} triangles behind {len(hanging)} hanging things lie as far back as the original\'s', flush=True)
        high = [i for i, b in zip(high, beside_) if not b]
    return np.array(high, int)


def inside_things(where, tri):
    """Whether each place lies inside a thing of the original, a crate, a tank: up and around one comes to surfaces from behind."""
    n = -np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    n = n / np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
    seen_, above = np.zeros(len(where), int), np.zeros(len(where), bool)
    for way, limit in (((0, 1, 0), 4500), ((1, 0, 0), 8000), ((-1, 0, 0), 8000), ((0, 0, 1), 8000), ((0, 0, -1), 8000)):
        way = -np.array(way, float)  # this way is up, so that one falls the other way
        side = np.array([0, 0, 1.]) if way[0] or way[1] else np.array([1., 0, 0])
        M = np.array([np.cross(way, side), way, side])
        cross = np.abs(n @ way) > .3
        if not cross.any():
            continue
        hit, deep = highest(where @ M.T, tri[cross] @ M.T)
        from_behind = (hit >= 0) & (deep < limit) & (n[cross][hit] @ way < 0)
        if way[1]:
            above = from_behind
        else:
            seen_ += from_behind
    return above & (seen_ >= 3)


def faced_there(new, n, tri):
    """Where the original has a surface which faces the other way, a window with two sides: this one is seen from behind as well."""
    k, w, _ = points(tri, 150.)
    m = -np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    m = (m / np.maximum(np.linalg.norm(m, axis=1), 1e-9)[:, None])[k]
    code = lambda p, d, step=(0, 0, 0): (np.floor(p / 180).astype(np.int64) + step + 500) @ np.array([1, 1009, 1009 ** 2]) * 6 + np.abs(d).argmax(1) * 2 + (d[np.arange(len(d)), np.abs(d).argmax(1)] > 0)
    there = np.unique(code(np.einsum('ij,ijk->ik', w, tri[k]), m))
    k, w, _ = points(new, 150.)
    have = np.unique(code(np.einsum('ij,ijk->ik', w, new[k]), n[k]))  # a wall whose other side is new as well needs none
    out, has = np.zeros(len(new), bool), np.zeros(len(new), bool)
    for x in (-1, 0, 1):
        for y in (-1, 0, 1):
            for z in (-1, 0, 1):
                out |= np.isin(code(new.mean(1), -n, (x, y, z)), there)
                has |= np.isin(code(new.mean(1), -n, (x, y, z)), have)
    return out & ~has


def no_screen(new, n, tri, every):
    """What may be seen from behind: no ceiling, for the game looks down through them (the bottom of a tank is none, it hangs lower than
    a man), and nothing between the game's camera, high up in the south, and ground or a black lid which the original shows from there."""
    m = -np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    m /= np.maximum(np.linalg.norm(m, axis=1), 1e-9)[:, None]
    middle = new.mean(1)
    _, up = highest(middle + [0, 30, 0], tri[m[:, 1] > .9])
    may = (n[:, 1] > -.3) | (up < 1700)
    tri, m = every, -np.cross(every[:, 1] - every[:, 0], every[:, 2] - every[:, 0])
    m = m / np.maximum(np.linalg.norm(m, axis=1), 1e-9)[:, None]
    for way in ((0, 6100, 4200), (0, 1, 0)):  # towards the camera
        way = np.array(way, float) / np.linalg.norm(way)
        side = np.array([1., 0, 0])
        M = np.array([np.cross(way, side), way, side])
        shown = m @ way > .05
        for part in (0, .7):
            for corner in range(3 if part else 1):
                at = middle * (1 - part) + new[:, corner] * part
                hit, deep = highest(at @ M.T, tri[shown] @ M.T)
                free, _ = highest(at @ M.T * [1, -1, 1], (tri[shown] @ M.T) * [1, -1, 1])  # nothing before it in the original
                may &= ~((n @ way < -.05) & (hit >= 0) & (deep > 150) & (m[shown][hit][:, 1] > .9) & (free < 0))
    return may


def lamp_edges(new, tri):
    """Sides of flat things under a ceiling which have no top, frames of lamps: bright lines in the air for the camera above them."""
    n = np.cross(new[:, 1] - new[:, 0], new[:, 2] - new[:, 0])
    area = np.linalg.norm(n, axis=1) / 2
    n = n / np.maximum(area * 2, 1e-9)[:, None]
    _, group = np.unique(together(new), return_inverse=True)
    low, high, every = np.full(group.max() + 1, np.inf), np.full(group.max() + 1, -np.inf), np.bincount(group, area)
    np.minimum.at(low, group, new[:, :, 1].min(1)); np.maximum.at(high, group, new[:, :, 1].max(1))
    top, bottom = np.bincount(group, area * (n[:, 1] > .5)), np.bincount(group, area * (n[:, 1] < -.5))
    flat = (high - low < 300) & (top < .02 * every) & (bottom > .2 * every)
    m = -np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    _, deep = highest(new.mean(1), tri[m[:, 1] > .9 * np.maximum(np.linalg.norm(m, axis=1), 1e-9)])
    return flat[group] & (np.abs(n[:, 1]) <= .5) & (deep > 2200)


def never_seen(new, full, tri, dim):
    """Three kinds of surfaces which Twin Snakes' cameras never show and those of the original do: the sides of a recess in a ceiling, white
    lines in the air when the ceiling is not drawn from above; the mirror image of a room below its shiny floor; and what stands on
    the black lids of the original, which are there to hide the rooms below. full: triangles without holes."""
    n = np.cross(new[:, 1] - new[:, 0], new[:, 2] - new[:, 0])
    n = n / np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
    m = -np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    m = m / np.maximum(np.linalg.norm(m, axis=1), 1e-9)[:, None]
    ground = tri[(m[:, 1] > .7) & ~dim]
    low, high = new.min(1), new.max(1)
    # recesses
    # the original's own lamps under the ceiling face up as well, and are no ground: small, alone, and high above it
    size = np.linalg.norm(np.cross(ground[:, 1] - ground[:, 0], ground[:, 2] - ground[:, 0]), axis=1) / 2
    _, one = np.unique(together(ground), return_inverse=True)
    _, below = highest(ground.mean(1) - [0, 20, 0], ground)
    lamp_ = (np.bincount(one, size)[one] < 2.5e6) & (below > 2000) & (below < 20000)
    _, deep = highest(new.mean(1), ground[~lamp_])
    strip = np.flatnonzero((np.abs(n[:, 1]) < .3) & (high[:, 1] - low[:, 1] < 300) & (deep > 2200) & full)
    top = np.flatnonzero(n[:, 1] > .5)
    covered = lambda i: (((low[top][:, [0, 2]] < high[i][[0, 2]] + 60) & (high[top][:, [0, 2]] > low[i][[0, 2]] - 60)).all(1) & (low[top][:, 1] < high[i, 1] + 60) & (high[top][:, 1] > high[i, 1] - 40)).any()
    k, w, _ = points(tri[np.abs(m[:, 1]) < .5], 120.)
    there = np.einsum('ij,ijk->ik', w, tri[np.abs(m[:, 1]) < .5][k])
    recess = np.zeros(len(new), bool)
    for i in strip:
        if not covered(i):
            near = there[((there > low[i] - 250) & (there < high[i] + 250)).all(1) & (there[:, 1] > low[i, 1] + 30)]  # the wall below it is another thing
            recess[i] = not len(near)
    # below the ground
    inner = np.array([[1, 1, 1], [.9, .05, .05], [.05, .9, .05], [.05, .05, .9]])
    inner = inner / inner.sum(1, keepdims=True)
    p = np.einsum('ij,njk->nik', inner, new).reshape(-1, 3)
    every = lambda a: a.reshape(-1, 4).all(1)
    turn = np.array([1, -1, 1])
    closed_ = np.flatnonzero((n[:, 1] > .9) & full)
    closed = new[closed_]
    _, below = highest(p + [0, 60, 0], tri[m[:, 1] > .7])
    _, above = highest((p - [0, 40, 0]) * turn, ground * turn)
    _, lid_ = highest((p - [0, 40, 0]) * turn, closed * turn)
    mirror = every(below > 20000) & (above.reshape(-1, 4).min(1) < 4000) & (lid_.reshape(-1, 4).min(1) < 4000) & (above.reshape(-1, 4) < 20000).any(1)
    level = (p[:, 1] - 40 + lid_).reshape(-1, 4).min(1)
    middle = new.mean(1)
    cells = {}
    for c in np.round(middle / 60).astype(int):
        cells[tuple(c)] = 1
    twin = np.zeros(len(new), bool)
    for i in np.flatnonzero(mirror):
        x, y, z = np.round((middle[i] * [1, -1, 1] + [0, 2 * level[i], 0]) / 60).astype(int)
        twin[i] = any((x + a, y + b, z + c) in cells for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1))
    if mirror.any() and twin[mirror].mean() < .5:  # a pit, a hatch: that is to be seen
        mirror = mirror & False
    if mirror.any():  # piece by piece: a wall which ends just beside the floor has nothing below it either, and is no image of anything
        where_ = np.flatnonzero(mirror)
        _, piece = np.unique(together(new[where_]), return_inverse=True)
        sure = (np.bincount(piece, twin[where_]) / np.bincount(piece))[piece] > .3
        floor_, much = np.unique(level[where_[sure]].round(-1), return_counts=True)
        floor_ = floor_[(much >= 20) & (much >= .15 * much.sum())]  # and what else lies below such a floor, but no wall which stands on it
        rest = where_[~sure]
        under = ((high[rest, 1][:, None] < floor_[None] + 25) & (high[rest, 1][:, None] > floor_[None] - 6000)).any(1) if len(floor_) else np.zeros(len(rest), bool)
        mirror[rest] = under
        print(f'  floors with a mirror image below: {floor_.tolist()}', flush=True)
    print(f'  {twin.sum()} surfaces below the floor have a twin above it', flush=True)
    flat = np.flatnonzero(n[:, 1] > .9)
    heights = np.unique(level[mirror].round())
    if len(heights) and len(flat):  # every picture of this floor, its plates and lines
        _, below = highest(middle[flat] - [0, 60, 0], new[mirror])
        shiny = flat[(np.abs(middle[flat][:, 1][:, None] - heights[None]).min(1) < 40) & (below < 6000)]
    else:
        shiny = closed_[:0]
    # on black lids
    over = np.zeros(len(new), bool)
    if dim.any():
        far = p.copy(); far[:, 1] = 30000
        up = m[:, 1] > .5
        hit, deep = highest(far, tri[up])
        level = 30000 - deep
        _, floor = highest(np.column_stack([p[:, 0], level - 20, p[:, 2]]), ground)
        on = (hit >= 0) & dim[up][hit] & (p[:, 1] > level - 20) & (p[:, 1] < level + 1500) & (floor > 1500) & (floor < 6000)
        k, w, _ = points(tri[~dim], 200.)
        there = np.einsum('ij,ijk->ik', w, tri[~dim][k])
        for i in np.flatnonzero(every(on)):
            over[i] = not ((there > low[i] - 250) & (there < high[i] + 250)).all(1).any()
    return (recess, mirror, over), shiny


def hangs_alone(new, tri):
    """Beams of cranes and the like, as high above the ground as the game's camera, which the original has not: they came before it."""
    _, group = np.unique(together(new), return_inverse=True)
    low, high = np.full((group.max() + 1, 3), np.inf), np.full((group.max() + 1, 3), -np.inf)
    np.minimum.at(low, group, new.min(1)); np.maximum.at(high, group, new.max(1))
    out = np.zeros(len(new), bool)
    m = -np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    ground = tri[m[:, 1] > .9 * np.maximum(np.linalg.norm(m, axis=1), 1e-9)]
    k, w, _ = points(tri, 200.)
    there = np.einsum('ij,ijk->ik', w, tri[k])
    _, deep = highest(np.stack([(low[:, 0] + high[:, 0]) / 2, low[:, 1], (low[:, 2] + high[:, 2]) / 2], 1), ground)
    for g in np.flatnonzero((deep > 4500) & (deep < 1e9) & (np.ptp(np.stack([low, high]), axis=0).max(1) > 1500)):
        mine = np.flatnonzero(group == g)
        k, w, area = points(new[mine], 250.)
        spot = np.einsum('ij,ijk->ik', w, new[mine][k])
        near = there[((there > low[g] - 700) & (there < high[g] + 700)).all(1)]
        alone = np.ones(len(spot))
        for a in range(0, len(spot), 256):
            if len(near):
                alone[a:a + 256] = ((spot[a:a + 256, None] - near[None]) ** 2).sum(2).min(1) > 600 ** 2
        if (alone * area).sum() > .7 * area.sum():
            out[mine] = True
    return out


def in_the_way(new, tri):
    """Boxes and barrels of the new room where the original has free ground: Snake would walk through them, for its walls are those
    of the original. What it has about there itself stays, moved a little or not."""
    _, group = np.unique(together(new), return_inverse=True)
    low, high = np.full((group.max() + 1, 3), np.inf), np.full((group.max() + 1, 3), -np.inf)
    np.minimum.at(low, group, new.min(1)); np.maximum.at(high, group, new.max(1))
    size = high - low
    m = -np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    m = m / np.maximum(np.linalg.norm(m, axis=1), 1e-9)[:, None]
    ground, upright = tri[m[:, 1] > .9], tri[np.abs(m[:, 1]) < .7]
    k, w, _ = points(upright, 150.)
    there = np.einsum('ij,ijk->ik', w, upright[k])
    k, w, _ = points(tri, 200.)
    every = np.einsum('ij,ijk->ik', w, tri[k])
    grid = np.array([[x, y, z] for x in (.2, .5, .8) for y in (.3, .7) for z in (.2, .5, .8)])
    those = np.flatnonzero((size[:, [0, 2]].max(1) < 4000) & (size[:, [0, 2]].min(1) > 300) & (size[:, 1] > 250) & (size[:, 1] < 4000))
    drop = np.zeros(len(low), bool)
    for g in those:
        p = low[g] + grid * size[g]
        _, deep = highest(np.column_stack([p[:, 0], np.full(len(p), low[g, 1] + 60), p[:, 2]]), ground)
        near = there[((there > low[g] - 400) & (there < high[g] + 400)).all(1)]
        away = np.full(len(p), 1e9)
        if len(near):
            away = np.sqrt(((p[:, None] - near[None]) ** 2).sum(2).min(1))
        if ((deep < 1900) & (away > 380)).mean() <= .7:
            continue
        # The canvas of a truck is hollow: what counts is whether the original has a surface about where this one's are, its ground aside.
        own = new[group == g]
        k_, w_, area_ = points(own, 200.)
        spot = np.einsum('ij,ijk->ik', w_, own[k_])
        near = every[((every > low[g] - 400) & (every < high[g] + 400)).all(1) & (every[:, 1] > low[g, 1] + 120)]
        close = np.array([(((near - s) ** 2).sum(1) < 350 ** 2).any() for s in spot]) if len(near) else np.zeros(len(spot), bool)
        drop[g] = (close * area_).sum() < .5 * area_.sum()
    return drop[group]


def before_cameras(new, n, clear, tri, eyes, strict=False):
    """Surfaces which take a fifth or more of a film's or the game's picture where the original shows something farther, and which it has not
    in any form about there: its camera flies through rock and walls. The whole of such a surface. Where the original shows nothing at all, the
    new wall is welcome. strict: also what the original has about there, for the backs which we add."""
    out = np.zeros(len(new), bool)
    if not DOWN or not len(eyes):
        return out
    mine = np.flatnonzero(~clear)
    x, y = (a.reshape(-1, 1) for a in np.meshgrid(np.linspace(-.48, .48, 11), np.linspace(-.27, .27, 7)))
    right = np.cross([0, 1., 0], eyes[:, 3:])
    right /= np.maximum(np.linalg.norm(right, axis=1), 1e-6)[:, None]
    up = np.cross(eyes[:, 3:], right)
    way = (eyes[:, None, 3:] + x * right[:, None] + y * up[:, None]).reshape(-1, 3)
    way /= np.linalg.norm(way, axis=1)[:, None]
    start = np.repeat(eyes[:, :3], len(x), 0)
    def look(faces):
        given, far, which = [np.ascontiguousarray(a, float) for a in (start, way, faces)], np.zeros(len(way)), np.full(len(way), -1, np.int64)
        DOWN.look(len(way), given[0].ctypes.data, given[1].ctypes.data, len(faces), given[2].ctypes.data, far.ctypes.data, which.ctypes.data)
        return far, which
    m = -np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    m /= np.maximum(np.linalg.norm(m, axis=1), 1e-9)[:, None]
    k, w, _ = points(tri, 200.)
    there, facing = np.einsum('ij,ijk->ik', w, tri[k]), m[k]
    group = np.column_stack([np.round(n * 4), np.round((new[:, 0] * n).sum(1) / 60), together(new)]).astype(int)
    _, group = np.unique(group, axis=0, return_inverse=True)
    # Only what hangs together within its plane: two walls of one house in line with each other are two walls, and one of them stands before no camera.
    apart = new + np.stack([group.ravel() * 2e5, np.zeros(len(new)), np.zeros(len(new))], 1)[:, None]
    _, group = np.unique(together(apart), return_inverse=True)
    group = group.ravel()
    old, _ = look(tri[:, [0, 2, 1]])
    for _ in range(4):  # behind the first there can be another
        left = mine[~out[mine]]
        far, which = look(new[left])
        bad = (far < old * .6 - 150) & (old < 25000) & (which >= 0)
        share = bad.reshape(len(eyes), -1).mean(1)
        bad &= np.repeat(share > .2, len(x))
        if not bad.any():
            break
        camera = np.repeat(np.arange(len(eyes)), len(x))[bad]
        hit = group[left[which[bad]]]
        pair, rays = np.unique(np.column_stack([camera, hit]), axis=0, return_counts=True)
        done = False
        for g in np.unique(pair[rays >= 5, 1]):
            own = np.flatnonzero(group == g)
            spot = (start[bad] + way[bad] * far[bad][:, None])[hit == g]
            near = there[(facing @ n[own[0]] > .6) & ((there > spot.min(0) - 450) & (there < spot.max(0) + 450)).all(1)]
            some = spot[np.linspace(0, len(spot) - 1, min(len(spot), 60)).astype(int)]
            if not strict and len(near) and (((some[:, None] - near[None]) ** 2).sum(2).min(1) < 450 ** 2).mean() > .3:
                continue  # the original has it too, a little aside
            out[own] = done = True
        if not done:
            break
    return out


def tops_of_walls(new, n, tri, eyes):
    """The upper edge of a wall, as high as the ceiling, floats before the room as a bar when the camera stands outside: walls and ceiling are
    not drawn from there. Where the original has none and it covers something of the original."""
    out = np.zeros(len(new), bool)
    if not DOWN or not len(eyes):
        return out
    m = -np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    m /= np.maximum(np.linalg.norm(m, axis=1), 1e-9)[:, None]
    ground = tri[m[:, 1] > .7]
    flat = np.flatnonzero(n[:, 1] > .9)
    edge = np.linalg.norm(new[flat] - np.roll(new[flat], 1, 1), axis=2).max(1)
    area = np.linalg.norm(np.cross(new[flat][:, 1] - new[flat][:, 0], new[flat][:, 2] - new[flat][:, 0]), axis=1)
    p = new[flat].mean(1)
    _, deep = highest(p + [0, 400, 0], ground)  # the original's nearest surface there
    own = flat[(area / np.maximum(edge, 1) < 800) & (deep > 3200)]
    k, w, _ = points(ground, 200.)
    there = np.einsum('ij,ijk->ik', w, ground[k])
    low, high = new.min(1), new.max(1)
    own = np.array([i for i in own if not ((there > low[i] - 300) & (there < high[i] + 300)).all(1).any()], int)
    if not len(own):
        return out
    x, y = (a.reshape(-1, 1) for a in np.meshgrid(np.linspace(-.48, .48, 9), np.linspace(-.27, .27, 41)))
    right = np.cross([0, 1., 0], eyes[:, 3:])
    right /= np.maximum(np.linalg.norm(right, axis=1), 1e-6)[:, None]
    way = (eyes[:, None, 3:] + x * right[:, None] + y * np.cross(eyes[:, 3:], right)[:, None]).reshape(-1, 3)
    way = np.ascontiguousarray(way / np.linalg.norm(way, axis=1)[:, None])
    start = np.ascontiguousarray(np.repeat(eyes[:, :3], len(x), 0))
    def look(faces):
        faces, far, which = np.ascontiguousarray(faces, float), np.zeros(len(way)), np.full(len(way), -1, np.int64)
        DOWN.look(len(way), start.ctypes.data, way.ctypes.data, len(faces), faces.ctypes.data, far.ctypes.data, which.ctypes.data)
        return far, which
    far, which = look(new[own])
    old, on = look(tri[:, [0, 2, 1]])
    bad = (which >= 0) & (on >= 0) & (old < 25000) & (far < old * .85 - 200)
    group = together(new[own])
    hit, rays = np.unique(group[which[bad]], return_counts=True)
    out[own[np.isin(group, hit[rays >= 3])]] = True
    return out


def lost(q, new, keep, may, small, renewed, eyes):
    """The last check of a room: faces of the original which its cameras show and where the finished room has nothing until much farther. All
    the rules above can take a thing away and none put in its place. A small thing comes back as a whole, and one which has a new body only if
    hardly anything of that is there: a crate which stands a little aside is no lost crate, and scraps of the old one stuck out of it."""
    if not DOWN or not len(eyes):
        return []
    x, y = (a.reshape(-1, 1) for a in np.meshgrid(np.linspace(-.48, .48, 25), np.linspace(-.27, .27, 15)))
    right = np.cross([0, 1., 0], eyes[:, 3:])
    right /= np.maximum(np.linalg.norm(right, axis=1), 1e-6)[:, None]
    way = (eyes[:, None, 3:] + x * right[:, None] + y * np.cross(eyes[:, 3:], right)[:, None]).reshape(-1, 3)
    way = np.ascontiguousarray(way / np.linalg.norm(way, axis=1)[:, None])
    start = np.ascontiguousarray(np.repeat(eyes[:, :3], len(x), 0))
    def look(faces):
        faces, far, which = np.ascontiguousarray(faces, float), np.zeros(len(way)), np.full(len(way), -1, np.int64)
        DOWN.look(len(way), start.ctypes.data, way.ctypes.data, len(faces), faces.ctypes.data, far.ctypes.data, which.ctypes.data)
        return far, which
    turned = lambda a: np.concatenate([a[:, [0, 2, 1]], a[:, [0, 3, 2]]])
    old, on = look(turned(q))
    now, _ = look(np.concatenate([new, turned(q[sorted(keep)])]))
    seen_ = (on >= 0) & (old < 20000)
    gone = seen_ & (now > old + 700)
    face = on % len(q)
    rays, bad = np.bincount(face[seen_], minlength=len(q)), np.bincount(face[gone], minlength=len(q))
    back = set(np.flatnonzero((bad >= 5) & (bad > .6 * rays)).tolist()) - set(renewed)
    for own in small:
        if bad[own].sum() >= 8 and bad[own].sum() > (.85 if renewed & set(own.tolist()) else .5) * rays[own].sum():
            back |= set(own.tolist())
    return sorted(i for i in back if may[i] and i not in keep)


def close_to_cameras(new, n, tri, eyes, reach=2000):
    """Backs which we would add right before a camera of a film, however thin: a window sill lay across Otacon as a brown bar. Not where the
    original has something about as near."""
    out = np.zeros(len(new), bool)
    if not DOWN or not len(eyes) or not len(new):
        return out
    w = np.array([[1, 1, 1], [.8, .1, .1], [.1, .8, .1], [.1, .1, .8], [.45, .45, .1], [.1, .45, .45], [.45, .1, .45]])
    w /= w.sum(1, keepdims=True)
    p = np.einsum('ij,njk->nik', w, new)
    old = np.ascontiguousarray(tri[:, [0, 2, 1]], float)
    for e in eyes:
        own = np.flatnonzero((~out) & (((new.mean(1) - e[:3]) ** 2).sum(1) < (reach + 1500) ** 2) & (((e[:3] - new[:, 0]) * n).sum(1) > 0))
        if not len(own):
            continue
        way = e[3:] / np.linalg.norm(e[3:])
        right = np.cross([0, 1., 0], way)
        right /= max(np.linalg.norm(right), 1e-6)
        d = p[own].reshape(-1, 3) - e[:3]
        ahead = d @ way
        far = np.linalg.norm(d, axis=1)
        seen_ = (ahead > 20) & (np.abs(d @ right) < .55 * ahead) & (np.abs(d @ np.cross(way, right)) < .32 * ahead) & (far < reach)
        k = np.flatnonzero(seen_)
        if not len(k):
            continue
        start, dirs = np.ascontiguousarray(np.repeat(e[None, :3], len(k), 0)), np.ascontiguousarray(d[k] / far[k][:, None])
        there, which = np.zeros(len(k)), np.full(len(k), -1, np.int64)
        DOWN.look(len(k), start.ctypes.data, dirs.ctypes.data, len(old), old.ctypes.data, there.ctypes.data, which.ctypes.data)
        there[which < 0] = 1e9
        out[own[np.unique(k[there > far[k] * 1.25 + 120] // len(w))]] = True
    return out


def standing_low(new, n, tri):
    """Low things with ground of the original on both sides, railings: seen from there as well, and too low to hide a room."""
    own = np.flatnonzero(np.abs(n[:, 1]) < .5)
    out = np.zeros(len(new), bool)
    if not len(own):
        return out
    group = together(new[own])
    _, group = np.unique(group, return_inverse=True)
    low, high = np.full(group.max() + 1, np.inf), np.full(group.max() + 1, -np.inf)
    np.minimum.at(low, group, new[own][:, :, 1].min(1)); np.maximum.at(high, group, new[own][:, :, 1].max(1))
    own = own[(high - low)[group] < 1500]
    m = -np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    ground = tri[m[:, 1] > .9 * np.maximum(np.linalg.norm(m, axis=1), 1e-9)]
    good = np.ones(len(own), bool)
    middle, foot = new[own].mean(1), new[own][:, :, 1].min(1)
    for side in (450, -450):
        _, deep = highest(np.stack([middle[:, 0] + n[own, 0] * side, foot + 700, middle[:, 2] + n[own, 2] * side], 1), ground)
        good &= deep < 1900
    out[own[good]] = True
    return out


def before_new(q, those, over, new, reach=900):
    """Which of these walls of the original stand before a new one: one of them is enough. Slanting ones, cliffs, count as well."""
    n = -np.cross(q[:, 2] - q[:, 0], q[:, 3] - q[:, 1])
    n = n / np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
    roof, out = set(np.asarray(over).tolist()), set()
    inner = np.array([[.25, .25, .25, .25], [.7, .1, .1, .1], [.1, .7, .1, .1], [.1, .1, .7, .1], [.1, .1, .1, .7]])
    those = [i for i in those if i not in roof and abs(n[i, 1]) < .87]
    turned = np.cross(new[:, 1] - new[:, 0], new[:, 2] - new[:, 0])
    turned /= np.maximum(np.linalg.norm(turned, axis=1), 1e-9)[:, None]
    flat = np.arctan2(n[:, 2], n[:, 0])
    for turn in range(8):
        way = np.array([np.cos(turn * np.pi / 4), 0, np.sin(turn * np.pi / 4)])
        side = np.array([-way[2], 0, way[0]])
        M = np.array([side, way, [0, 1., 0]])
        own = [i for i in those if round(flat[i] / (np.pi / 4)) % 8 == turn]
        if own:
            _, deep = highest((np.einsum('ij,njk->nik', inner, q[own]).reshape(-1, 3) + way * 150) @ M.T, new[turned @ way > .2] @ M.T)
            out |= {i for i, g in zip(own, (deep.reshape(-1, 5) < reach).sum(1) >= 4) if g}
    return out


def whole(q, old, replaced, keep, over, new, spots, ways, reach=900):
    """A thing is the original's or the new one, never both: half a forklift of each stood by the lift. A thing which the new room has
    in some shape goes as a whole, one it has not stays as a whole. Of what is no thing, walls, only that stays behind which there is nothing new."""
    n = -np.cross(q[:, 2] - q[:, 0], q[:, 3] - q[:, 1])
    area = np.linalg.norm(n, axis=1) / 2
    n = n / np.maximum(area * 2, 1e-9)[:, None]
    mine = np.isin(old.owner, replaced)
    # the ground: something rises from its edges. The top of a crate is no ground.
    corner = np.unique(np.round(q.reshape(-1, 3) / 4).astype(int), axis=0, return_inverse=True)[1].reshape(-1, 4)
    edges = {}
    for i in np.flatnonzero(mine):
        for k in range(4):
            e = tuple(sorted((corner[i, k], corner[i, (k + 1) % 4])))
            if e[0] != e[1]:
                edges.setdefault(e, []).append(i)
    top, ground = q[:, :, 1].max(1), np.zeros(len(q), bool)
    for them in edges.values():
        for i in them:
            if n[i, 1] > .9 and any(top[j] > top[i] + 150 for j in them if j != i):
                ground[i] = True
    ground |= (n[:, 1] > .9) & (area > 4e6)
    ground |= (n[:, 1] < -.9)  # and no ceilings
    free = np.flatnonzero(mine & ~ground)
    if not len(free):
        return keep, set()
    group = np.full(len(q), -1)
    group[free] = together(np.concatenate([q[free][:, [0, 1, 2]], q[free][:, [0, 2, 3]]]))[:len(free)]
    pair = np.concatenate([group[free][:, None], old.owner[free][:, None]], 1)
    things = {}
    for i, g in zip(free, map(tuple, pair)):
        things.setdefault(g, []).append(i)
    small = {}
    for g, own in things.items():
        size = np.ptp(q[own].reshape(-1, 3), axis=0)
        flat = np.sort(size)[0] < 60  # paint, a sign
        slim = np.sort(size)[1] < 900 and np.sort(size)[2] > 1500  # a pipe, a beam: however long
        if slim or max(size[0], size[2]) < 7000 and size[1] < 6000 and not flat and len(own) >= 3:
            small[g] = np.array(own)
    old.small = list(small.values())
    # what of the new room is no wall or floor of the original's
    inside = np.zeros(len(q), bool)
    for own in small.values():
        inside[own] = True
    k, w, _ = points(np.concatenate([q[~inside][:, [0, 1, 2]], q[~inside][:, [0, 2, 3]]]), 200.)
    rest = np.concatenate([q[~inside][:, [0, 1, 2]], q[~inside][:, [0, 2, 3]]])
    at, way = np.einsum('ij,ijk->ik', w, rest[k]), np.concatenate([n[~inside]] * 2)[k]
    known = planes(at, way, True)
    cells = planes(spots, ways)
    other = np.ones(len(spots), bool)
    for (on, c), (_, d) in zip(cells, known):
        other[on] = ~np.isin(c, d)
    stays, count, renewed = set(keep), [0, 0, 0], set()
    for own in small.values():
        kept = np.isin(own, keep)
        box = q[own].reshape(-1, 3)
        low, high = box.min(0), box.max(0)
        near = spots[((spots > low - 700) & (spots < high + 700)).all(1) & other]
        foot = low[1] + 60 if high[1] - low[1] > 200 else low[1] - 1000
        near = near[near[:, 1] > foot]
        k, w, a = points(np.concatenate([q[own][:, [0, 1, 2]], q[own][:, [0, 2, 3]]]), 200.)
        p = np.einsum('ij,ijk->ik', w, np.concatenate([q[own][:, [0, 1, 2]], q[own][:, [0, 2, 3]]])[k])
        a = a * (p[:, 1] > foot)
        d = np.full(len(p), 1e9)
        for c in range(0, len(p), 500):
            if len(near):
                d[c:c + 500] = np.sqrt(((p[c:c + 500, None] - near[None]) ** 2).sum(2).min(1))
        there = (a * (d < 600)).sum() / max(a.sum(), 1)
        if there > .45 or kept.mean() <= .35:
            stays -= set(own.tolist())
            if there > .45:
                renewed |= set(own.tolist())
            count[0] += bool(kept.any())
        else:
            whole_ = [int(i) for i in own if old.tex.get(old.ids[i]) is not None]
            count[1] += not kept.all()
            stays.update(whole_)
    before = before_new(q, [i for i in stays if not inside[i]], over, new, reach)
    stays -= before
    count[2] = len(before)
    print(f'  things: {count[0]} which were in part the original\'s are new, {count[1]} stay whole; {count[2]} faces of old walls before new ones go', flush=True)
    return sorted(stays), renewed


def facing_(t):
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)


def build(stage, scripts, cache, discs, state):
    if stage not in TILES:
        how = STAGES[stage]
        return dress(stage, how, Original(scripts, cache, state, how.get('zones', ())), discs)
    chunks, pictures = [], {}
    for assets, fixed in TILES[stage]:
        try:
            old = Original(scripts, cache, state, tiles=assets)
        except SystemExit:
            print(f'{stage} {assets[0]}: not in this state, stays the original', flush=True)
            continue
        own, seen_ = dress(f'{stage} {assets[0]}', dict(of=[], fixed=fixed, swap=TILE_SWAP.get((stage, assets[0]), ())), old, discs)
        chunks += own
        pictures.update(seen_)
    return chunks, pictures


def above(V, UV, F, T, level):
    """Only what lies above a height; triangles across it are cut there. Also how many triangles there are up to each one of before."""
    V, UV, out, kinds, made = list(V), list(UV), [], [], np.zeros(len(F) + 1, int)
    for i, (f, t) in enumerate(zip(F, T)):
        up = [V[k][1] >= level for k in f]
        if all(up):
            out.append(list(f)); kinds.append(t)
        elif any(up):
            corners = []
            for a, b in zip(f, np.roll(f, -1)):
                if V[a][1] >= level:
                    corners.append(a)
                if (V[a][1] >= level) != (V[b][1] >= level):
                    s = (level - V[a][1]) / (V[b][1] - V[a][1])
                    V.append(np.asarray(V[a]) + s * (np.asarray(V[b]) - V[a])); UV.append(np.asarray(UV[a]) + s * (np.asarray(UV[b]) - UV[a]))
                    corners.append(len(V) - 1)
            for k in range(1, len(corners) - 1):
                out.append([corners[0], corners[k], corners[k + 1]]); kinds.append(t)
        made[i + 1] = len(out)
    return np.array(V, float), np.array(UV, float), np.array(out), kinds, made


def with_gap(V, UV, F, T, low, high):
    """A railing which runs on where the original's has a gap: what lies in the box goes, cut along x at both of its ends, which are closed."""
    V, UV, out, kinds, made, ends = list(V), list(UV), [], [], np.zeros(len(F) + 1, int), {0: [], 1: []}

    def cut(poly, at, side):
        """The part of a polygon beyond x = at (side 1) or before it (side -1), and its corners on the cut."""
        kept, on = [], []
        for a, b in zip(poly, poly[1:] + poly[:1]):
            here, there = side * (V[a][0] - at) >= 0, side * (V[b][0] - at) >= 0
            if here:
                kept.append(a)
            if here != there:
                s = (at - V[a][0]) / (V[b][0] - V[a][0])
                V.append(np.asarray(V[a]) + s * (np.asarray(V[b]) - V[a])); UV.append(np.asarray(UV[a]) + s * (np.asarray(UV[b]) - UV[a]))
                kept.append(len(V) - 1); on.append(len(V) - 1)
        return kept, on

    for i, (f, t) in enumerate(zip(F, T)):
        p = np.array([V[k] for k in f])
        if (p[:, 1:] > low[1:]).all() and (p[:, 1:] < high[1:]).all() and p[:, 0].max() > low[0] and p[:, 0].min() < high[0]:
            for end, (at, side) in enumerate(((low[0], -1), (high[0], 1))):
                kept, on = cut([int(k) for k in f], at, side)
                for k in range(1, len(kept) - 1):
                    out.append([kept[0], kept[k], kept[k + 1]]); kinds.append(t)
                if len(on) == 2:
                    ends[end].append((on, t))
        else:
            out.append([int(k) for k in f]); kinds.append(t)
        made[i + 1] = len(out)
    closed = 0
    for cuts in ends.values():  # each bar's own outline
        spots, bars = {}, {}
        for on, _ in cuts:
            a, b = (tuple(np.round(V[k][1:]).astype(int)) for k in on)
            spots.setdefault(a, a), spots.setdefault(b, b)
            find = lambda x: x if spots[x] == x else find(spots[x])
            spots[find(b)] = find(a)
        for on, t in cuts:
            bars.setdefault(find(tuple(np.round(V[on[0]][1:]).astype(int))), []).append((on, t))
        for own in bars.values():
            ring = {tuple(np.round(V[k][1:]).astype(int)): k for on, _ in own for k in on}
            at = np.array([V[k][1:] for k in ring.values()])
            turn_ = np.argsort(np.arctan2(*(at - at.mean(0)).T))
            ring = [list(ring.values())[k] for k in turn_]
            for k in range(1, len(ring) - 1):
                out += [[ring[0], ring[k], ring[k + 1]], [ring[0], ring[k + 1], ring[k]]]; kinds += [own[0][1]] * 2
                closed += 1
    return np.array(V, float), np.array(UV, float), np.array(out), kinds, made, closed


def less_worn(a):
    """Dark paint worn down to cream along its edges: the bare spots only a little lighter than the paint."""
    c = a[..., :3].astype(float)
    dark = np.median(c[:, a.shape[1] // 3:a.shape[1] * 2 // 3].reshape(-1, 3), axis=0)
    bare = np.clip((c @ [.3, .5, .2] - 38) / 60, 0, 1)[..., None]
    a = a.copy()
    a[..., :3] = np.clip(c * (1 - bare) + (dark * 1.35 + c * .1) * bare, 0, 255).astype(np.uint8)
    return a


def wet(image):
    """A puddle without the dry floor around it."""
    w, h, px, more = image
    a = np.frombuffer(px, np.uint8).reshape(h, w, 4).copy()
    dark = np.clip((92 - a[..., :3].mean(2)) / 30, 0, 1)
    for _ in range(3):  # what shines in the middle belongs to the water
        for axis in (0, 1):
            dark = np.mean([np.roll(dark, k, axis) for k in range(-6, 7)], 0)
    a[..., 3] = (a[..., 3] * np.clip(dark * 1.7 - .25, 0, 1)).astype(np.uint8)
    return w, h, a.tobytes(), more


def shining(P, U, water, floors):
    """A puddle one looks into: one picture of the dry floor and the water, see-through where it is wet. P: its triangles, U: their places on
    the picture of the water; floors: triangles of the floor around with their tiles and the way from (x, z, 1) to a place on them; each spot
    has the one it is nearest to. Gives the picture and the triangles' places on it."""
    low, high = P[..., [0, 2]].min((0, 1)), P[..., [0, 2]].max((0, 1))
    wide, deep = high - low
    w, h = (512, max(64, int(512 * deep / wide / 32) * 32)) if wide >= deep else (max(64, int(512 * wide / deep / 32) * 32), 512)
    z, x = np.mgrid[0:h, 0:w]
    at = np.column_stack([low[0] + (x.ravel() + .5) / w * wide, low[1] + (z.ravel() + .5) / h * deep, np.ones(w * h)])
    out = np.zeros((w * h, 4))

    def look(picture, uv):
        a = np.frombuffer(picture[2], np.uint8).reshape(picture[1], picture[0], 4).astype(float)
        p = uv * [picture[0], picture[1]] - .5
        i, s = np.floor(p).astype(int), (p - np.floor(p))
        get = lambda dx, dy: a[(i[:, 1] + dy) % picture[1], (i[:, 0] + dx) % picture[0]]
        return (get(0, 0) * (1 - s[:, :1]) + get(1, 0) * s[:, :1]) * (1 - s[:, 1:]) + (get(0, 1) * (1 - s[:, :1]) + get(1, 1) * s[:, :1]) * s[:, 1:]

    def away(p):
        """How far each spot is from this triangle."""
        c, d = p[:, [0, 2]], np.roll(p[:, [0, 2]], -1, 0) - p[:, [0, 2]]
        s = np.clip(np.einsum('nkj,kj->nk', at[:, None, :2] - c, d) / np.maximum((d * d).sum(1), 1e-9), 0, 1)
        far = np.linalg.norm(at[:, None, :2] - c - s[..., None] * d, axis=2).min(1)
        side = np.cross(d[None], at[:, None, :2] - c)
        far[(side > 0).all(1) | (side < 0).all(1)] = 0
        return far

    nearest = np.argmin([away(p) for p, _, _ in floors], 0)
    floor_ = np.zeros((w * h, 3))
    for i, (_, tile, plane) in enumerate(floors):
        if (nearest == i).any():
            floor_[nearest == i] = look(tile, at[nearest == i] @ plane)[:, :3]
    wet_ = np.zeros((w * h, 4))
    for p, u in zip(P, U):
        share = at @ np.linalg.inv(np.column_stack([p[:, [0, 2]], np.ones(3)]))
        inside = (share > -1e-3).all(1)
        wet_[inside] = look(water, np.clip(share[inside] @ u, .002, .998))
    cover = wet_[:, 3:] / 255
    out[:, :3] = floor_ * (1 - cover) + wet_[:, :3] * cover
    # The picture is dark in the damp rim and bright in the water: what the rim goes round is the water.
    rim = np.pad(cover.reshape(h, w) > .45, 1, constant_values=False)
    out_there = np.zeros_like(rim)
    out_there[[0, -1]] = out_there[:, [0, -1]] = True
    while True:
        more = out_there | np.roll(out_there, 1, 0) | np.roll(out_there, -1, 0) | np.roll(out_there, 1, 1) | np.roll(out_there, -1, 1)
        more &= ~rim
        if (more == out_there).all():
            break
        out_there = more
    core = np.pad((~out_there)[1:-1, 1:-1].astype(float), 40, mode='edge')
    for _ in range(3):  # softly from the rim inwards
        for axis in (0, 1):
            total = np.cumsum(np.concatenate([np.zeros_like(core.take([0], axis)), core], axis), axis)
            size = core.shape[axis]
            a_, b_ = np.clip(np.arange(size) - 9, 0, size), np.clip(np.arange(size) + 10, 0, size)
            core = (total.take(b_, axis) - total.take(a_, axis)) / (b_ - a_).reshape((-1, 1) if axis == 0 else (1, -1))
    core = np.clip((core[40:-40, 40:-40].ravel() - .62) / .36, 0, 1)
    core = core * core * (3 - 2 * core)
    out[:, :3] += (np.array([20, 24, 26]) - out[:, :3]) * .8 * core[:, None]
    out[:, 3] = 255 - 148 * core  # never below 107: the floor counts as there
    places_ = (P[..., [0, 2]] - low) / (high - low)
    return (w, h, out.round().astype(np.uint8).tobytes(), 0), places_


def cameras(stage):
    """Place and direction of the cameras of this stage's films and of its play (film_cameras.py), beside the cache of the original."""
    file = Path(sys.argv[3]).parent / 'cameras.json' if len(sys.argv) > 3 else Path('none')
    every = json.loads(file.read_text()) if DOWN and file.is_file() else {}
    return np.array(every.get(stage.split()[0], []), float).reshape(-1, 6)


def dress(stage, how, old, discs):
    """One stage or piece: a body for each of the original's models which the new room covers, and the pictures."""
    eyes = cameras(stage)
    both = lambda a: np.concatenate([a[:, [0, 1, 2]], a[:, [0, 2, 3]]])
    V, UV, F, T, images = [], [], [], [], {}
    before = []  # triangles up to the end of each piece
    for model, archive, shift in pieces(how, discs, both(old.quads)):
        images.update({i: wet(a) if i in PUDDLES else a for i, a in tts_model.textures(archive).items()})
        if len(how['of']) > 1:  # rooms which overlap in part: floors of the later ones a hair lower, or they would flicker
            shift = shift - [0, 5 * len(before), 0]
        for g in model.groups:
            left = g['triangles'] if g['textures'][1] not in how.get('less', ()) else []
            if left and g['textures'][1] in how.get('rods', ()):  # long and slanting: only the rods of this picture
                span = np.ptp(np.array([[g['corners'][i]['p'] for i in t] for t in left], float), axis=1)
                left = [t for t, s in zip(left, span) if not (s[1] > 300 and max(s[0], s[2]) > 700)]
            if not left:
                continue
            first = len(V)
            V += [tuple(np.array(c['p']) + shift) for c in g['corners']]
            UV += [c['uv'] for c in g['corners']]
            F += [[first + i for i in t] for t in left]
            T += [(g['textures'][1], bool(g['flags'] & 0x1000), bool(g['flags'] & 0x5000))] * len(left)
        before.append(len(F))
    of_the_room = len(F)
    for name, _ in how.get('things', ()):
        if not name:
            continue
        _, (v, uv, _, tex, *_) = hd_machines.build(name, hd_cast.Cache(*sys.argv[2:4]), discs, hd_cast.picture, lambda *a, **k: b'')
        known = {}
        for t, u, a in zip(v, uv, tex):  # seen from both sides, unlike a room
            a = np.asarray(a)
            if id(a.base if a.base is not None else a) not in known:
                known[id(a.base if a.base is not None else a)] = f'{name} {len(known)}'
                images[known[id(a.base if a.base is not None else a)]] = (a.shape[1], a.shape[0], a.astype(np.uint8).tobytes(), 0)
            first = len(V)
            V += [tuple(c) for c in t]
            UV += [tuple(c) for c in u]
            F += [[first, first + 1, first + 2], [first, first + 2, first + 1]]
            T += [(known[id(a.base if a.base is not None else a)], bool(a[..., 3].min() < 100), False)] * 2
        before.append(len(F))
        print(f'  {name}: {len(v)} triangles, {len(known)} pictures', flush=True)
    skin, skinned = how.get('skin', {}), np.zeros(len(old.quads), bool)
    if skin:  # the original's floor with new pictures
        n = np.cross(old.quads[:, 1] - old.quads[:, 0], old.quads[:, 2] - old.quads[:, 0])
        flat = np.abs(n[:, 1]) > .9 * np.maximum(np.linalg.norm(n, axis=1), 1e-9)
        for i in np.flatnonzero(flat & np.isin(old.ids, list(skin))):
            skinned[i], (picture, size), first = True, skin[old.ids[i]], len(V)
            V += [tuple(p) for p in old.quads[i]]
            UV += [(p[0] / size, p[2] / size) for p in old.quads[i]]
            F += [[first, first + 2, first + 1], [first, first + 3, first + 2]]
            T += [(picture, False, False)] * 2
        print(f'  {skinned.sum()} faces of the original with new pictures', flush=True)
    V, UV, F = np.array(V, float), np.array(UV, float), np.array(F)
    for where in how.get('swap', ()):
        V, UV, F, T = swapped(V, UV, F, T, where)
    if 'bend' in how:
        V = bent(V, F, *how['bend'])
    if 'twice' in how:
        piece, at = together(V[F]), np.array(how['twice'], float)
        near = (np.abs(V[F][:, :, None] - at).max(3) < 12).any((1, 2))
        off = np.isin(piece, piece[near])
        assert near.any() and off.sum() < 1000, f'{near.sum()} triangles at the corner, {off.sum()} in the piece'
        print(f'  {off.sum()} triangles of a thing which stands there twice go', flush=True)
        before = [b - int(off[:b].sum()) for b in before]
        F, T = F[~off], [t for t, o in zip(T, off) if not o]
    if 'rails' in how:  # railings and their posts: a place on one of them, and so all of that picture
        low, high = how['rails']
        here = ((V[F] > low) & (V[F] < high)).all((1, 2))
        top = V[F][:, :, 1].min(1) > (low[1] + high[1]) / 2 + 200
        names = {T[i][0] for i in np.flatnonzero(here & top)}
        rail = np.array([t[0] in names for t in T])
        cells = lambda p: np.floor(p[..., 0] / 120).astype(np.int64) * 100003 + np.floor(p[..., 2] / 120).astype(np.int64)
        k, w, _ = points(V[F][rail], 60.)
        spots = (V[F][rail][k] * w[:, :, None]).sum(1)
        near = np.unique(np.concatenate([cells(spots + [a, 0, b]) for a in (-60, 0, 60) for b in (-60, 0, 60)]))
        thin = np.ptp(V[F][:, :, [0, 2]], axis=1).max(1) < 180
        post = ~rail & thin & np.isin(cells(V[F]), near).all(1) & (V[F][:, :, 1].max(1) < 2300)
        print(f'  {rail.sum()} triangles of railings ({", ".join(f"{n:#x}" for n in sorted(names))}) and {post.sum()} of posts go', flush=True)
        F, T = F[~(rail | post)], [t for t, o in zip(T, rail | post) if not o]
    for low, high in how.get('away', ()):
        off = ((V[F] > low) & (V[F] < high)).all((1, 2)) & ((V[F][:, :, 1].max(1) > 30) | (high[1] < 0))  # the floor stays
        print(f'  {off.sum()} triangles before a film camera go', flush=True)
        F, T = F[~off], [t for t, o in zip(T, off) if not o]
    for low, high in how.get('whole_away', ()):  # whatever lies in there, level with the floor as well
        off = ((V[F] > low) & (V[F] < high)).all((1, 2))
        print(f'  {off.sum()} triangles of a railing go', flush=True)
        F, T, before = F[~off], [t for t, o in zip(T, off) if not o], [b - int(off[:b].sum()) for b in before]
        of_the_room -= int(off[:of_the_room].sum())
    if 'dry' in how:
        was = len(F)
        V, UV, F, T, made = above(V, UV, F, T, how['dry'])
        before, of_the_room = [int(made[min(b, was)]) for b in before], int(made[min(of_the_room, was)])
        print(f'  {was} triangles, {len(F)} of them above the water', flush=True)
    for low, high in how.get('opened', ()):
        was = len(F)
        V, UV, F, T, made, closed = with_gap(V, UV, F, T, np.array(low, float), np.array(high, float))
        before, of_the_room = [int(made[min(b, was)]) for b in before], int(made[min(of_the_room, was)])
        print(f'  a gap in a railing: {was} triangles, now {len(F)}, {closed} of them close its ends', flush=True)
    for low, high in how.get('beyond', ()):  # floors too, where the original has nothing at all
        off = ((V[F] > low) & (V[F] < high)).all((1, 2))
        k_, w_, _ = points(both(old.quads), 200.)
        there = np.einsum('ij,ijk->ik', w_, both(old.quads)[k_])
        there = there[((there > low) & (there < high)).all(1)]  # its walls beside this place do not count
        for i in np.flatnonzero(off):
            q_ = V[F[i]]
            off[i] = not ((there > q_.min(0) - [350, 900, 350]) & (there < q_.max(0) + [350, 900, 350])).all(1).any()
        print(f'  {off.sum()} triangles outside the room go', flush=True)
        F, T, before = F[~off], [t for t, o in zip(T, off) if not o], [b - int(off[:b].sum()) for b in before]
        of_the_room -= int(off[:of_the_room].sum())
    dim = {k_: old.tex.get(k_) is not None and old.picture(k_)[..., :3].max() < 8 for k_ in set(old.ids)}
    dim = np.array([dim[k_] for k_ in old.ids])
    lit_ = both(old.quads[~dim])  # a black lid is no ground
    edge = lamp_edges(V[F], lit_)
    aloft = not skin and 'things' not in how and hangs_alone(V[F], lit_)
    if aloft is not False:
        print(f'  {aloft.sum()} triangles hang high up where the original has nothing', flush=True)
        edge |= aloft
    if dim.any() and not skin:
        t = V[F]
        n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
        _, deep = highest(t.mean(1) + [0, 200, 0], both(old.quads[dim]))
        cover = (n[:, 1] > .7 * np.maximum(np.linalg.norm(n, axis=1), 1e-9)) & (deep < (1200 if how.get('lids') else 400))  # rocks higher than the lids hid the snow behind them
        if how.get('lids'):  # and the rocks which stand on them
            _, foot = highest(np.column_stack([t.mean(1)[:, 0], t[:, :, 1].min(1) + 100, t.mean(1)[:, 2]]), both(old.quads[dim]))
            cover |= (n[:, 1] > .25 * np.maximum(np.linalg.norm(n, axis=1), 1e-9)) & (foot < 200) & (np.ptp(t[:, :, 1], axis=1) < 1200)
        print(f'  {cover.sum()} triangles lie on black lids of the original', flush=True)
        edge |= cover
    if not skin:
        holes_ = {i: (np.frombuffer(images[i][2], np.uint8)[3::4] < 24).mean() > .02 if i in images else False for i in {x[0] for x in T}}
        full_ = np.array([not (x[1] and holes_[x[0]]) for x in T])
        never, shiny = never_seen(V[F], full_, both(old.quads), np.concatenate([dim, dim]))
        shiny = {T[i] for i in shiny if T[i][1] and not holes_[T[i][0]]}  # half see-through, for the mirror image: without it the floor is a plain one
        T = [(x[0], False, False) if x in shiny else x for x in T]
        print(f'  {len(shiny)} pictures of shiny floors are solid now', flush=True)
        for what, off in zip(('sides of recesses in ceilings', 'the mirror image below the floor', 'things on black lids'), never):
            print(f'  {(off & ~edge).sum()} triangles: {what}', flush=True)
            edge |= off
    F, T, before = F[~edge], [t for t, e in zip(T, edge) if not e], [b - int(edge[:b].sum()) for b in before]
    print(f'  {edge.sum()} triangles are edges of lamps under the ceiling, seen from above', flush=True)
    if not skin and not edge.size == 0:
        extra = in_the_way(V[F], lit_) & (np.arange(len(F)) < of_the_room - edge[:of_the_room].sum())
        F, T, before = F[~extra], [t for t, e in zip(T, extra) if not e], [b - int(extra[:b].sum()) for b in before]
        print(f'  {extra.sum()} triangles belong to things which stand where one walks', flush=True)
    if not skin:
        t = V[F]
        n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
        extra = before_cameras(t, n / np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None], np.array([bool(x[1] or x[2]) for x in T]), both(old.quads), eyes)
        tops = tops_of_walls(t, n / np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None], both(old.quads), eyes) & ~extra
        print(f'  {tops.sum()} triangles are tops of walls which float before the room', flush=True)
        extra |= tops
        for low, high in how.get('stands', ()):  # the original has it before the camera as well
            extra &= ~((t > low) & (t < high)).all((1, 2))
        F, T, before = F[~extra], [t for t, e in zip(T, extra) if not e], [b - int(extra[:b].sum()) for b in before]
        print(f'  {extra.sum()} triangles stand before {len(eyes)} cameras of the films and the game', flush=True)
    puddle = [i for i, x in enumerate(T) if x[0] in PUDDLES]
    if puddle:  # the floor beside it goes on below
        t = V[F]
        n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
        ground = np.flatnonzero((n[:, 1] > 1e5) & (n[:, 1] > .95 * np.linalg.norm(n, axis=1)) & np.array([x[0] not in PUDDLES and not x[1] and not x[2] for x in T]))
        glass = [[i for i in puddle if (t[i] > low).all() and (t[i] < high).all()] for low, high in how.get('shines', ())]
        for n_, own in enumerate(glass):
            if not own:
                continue
            level = ground[np.abs(t[ground][:, :, 1].mean(1) - t[own][:, :, 1].mean()) < 40]
            by = [k for k in level if (t[k].max(0) > t[own].min((0, 1)) - 300)[[0, 2]].all() and (t[k].min(0) < t[own].max((0, 1)) + 300)[[0, 2]].all()]
            floors = [(t[k], images[T[k][0]], np.linalg.solve(np.column_stack([t[k][:, [0, 2]], np.ones(3)]), UV[F[k]])) for k in by]
            name = f'mirror {n_}'
            images[name], places_ = shining(t[own], UV[F[own]], images[T[own[0]][0]], floors)
            for i, p in zip(own, places_):
                first = len(V)
                V, UV = np.concatenate([V, t[i]]), np.concatenate([UV, p])
                F[i], T[i] = [first, first + 1, first + 2], (name, True, True)
            print(f'  a puddle one looks into: {len(own)} triangles, picture {images[name][:2]}', flush=True)
        puddle = [i for i in puddle if not any(i in own for own in glass)]
        for i in puddle:
            level = ground[np.abs(t[ground][:, :, 1].mean(1) - t[i][:, 1].mean()) < 40]
            if not len(level):
                continue
            near = level[np.maximum(np.maximum(t[level].min(1) - t[i].max(0), t[i].min(0) - t[level].max(1)), 0)[:, [0, 2]].sum(1).argmin()]
            flat = np.column_stack([t[near][:, [0, 2]], np.ones(3)])
            first = len(V)
            V = np.concatenate([V, t[i] - [0, 4, 0]])
            UV = np.concatenate([UV, np.column_stack([t[i][:, [0, 2]], np.ones(3)]) @ np.linalg.solve(flat, UV[F[near]])])
            F, T = np.concatenate([F, [[first, first + 1, first + 2]]]), T + [T[near]]
        print(f'  floor below {len(puddle)} triangles of puddles', flush=True)
    # what shines there is drawn a second time with a black picture: only for Twin Snakes' own light
    def bare(ident):
        w, h, px, _ = images.get(ident) or (1, 1, bytes(4), 0)
        return w * h <= 64 and np.frombuffer(px, np.uint8).reshape(-1, 4)[:, :3].max() < 8
    black = np.array([bare(t[0]) for t in T])
    layer = np.array([t[2] for t in T])
    out = np.zeros(len(F), bool)
    out[black] = resting(V[F][black], V[F][~black & ~layer], 15)
    solid, number = ~black & ~layer, np.searchsorted(before, np.arange(len(F)), side='right')
    for n in range(1, len(before)):  # where two pieces have the same surface, one is enough: they would flicker
        own = np.flatnonzero(solid & (number == n))
        if len(own):
            out[own] = resting(V[F][own], V[F][solid & (number < n) & ~out], 2)
    # Black lids cover what its cameras never see, and some ceilings can be seen from above. The original shows what is below:
    # its camera looks into the rooms from there. The top of a lid is all that goes; from inside, nothing changes.
    t = V[F]
    up = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    lids = np.flatnonzero((up[:, 1] > .5 * np.maximum(np.linalg.norm(up, axis=1), 1e-9)) & ~out)
    t, dark = t[lids], black[lids]
    q = both(old.quads)
    n = -np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])
    floor = np.flatnonzero(n[:, 1] > .5 * np.linalg.norm(n, axis=1))
    shade = np.array([old.picture(i)[..., :3].mean() for i in old.ids] * 2) * both(old.light).mean((1, 2)) / 128
    w = np.array([[1, 1, 1], [4, 1, 1], [1, 4, 1], [1, 1, 4]], float)
    w /= w.sum(1, keepdims=True)
    top = np.einsum('ij,njk->nik', w, t).reshape(-1, 3)
    hit, deep = highest(top + [0, 700, 0], q[floor])  # what the original has a little above counts as well
    seen_below = (hit >= 0) & (shade[floor][hit] > 3)
    count = (seen_below & (deep > np.where(np.repeat(dark, 4), 1000, 2700))).reshape(-1, 4).sum(1)
    level = ((hit >= 0) & (deep < 1400)).reshape(-1, 4).any(1) & ~dark  # the original has a floor there as well
    shows = (count >= np.where(dark, 2, 3)) & ~level
    if shows.any():  # and the rest of the same roof
        same = np.flatnonzero((count >= 1) & ~level)
        groups = together(t[same])
        shows[same[np.isin(groups, groups[shows[same]])]] = True
    groups = together(t[shows]) if shows.any() else np.zeros(0)
    which = np.flatnonzero(shows)
    for group in np.unique(groups):  # no pipes and beams: they are narrow
        own = which[groups == group]
        wide = np.ptp(t[own][:, :, [0, 2]].reshape(-1, 2), axis=0)
        if wide.min() < 1500 and not dark[own].all():
            shows[own] = False
    out[lids[shows]] = True
    print(f'  left out: {(out & black).sum()} of {black.sum()} black triangles, {(out & ~black).sum()} which hide the floor', flush=True)
    F, T, layer = F[~out], [t for t, o in zip(T, out) if not o], layer[~out]
    lies = np.zeros(len(F), bool)
    lies[layer] = resting(V[F][layer], V[F][~layer], 40)
    share = {}
    for t, l in zip(T, lies):
        share.setdefault(t[:2], []).append(l)
    T = [(*t[:2], np.mean(share[t[:2]]) > .5) for t in T]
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
    for ident, alpha, lying in kinds:
        w, h, px, _ = images.get(ident) or (1, 1, bytes((128, 128, 128, 255)), 0)
        a = np.frombuffer(px, np.uint8).reshape(h, w, 4).copy()
        if not alpha:
            a[..., 3] = 255
        if ident in WORN:
            a = less_worn(a)
        if 'calm' in how:  # dark metal with coloured noise and white frost, lit up to the original's blue floor: garish
            grey_ = a[..., :3].astype(float) @ [.3, .5, .2]
            a[..., :3] = np.clip(grey_[..., None] + (a[..., :3] - grey_[..., None]) * how['calm'], 0, 255).astype(np.uint8)
            if alpha and grey_[a[..., 3] > 60].size and grey_[a[..., 3] > 60].mean() > 150:
                a[..., :3] = (a[..., :3] * .55).astype(np.uint8)
                a[..., 3] = (a[..., 3] * .45).astype(np.uint8)  # frost, no snow
        if alpha and ((a[..., 3] > 24) & (a[..., 3] < 232)).mean() > .04:  # soft edges, glass
            a = a.view(hd_cast.Pane)
            a.lying = lying
        pictures.append(a)

    # the original's colours, as they are seen
    q = old.quads
    tri, lit, uv = both(q), both(old.light), both(old.uv)
    ids = sorted(set(old.ids))
    kind = np.array([ids.index(k) for k in old.ids] * 2)
    k, w, area = points(tri)
    normal = -facing(tri)[k]  # the original winds the other way
    paint = seen([old.picture(i) for i in ids], kind[k], np.einsum('ij,ijk->ik', w, uv[k]))
    light = np.einsum('ij,ijk->ik', w, lit[k])
    where = np.einsum('ij,ijk->ik', w, tri[k])
    solid = area * (paint[:, 3] > 100) * (paint[:, :3].max(1) > 6)  # black lids say nothing about the light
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
    if skin:  # the covered floor replaces nothing but itself
        own = V[F[:len(F) - 2 * skinned.sum()]]
        k3, w3, area3 = points(own, 120.)
        cover, cover_way, *_ = bundled(np.einsum('ij,ijk->ik', w3, own[k3]), facing(own)[k3], area3, area3[:, None])
    where2, normal2, solid2, paint2 = bundled(where2, facing(V[F])[k2], area2 * (paint2[:, 3] > 100) * (paint2[:, :3].max(1) > 6), paint2[:, :3])
    print(f'{stage}: {len(V)} corners, compared at {len(where)} places of the original and {len(where2)} of the new room', flush=True)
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
    V, UV, L, F, T = cut_paint(V, UV, L, F, T)
    if 'wood' in how:  # trees far from everything in the original: the light there is a guess, and one of them was red. They get the usual tint.
        holes = np.isin([kinds.index(x) for x in T], [i for i, a in enumerate(pictures) if kinds[i][1] and (a[..., 3] < 100).mean() > .03])
        c = np.unique(F[holes])
        far = np.empty(len(c))
        for a in range(0, len(c), 256):
            far[a:a + 256] = ((V[c[a:a + 256], None].astype(np.float32) - where[None].astype(np.float32)) ** 2).sum(2).min(1) ** .5
        level = np.maximum(L @ grey, 1)[:, None]
        hue = np.maximum(L / level, .02)
        usual = np.exp(np.median(np.log(hue[c[far < 600]] if (far < 600).any() else hue), 0))
        t = np.clip((far - 600) / 600, 0, 1)[:, None]
        L[c] = np.clip(level[c] * hue[c] ** (1 - t) * usual ** t, 0, 510)
        print(f'  {(t > 0).sum()} corners of trees with the usual tint {usual.round(2).tolist()}', flush=True)
    if 'deep' in how:
        L = np.where((V[:, 1] < how['deep'][0])[:, None], L * how['deep'][1], L)
    which = np.array([kinds.index(x) for x in T])
    # Twin Snakes left out what its cameras never see. There the original's own surfaces stay, as they are.
    gap = how.get('gap', GAP)
    alone = np.ones(len(k))
    if not skin:
        cover, cover_way = where2, normal2
    for a in range(0, len(tri), 512):
        pick = np.flatnonzero((k >= a) & (k < a + 512))
        for part in np.array_split(pick, max(1, len(pick) // 256)):
            p = at_old[part]
            c = np.flatnonzero(((cover > p.min(0) - gap) & (cover < p.max(0) + gap)).all(1))
            if len(c) and DOWN:
                given = [np.ascontiguousarray(x, float) for x in (p, normal_old[part], cover[c], cover_way[c])]
                d = np.zeros(len(p))
                DOWN.nearest(len(p), given[0].ctypes.data, given[1].ctypes.data, len(c), given[2].ctypes.data, given[3].ctypes.data, .4, d.ctypes.data)
                alone[part] = d > gap ** 2
            elif len(c):
                d = ((p[:, None] - cover[c][None]) ** 2).sum(2)
                d[normal_old[part] @ cover_way[c].T < .4] = 1e12  # the back of something is not in its place
                d = d.min(1)
                alone[part] = d > gap ** 2
    share = np.bincount(k, alone, len(tri)) / np.maximum(np.bincount(k, minlength=len(tri)), 1)
    owner = np.concatenate([old.owner] * 2)
    # what the new room does not have stays the original's as a whole: a lift, rails
    bare = np.bincount(owner[k], alone * area, len(old.assets)) / np.maximum(np.bincount(owner[k], area, len(old.assets)), 1)
    replaced = [n for n in range(len(old.assets)) if bare[n] < (.95 if skin else .6)]
    if not replaced:
        raise SystemExit(f'{stage}: the new room covers nothing')
    print('  not covered:', ' '.join(f'{old.assets[n]}:{bare[n]:.2f}{"" if n in replaced else " stays"}' for n in range(len(old.assets))), flush=True)
    # A lift is a model of its own, which moves and is hidden while it is away. The new room has one built in: it must go.
    drop = np.zeros(len(F), bool)
    middle, turned = V[F].mean(1), facing(V[F])
    for n in range(len(old.assets)):
        count = (old.owner == n).sum()
        if n in replaced or not 240 <= count <= 260:
            continue
        box = q[old.owner == n].reshape(-1, 3)
        inside = np.flatnonzero(((middle > box.min(0) - 60) & (middle < box.max(0) + 60)).all(1))
        rest = np.isin(owner[k], replaced) & ((at_old > box.min(0) - 800) & (at_old < box.max(0) + 800)).all(1)
        for a in range(0, len(inside), 500):
            own = inside[a:a + 500]
            d = ((middle[own][:, None] - at_old[rest][None]) ** 2).sum(2) if rest.any() else np.full((len(own), 1), 1e12)
            if rest.any():
                d[turned[own] @ normal_old[rest].T < .5] = 1e12
            drop[own[d.min(1) > 300 ** 2]] = True
        print(f'  {drop.sum()} triangles of the lift {old.assets[n]} left out', flush=True)
    F, which = F[~drop], which[~drop]
    wall = np.abs(facing(tri)[:, 1]) < .5  # a crate can be lower than it was: no old lids in the air
    # a floor only where one would look into nothing
    down = np.flatnonzero(-facing(tri)[:len(q), 1] > .9)
    down = down[(share[down] + share[down + len(q)] > 1.1) & np.isin(old.owner[down], replaced)]
    soft = np.array([lying or isinstance(a, hd_cast.Pane) for (ident, _, lying), a in zip(kinds, pictures)])[which]  # a puddle, a shadow: no floor
    soft &= ~np.array([str(ident).startswith('mirror ') for ident, _, _ in kinds])[which]  # but this one is the floor
    ground = V[F][(facing(V[F])[:, 1] > .5) & ~soft]
    _, deep = highest(q[down].mean(1) + [0, 60, 0], ground)
    wall[down[deep > 1500]] = True
    # Ceilings: Twin Snakes' camera hardly ever looks up, so many are missing. A film of the original does. Seen from above they do not show.
    over = np.flatnonzero((-facing(tri)[:len(q), 1] < -.9) & (q[:, :, 1].min(1) > 1200) & np.isin(old.owner[:len(q)], replaced))
    over = np.array([i for i in over if open_above(q[i], V[F])], int)
    wall[over], share[over] = True, 2
    print(f'  {len(over)} faces of ceilings stay: nothing new there', flush=True)
    if how.get('floors'):  # its floors are the original's
        wall[:] = True
        low_down = (-facing(tri)[:len(q), 1] > .9) & (np.abs(q[:, :, 1]).max(1) < 100)
        share[np.flatnonzero(low_down)] = 2  # a ledge beside it does not replace it
    wall[np.flatnonzero(skinned)] = False
    keep = [i for i in range(len(q)) if old.owner[i] in replaced and wall[i] and share[i] + share[i + len(q)] > (1.1 if gap == GAP else .4) and old.tex.get(old.ids[i]) is not None]
    renewed = set()  # faces of things which are the new ones now
    if not skin and not how.get('floors') and 'wood' not in how:
        keep, renewed = whole(q, old, replaced, keep, over, V[F], where2, normal2, how.get('reach', 900))
    elif 'wood' in how:
        gone = before_new(q, [i for i in keep if np.ptp(q[i][:, [0, 2]], axis=0).max() > 700], over, V[F], 2500)  # trunks are slimmer
        keep = [i for i in keep if i not in gone]
        print(f'  {len(gone)} faces of old walls before new ones go', flush=True)
    if not skin:  # its own black lids: what lies below is hidden there on purpose, caves behind caves, and the new rooms have none
        lid = dim & (-facing(tri)[:len(q), 1] > .7) & np.isin(old.owner[:len(q)], replaced)
        _, below = highest(q[lid].mean(1) + [0, -30, 0], V[F][facing(V[F])[:, 1] > .5]) if lid.any() else (0, np.zeros(0))
        more = [int(i) for i, d in zip(np.flatnonzero(lid), below) if d > 300 and int(i) not in set(keep)]
        keep = keep + more
        print(f'  {len(more)} black lids of the original stay', flush=True)
    dead, blood = how.get('dead', ((), ()))
    painted = {i for i in range(len(q)) if old.ids[i] in blood} - set(keep)  # where the wall itself is there
    keep = [i for i in range(len(q)) if old.owner[i] in replaced and old.ids[i] in dead + blood] + [i for i in keep if old.ids[i] not in dead + blood]
    if 'wood' in how:  # a trunk of the original stays whole: a heap of snow beside its foot does not replace the foot, or it hangs in the air
        edges = lambda i: {tuple(sorted((tuple(np.round(q[i][k]).astype(int)), tuple(np.round(q[i][(k + 1) % 4]).astype(int))))) for k in range(4)}
        upright = np.abs(facing(tri)[:len(q), 1]) < .5
        slim = np.ptp(q[:, :, [0, 2]], axis=1).max(1) < 420
        stays, more = set(keep), 0
        while True:
            held = {(old.ids[i], e) for i in stays if upright[i] and slim[i] for e in edges(i) if e[0] != e[1]}
            near = [i for i in np.flatnonzero(upright & slim & np.isin(old.owner, replaced)).tolist()
                    if i not in stays and old.tex.get(old.ids[i]) is not None and any((old.ids[i], e) in held for e in edges(i))]
            if not near:
                break
            stays.update(near)
            keep, more = keep + near, more + len(near)
        print(f'  {more} faces stay with the trunks they belong to', flush=True)
    for low, high in how.get('own', ()):  # here the original's surfaces stay in any case
        inside = ((q > low) & (q < high)).all((1, 2)) & (q[:, :, 1].max(1) > 30) & np.isin(old.owner, replaced)
        keep += [i for i in np.flatnonzero(inside).tolist() if i not in set(keep) and old.tex.get(old.ids[i]) is not None]
    for low, high in how.get('fresh', ()):  # here nothing of the original's stays
        inside = ((q.mean(1) > low) & (q.mean(1) < high)).all(1)
        renewed |= set(np.flatnonzero(inside).tolist())
        print(f'  {len([i for i in keep if inside[i]])} faces of the original go for a thing which is all new', flush=True)
        keep = [i for i in keep if not inside[i]]
    for low, high in how.get('fill', ()):  # and here too, floors included: Twin Snakes has a gap
        inside = ((q > low) & (q < high)).all((1, 2)) & np.isin(old.owner, replaced)
        more = [i for i in np.flatnonzero(inside).tolist() if i not in set(keep) and old.tex.get(old.ids[i]) is not None]
        keep, renewed = keep + more, renewed - set(more)
        print(f'  {len(more)} faces of the original fill a gap', flush=True)
    if 'sides' in how:
        at, way, around, start, end = (np.array(v, float) for v in how['sides'])
        along = (q - at) @ way
        off = np.linalg.norm(q - at - along[..., None] * way, axis=2)
        near = np.flatnonzero(((off < around) & (along > start) & (along < end)).all(1) & np.isin(old.owner, replaced))
        more = []
        for i in set(near.tolist()) - set(keep):
            mine = np.flatnonzero((k == i) | (k == i + len(q)))
            c = np.flatnonzero(((cover > at_old[mine].min(0) - 130) & (cover < at_old[mine].max(0) + 130)).all(1))
            d = ((at_old[mine][:, None] - cover[c][None]) ** 2).sum(2)
            d[normal_old[mine] @ cover_way[c].T < .7] = 1e12
            if old.tex.get(old.ids[i]) is not None and (not len(c) or (d.min(1) > 130 ** 2).mean() > .6):
                more.append(int(i))
        keep += more
        print(f'  {len(more)} of {len(near)} faces of the original close the sides of a thing', flush=True)
    for low, high, axis, to in how.get('shifted', ()):  # corners of the original's which lay in the same place as something new
        here = ((q > low) & (q < high)).all(2)
        q[here, axis] = to
        print(f'  {here.any(1).sum()} faces of the original moved out of the way of something new', flush=True)
    for (low, high), place, part in how.get('panels', ()):
        here = np.flatnonzero(((q > low) & (q < high)).all((1, 2)) & np.isin(old.owner, replaced))
        ends = [(q[here][..., x].min(), q[here][..., x].max()) for x in range(3)]
        span = [(old.uv[here][..., x].min(), old.uv[here][..., x].max()) for x in range(2)]
        for i in here:
            for x in range(3):
                q[i][:, x] = np.interp(q[i][:, x], ends[x], place[x]) if np.ptp(ends[x]) > 1 else place[x][0]
            for x in range(2):
                old.uv[i][:, x] = np.interp(old.uv[i][:, x], span[x], part[x])
        keep += [int(i) for i in here if i not in set(keep)]
        print(f'  {len(here)} faces of the original put into an opening', flush=True)
    for _, (low, high) in how.get('things', ()):
        keep = [i for i in keep if not ((q[i].mean(0) > low) & (q[i].mean(0) < high)).all()]
    if not skin and not how.get('floors') and 'wood' not in how and 'reach' not in how:
        may = np.isin(old.owner, replaced) & ~dim & np.array([old.tex.get(k_) is not None for k_ in old.ids])
        for _, (low, high) in how.get('things', ()):
            may &= ~((q.mean(1) > low) & (q.mean(1) < high)).all(1)
        more = lost(q, V[F], set(keep), may, getattr(old, 'small', []), renewed, eyes)
        keep, renewed = keep + more, renewed - set(more)
        print(f'  {len(more)} faces of the original come back: a camera shows them and nothing took their place', flush=True)
    there = set(keep) | renewed
    floors = [i for i in np.flatnonzero((-facing(tri)[:len(q), 1] > .9) & np.isin(old.owner, replaced)).tolist() if i not in there and old.tex.get(old.ids[i]) is not None]
    patches = [(i, w, np.array([0, low_, 0])) for i, w, low_ in open_floor(q, floors, ground)]
    count_ = len(patches)
    # walls and ceilings in the same way, but only where there is nothing at all behind them, and only under a roof: outdoors the rest
    # of an old wall would stand above a lower new one, before the sky
    old_way, new_way = -facing(tri)[:len(q)], facing(V[F])
    roof = q[old_way[:, 1] < -.9]
    roof = both(roof) * [1, -1, 1] if len(roof) else np.zeros((0, 3, 3))
    for way in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, -1, 0)):
        way = np.array(way, float)
        side = np.array([0, 0, 1.]) if way[0] or way[1] else np.array([1., 0, 0])
        M = np.array([np.cross(way, side), way, side])  # this way becomes up
        faces_ = [i for i in np.flatnonzero((old_way @ way > .9) & np.isin(old.owner, replaced)).tolist() if i not in there and old.tex.get(old.ids[i]) is not None]
        new_ = V[F][new_way @ way > .3] @ M.T
        found = open_floor(q @ M.T, faces_, new_, above=300, limit=3000)
        if found and not way[1]:
            _, up_ = highest(np.array([(w @ q[i]).mean(0) + way * 150 for i, w, _ in found]) * [1, -1, 1], roof)
            found = [x for x, u in zip(found, up_) if u < 20000]
        patches += [(i, w, way * low_) for i, w, low_ in found]
    print(f'  {len(patches) - count_} patches of walls and ceilings: nothing new behind them', flush=True)
    patches = [(i, w, low_) for i, w, low_ in patches if not any((((w @ q[i]).mean(0) > low) & ((w @ q[i]).mean(0) < high)).all() for _, (low, high) in how.get('things', ()))]
    print(f'  {count_} patches of floor: nothing new below them', flush=True)
    away = -facing(tri)[:len(q)] * 12
    standing = np.concatenate([q[~np.isin(old.owner, replaced)], q[keep]])
    plain = np.array([a[..., 3].min() > 200 and not isinstance(a, hd_cast.Pane) for a in pictures] + [False])
    holes = []
    built_in(old.doors, V, F, tri, holes)
    for hole in holes:
        V, UV, L, F, which = cut_way(hole, V, UV, L, F, which)
    for _ in range(4):  # a door has more than one layer
        gone = built_in(old.doors, V, F, tri)
        if not gone.any():
            break
        F, which = F[~gone], which[~gone]
    frames = door_frames(old.doors, V, UV, F, which, plain, both(standing), tri, pictures)
    if frames:
        P, W, D = np.concatenate([f[0] for f in frames]), np.concatenate([f[1] for f in frames]), np.repeat([f[2] for f in frames], 4, 0)
        base, bright = len(V), lamp(P, D)
        faces_, way_ = V[F], -facing(V[F])
        way_ = way_ if (way_[which == frames[0][3]] @ np.array([f[2] for f in frames]).T > .9).any() else -way_
        for i, (p, _, n, t_) in enumerate(frames):  # not brighter than the wall it goes on from
            same = np.flatnonzero((which == t_) & (np.abs(faces_.mean(1) - p.mean(0)) < 2500).all(1))
            same = same[way_[same] @ n > .9] if (way_[same] @ n > .9).any() else same
            if len(same):
                most = np.percentile((L[F[same]] @ grey), 75) * 1.1
                part = bright[i * 4:i * 4 + 4]
                part *= np.minimum(1, most / np.maximum(part @ grey, 1))[:, None]
        # nothing of the original in the middle of it: the key pad has its new place
        c_ = q.mean(1)
        hidden = {i for i in keep for p, _, n, _ in frames if ((c_[i] > p.min(0) - 60) & (c_[i] < p.max(0) + 60)).all()}
        keep = [i for i in keep if i not in hidden]
        V, UV, L = np.concatenate([V, P]), np.concatenate([UV, W]), np.concatenate([L, bright])
        for i, (p, _, n, t_) in enumerate(frames):
            a = base + i * 4
            turned = np.cross(p[1] - p[0], p[2] - p[0]) @ n < 0
            F = np.concatenate([F, [[a, a + 2, a + 1], [a, a + 3, a + 2]] if turned else [[a, a + 1, a + 2], [a, a + 2, a + 3]]])
            which = np.append(which, [t_, t_])
    # Rooms are drawn from the front only. What has holes, a fence, a railing, a tree, is seen from behind in both games: it gets a back.
    holes = np.array([alpha and not lying and not isinstance(a, hd_cast.Pane) and (a[..., 3] < 100).mean() > .03 for (_, alpha, lying), a in zip(kinds, pictures)] + [False])
    back = np.flatnonzero(holes[np.minimum(which, len(holes) - 1)] & (which < len(kinds)))
    if len(back):
        spot = np.round(V[F[back]]).astype(int)
        order = lambda t: tuple(sorted(map(tuple, t.tolist())))
        n = np.cross(V[F[back]][:, 1] - V[F[back]][:, 0], V[F[back]][:, 2] - V[F[back]][:, 0])
        sign = np.sign(n[np.arange(len(n)), np.abs(n).argmax(1)])
        there = {(order(t), k_) for t, k_ in zip(spot, sign)}
        alone_ = np.array([(order(t), -k_) not in there for t, k_ in zip(spot, sign)])
        back = back[alone_]
        F, which = np.concatenate([F, F[back][:, [0, 2, 1]]]), np.append(which, which[back])
        print(f'  {len(back)} triangles with holes get a back', flush=True)
    # Containers and tanks lack the sides which Twin Snakes' camera never sees, and one looked through them here. What has solid
    # ground of the original behind it is seen from both sides. Walls and ceilings of rooms are not: the camera looks through these.
    t = V[F]
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    n = n / np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
    whole_ = np.array([not lying for _, _, lying in kinds] + [False])[np.minimum(which, len(kinds))]  # panes too
    full = np.array([not lying and not (alpha and (a[..., 3] < 200).mean() > .03) for (_, alpha, lying), a in zip(kinds, pictures)] + [False])[np.minimum(which, len(kinds))]
    may = no_screen(t, n, lit_, tri)
    for low, high in how.get('through', ()):  # a camera of the game stands inside this thing and looks out
        may &= ~((t.max(1) > low) & (t.min(1) < high)).all(1)
    back = np.flatnonzero(may & (full & (inside_things(t.mean(1) - n * 200, tri) & inside_things(t.mean(1) - n * 60, tri) | standing_low(t, n, lit_)) | whole_ & faced_there(t, n, lit_)))
    if len(back) and len(eyes):  # a film's camera often stands in a wall and looks through it: such a wall keeps its back open
        out = np.zeros(len(back), np.uint8)
        given = [np.ascontiguousarray(x, float) for x in (t[back].mean(1), -n[back], eyes, tri[:, [0, 2, 1]])]
        DOWN.in_the_way(len(back), given[0].ctypes.data, given[1].ctypes.data, len(eyes), given[2].ctypes.data, len(tri), given[3].ctypes.data, out.ctypes.data)
        flat = np.column_stack([np.round(n[back] * 4), np.round((t[back][:, 0] * n[back]).sum(1) / 60), together(t[back])]).astype(int)
        _, flat = np.unique(flat, axis=0, return_inverse=True)  # the whole of a wall, not single triangles
        off = (np.bincount(flat.ravel(), out) > 0)[flat.ravel()]
        off |= before_cameras(t[back][:, [0, 2, 1]], -n[back], np.zeros(len(back), bool), tri, eyes, True)  # right before the lens too
        near_ = close_to_cameras(t[back][:, [0, 2, 1]], -n[back], tri, eyes) & ~off
        print(f'  {near_.sum()} more backs lie close before a camera', flush=True)
        off |= near_
        print(f'  {off.sum()} of {len(back)} backs would stand before one of {len(eyes)} cameras', flush=True)
        back = back[~off]
    F, which = np.concatenate([F, F[back][:, [0, 2, 1]]]), np.append(which, which[back])
    print(f'  {len(back)} triangles around solid things get a back', flush=True)
    backs = np.arange(len(F) - len(back), len(F))
    stay, tail = {}, []  # which face of the original each of the last triangles is
    for i, w, lower in [(i, np.eye(4), np.zeros(3)) for i in keep] + patches:
        tail += [i] * (4 if old.both[i] else 2)
        t_ = stay.setdefault((old.ids[i], i in painted, bool(old.clear[i])), len(kinds) + len(stay))
        base = len(V)
        V, UV, L = np.concatenate([V, w @ q[i] + (away[i] if i in painted else 0) - lower]), np.concatenate([UV, w @ old.uv[i]]), np.concatenate([L, w @ old.light[i]])
        F = np.concatenate([F, [[base, base + 2, base + 1], [base, base + 3, base + 2]]])  # wound the new way
        which = np.append(which, [t_, t_])
        if old.both[i]:
            F = np.concatenate([F, [[base, base + 1, base + 2], [base, base + 2, base + 3]]])
            which = np.append(which, [t_, t_])
    def stain(a):
        """Only what is red, with soft edges."""
        big = a[..., :3].astype(float).repeat(4, 0).repeat(4, 1)
        for axis in (0, 1):
            big = sum(np.roll(big, k, axis) * w for k, w in ((-2, .15), (-1, .2), (0, .3), (1, .2), (2, .15)))
        red = np.clip((big[..., 0] / np.maximum(big[..., 1:].max(-1), 1) - 1.15) * 3, 0, 1)
        a = np.dstack([big, red * 235]).astype(np.uint8).view(hd_cast.Pane)
        a.lying = True
        return a
    pictures += [stain(old.picture(i)) if red else old.see_through(i) if clear else old.picture(i) for i, red, clear in stay]
    # Each new triangle belongs to the original's model it lies nearest to. The game shows and hides them by where Snake is, so
    # where several are about as near, the largest has it: a hole there would be worse than a wall too many.
    size = np.bincount(owner[k], area, len(old.assets))
    replaced.sort(key=lambda n: -size[n])
    # Several models can hold the same floor, for a zone each. Then each gets the new one as well.
    # Within a model it is the nearest part: the game draws from far to near and puts some parts further back.
    whose, piece, also = np.full(len(F), replaced[0]), {}, {}
    parts = np.concatenate([old.part] * 2)
    middle, turned, best = V[F].mean(1), facing(V[F]), np.full(len(F), np.inf)
    # A see-through layer of one model over the wall of another, a shaft for one, owns nothing: when the wall is hidden the layer
    # shows black there, and single new triangles stood in it like shreds.
    layer = np.zeros(len(k), bool)
    if len(replaced) > 1:
        cell = np.floor(at_old / 100).astype(np.int64) + 5000
        code = cell @ np.array([1, 10007, 10007 ** 2])
        clear = np.concatenate([old.clear] * 2)[k]
        steps = np.array(np.meshgrid(*[(-1, 0, 1)] * 3)).reshape(3, -1).T @ np.array([1, 10007, 10007 ** 2])
        for n in replaced:
            it = np.flatnonzero((owner[k] == n) & clear)
            walls = np.unique(code[(owner[k] != n) & ~clear])
            own_wall = np.unique(code[(owner[k] == n) & ~clear])
            layer[it] = np.isin(code[it][:, None] + steps, walls).any(1) & ~np.isin(code[it][:, None] + steps, own_wall).any(1)
        # A part is a layer as a whole or not at all, else what is left of it holds single triangles again.
        part_of = np.concatenate([old.part] * 2)[k]
        for n in replaced:
            for m in np.unique(part_of[(owner[k] == n) & clear]):
                it = (owner[k] == n) & (part_of == m) & clear
                face = np.unique(k[it] % len(old.quads))
                dark = all(np.asarray(old.see_through(old.ids[f]))[..., :3].max() < 8 for f in face[:12] if old.tex.get(old.ids[f]) is not None)  # nothing but shadow
                layer[it] = layer[it].mean() > (.1 if dark else .4)
        if layer.any():
            print(f'  {layer.sum()} of {len(k)} places are a see-through layer over the wall of another model', flush=True)
    for rank, n in enumerate(replaced):
        mine = (owner[k] == n) & ~layer
        if not mine.any():
            mine = owner[k] == n
        kinds_, which_part = np.unique(parts[k[mine]], return_inverse=True)
        spot, way, _, part = bundled(at_old[mine], normal_old[mine], area[mine], np.eye(len(kinds_))[which_part], cell=250.)
        part = kinds_[part.argmax(1)]
        square = (spot ** 2).sum(1)
        piece[n], also[n] = np.zeros(len(F), int), np.zeros(len(F), bool)
        def closest(p, facing_way):
            given, one, far = [np.ascontiguousarray(x, float) for x in (p, facing_way, spot, way)], np.zeros(len(p), np.int64), np.zeros(len(p))
            DOWN.whose(len(p), given[0].ctypes.data, given[1].ctypes.data, len(spot), given[2].ctypes.data, given[3].ctypes.data, one.ctypes.data, far.ctypes.data)
            return one, far
        for a in range(0, len(F), len(F) if DOWN else 200):
            if DOWN:
                one, d = closest(middle, turned)
                piece[n][:] = part[one]
                if len(replaced) > 1:
                    there = d < 330
                    for corner in range(3):
                        for part_ in (.45, .85):  # some of it is enough: too much is no harm, a hole is
                            left = np.flatnonzero(~there)
                            there[left] = closest(middle[left] * (1 - part_) + V[F[left, corner]] * part_, turned[left])[1] < 330
                    also[n][:] = there
                d = d + 400 * min(rank, 1)
                nearer = d < best
                whose[nearer], best[nearer] = n, d[nearer]
                break
            behind = turned[a:a + 200] @ way.T < .5
            distance = lambda p: np.sqrt(np.maximum((p ** 2).sum(1)[:, None] + square - 2 * (p @ spot.T), 0)) + 600 * behind
            d = distance(middle[a:a + 200])
            piece[n][a:a + 200] = part[d.argmin(1)]
            d = d.min(1)
            if len(replaced) > 1:
                there = d < 330
                for corner in range(3):
                    for part_ in (.45, .85):  # some of it is enough: too much is no harm, a hole is
                        there |= distance(middle[a:a + 200] * (1 - part_) + V[F[a:a + 200, corner]] * part_).min(1) < 330
                also[n][a:a + 200] = there
            d = d + 400 * min(rank, 1)
            nearer = d < best[a:a + 200]
            whose[a:a + 200][nearer] = n
            best[a:a + 200][nearer] = d[nearer]
        if tail:
            piece[n][-len(tail):] = old.part[tail]
            also[n][-len(tail):] = False
    pool = [n for n in replaced if old.assets[n] == POOL]
    if pool and 'deep' in how:  # what lies under the water is the pool's alone: a slab of its floor which belonged to the dock shone there, a single triangle
        under = V[F][:, :, 1].max(1) < how['deep'][0] + 60
        if tail:
            under[-len(tail):] = False
        own = np.flatnonzero(under)  # single ones in a plane which is the pool's
        if len(own):
            face = np.column_stack([np.round(turned[own] * 4), np.round((V[F[own, 0]] * turned[own]).sum(1) / 60), together(V[F[own]])]).astype(int)
            _, face = np.unique(face, axis=0, return_inverse=True)
            face = face.ravel()
            size_ = np.linalg.norm(np.cross(V[F[own, 1]] - V[F[own, 0]], V[F[own, 2]] - V[F[own, 0]]), axis=1)
            most = np.bincount(face, size_ * (whose[own] == pool[0])) / np.maximum(np.bincount(face, size_), 1e-9)
            under[own] = most[face] > .6
        print(f'  {(under & (whose != pool[0])).sum()} triangles under the water were not the pool\'s', flush=True)
        whose[under] = pool[0]
        for n in replaced:
            also[n][under] = n == pool[0]
    if tail:
        whose[-len(tail):] = old.owner[tail]
    out_by = standing_out(V, F, both(old.quads))
    high = out_of_reach(V, F, both(old.quads), out_by, old.hanging)
    if len(high):  # corners of their own: a wall below may share them
        F = np.array(F)
        own, F[high] = (lambda u, k: (u, len(V) + k.reshape(-1, 3)))(*np.unique(F[high], return_inverse=True))
        V, UV, L, out_by = np.concatenate([V, V[own]]), np.concatenate([UV, UV[own]]), np.concatenate([L, L[own]]), np.append(out_by, np.zeros(len(own), out_by.dtype))
        print(f'  {len(high)} triangles out of reach keep their depth', flush=True)
    out_by = not_into_walls(V, np.asarray(F), out_by)
    F = np.array(F)
    if len(backs):  # corners of their own, and further back than any front near them, or a pillar's front went behind the back of its other side
        own = F[backs].ravel()
        V, UV, L, out_by = np.concatenate([V, V[own]]), np.concatenate([UV, UV[own]]), np.concatenate([L, L[own]]), np.append(out_by, backs_go_back(V, F, out_by, backs))
        F[backs] = np.arange(len(V) - len(own), len(V)).reshape(-1, 3)
    names = [hashlib.sha1(repr(a.shape).encode() + a.tobytes()).digest() for a in pictures]
    chunks = []
    for n in replaced:
        mine = np.flatnonzero((whose == n) | also[n])
        if not len(mine):
            continue
        pair, f = np.unique(F[mine] * 1000 + piece[n][mine][:, None], return_inverse=True)
        used, part = pair // 1000, pair % 1000
        kinds_, t = np.unique(which[mine], return_inverse=True)
        joints = old.places[n]
        P = np.eye(len(joints))[part]
        pics = [pictures[i] for i in kinds_]
        chunk = bytearray(hd_cast.pack(old.assets[n], joints, V[used], np.tile([0., 0, 1], (len(used), 1)), UV[used], P, f.reshape(-1, 3).tolist(), t.ravel().tolist(), pics, True, True))
        head = 32 + 12 * len(joints)
        light_ = np.round(L[used] / 2).astype(np.uint8)  # stored at half
        for i, c in enumerate(light_):
            chunk[head + i * 28 + 16:head + i * 28 + 19] = c.tobytes()
            chunk[head + i * 28 + 19] = out_by[used[i]]
        at = head + len(used) * 28 + len(mine) * 16
        for i, p in enumerate(pics):
            if getattr(p, 'lying', False):
                flags, = struct.unpack_from('<I', chunk, at + i * 16 + 12)
                struct.pack_into('<I', chunk, at + i * 16 + 12, flags | FLAT)
        chunks.append((old.assets[n], bytes(chunk[:at + 16 * len(pics)]), at, [names[i] for i in kinds_]))
    print(f'{stage:6} {len(V)} corners, {len(F)} triangles (from {first}), {len(pictures)} pictures, {sum(a.nbytes for a in pictures) / 1e6:.1f} MB; '
          f'original {len(q)} faces, {len(keep)} of them stay; light {(L / 2).mean(0).round().tolist()} of 128; {(out_by > 0).mean():.2f} stand out', flush=True)
    return chunks, {n: np.asarray(p) for n, p in zip(names, pictures)}


def job(a):
    stage, scripts, cache, images, states, out = a
    try:
        result = build(stage, Path(scripts), Path(cache), tts_extract.Discs(*images.split('|')), Path(states) / f"{STAGES.get(stage, {}).get('state', 'rs_' + stage)}/states/quick_slot_0.ps1s")
    except (Exception, SystemExit) as e:  # the other rooms go on
        print(f'{stage}: NOT made: {e!r}', traceback.format_exc()[-900:], flush=True)
        return
    (Path(out) / f'{stage}.pkl').write_bytes(pickle.dumps(result))


def with_smaller(a):
    h, w, total = *a.shape[:2], 0
    while True:
        total += w * h * 4
        if w == 1 and h == 1:
            return total
        w, h = max(1, w // 2), max(1, h // 2)


def join(work, out):
    numbers, pictures, stages = {}, [], []
    for f in sorted(Path(work).glob('*.pkl')):
        chunks, own = pickle.loads(f.read_bytes())
        body = struct.pack('<8sI', b'MGSHD006', len(chunks))
        for asset, chunk, at, names in chunks:
            chunk = bytearray(chunk)
            for i, name in enumerate(names):
                if name not in numbers:
                    numbers[name] = len(pictures)
                    pictures.append(own[name])
                flags, = struct.unpack_from('<I', chunk, at + i * 16 + 12)
                struct.pack_into('<II', chunk, at + i * 16 + 8, numbers[name], flags | ROOM | SHARED)
            struct.pack_into('<I', chunk, 28, len(chunk) - 32)
            body += struct.pack('<IIQI', 1, asset, 0, len(chunk)) + chunk + struct.pack('<II', 0, 0)
        stages.append((f.stem.encode(), body, sum(with_smaller(own[n]) for n in {n for c in chunks for n in c[3]})))
    space = max(s[2] for s in stages)
    at = 24 + 24 * len(stages) + 16 * len(pictures)
    head = struct.pack('<8s4I', b'MGSROOM1', len(stages), len(pictures), space, 0)
    for name, body, _ in stages:
        head += name.ljust(8, b'\0') + struct.pack('<QII', at, len(body), 0)
        at += len(body)
    for a in pictures:
        head += struct.pack('<IIQ', a.shape[1], a.shape[0], at)
        at += a.nbytes
    with open(out, 'wb') as f:
        f.write(head)
        for _, body, _ in stages:
            f.write(body)
        for a in pictures:
            f.write(a.tobytes())
    print(f'{len(stages)} stages, {len(pictures)} pictures, {at / 1e6:.1f} MB; at most {space / 1e6:.1f} MB of pictures at a time')


def main():
    if sys.argv[1] == 'join':
        return join(*sys.argv[2:4])
    scripts, cache, images, states, out = sys.argv[2:7]
    Path(out).mkdir(parents=True, exist_ok=True)
    with multiprocessing.get_context('fork').Pool(int(os.environ.get('JOBS', 4)), maxtasksperchild=1) as pool:
        for _ in pool.imap_unordered(job, [(s, scripts, cache, images, states, out) for s in sys.argv[7:] or [*STAGES, *TILES] if s in STAGES or s in TILES], 1):
            pass


if __name__ == '__main__':
    main()
