"""Make a test state that asks the game to load another stage, to look at characters and films of later areas.

    python3 stage_jump.py <mgsone-recomp/scripts> <state folder made by launch_check.py --save-at> <new folder> <stage>
                          [--story N] [--at X,Y,Z]

Synthetic: it shows how things look there, not that the game can be played to that point. Start it with
launch_check.py --load <new folder>. PS1_MGS_HD_LOG=1 prints where each character stands, a good value for --at.
Useful pairs: s03a 29, s04b 39, s06a 69, s07b 129 and 133, s08b 0 and 91, s08c 75, s05a 64 (--at 0,1000,8000: tank), s09a 137 and 149, s11g 0, s11h 185 (helicopter fight with its film), s16d 246, s17a 255, s18a 277, s19b 283.
"""
import argparse
import struct
import sys
from pathlib import Path

p = argparse.ArgumentParser()
p.add_argument('scripts')
p.add_argument('source', type=Path)
p.add_argument('out', type=Path)
p.add_argument('stage')
p.add_argument('--story', type=int)
p.add_argument('--at')
a = p.parse_args()
sys.path.insert(0, a.scripts)
from mgs_fixture import RAM_SIZE, checkpoint_bytes  # noqa: E402

name = a.stage.encode()
assert len(name) < 8
state = next((a.source / 'states').glob('*.ps1s'))
data = state.read_bytes()
ram = data[476:476 + RAM_SIZE]
new, code = bytearray(ram), 0
for c in name:
    code = ((code << 5 | code >> 11) + c) & 0xFFFF
new[0xADB34:0xADB3C] = name.ljust(8, b'\0')  # GM_CurrentStageName, with its name code in two places
struct.pack_into('<H', new, 0xAE138, code)
struct.pack_into('<H', new, 0xB7FC8, code)
struct.pack_into('<I', new, 0xADB40, 0x11)  # GM_LoadRequest
if a.story is not None:
    struct.pack_into('<h', new, 0xB644A, a.story)
if a.at:
    struct.pack_into('<3h', new, 0xB7520, *map(int, a.at.split(',')))
(a.out / 'states').mkdir(parents=True, exist_ok=True)
(a.out / 'states' / state.name).write_bytes(checkpoint_bytes(data, ram, bytes(new), 'native'))
