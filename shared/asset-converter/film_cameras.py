"""Where the cameras of the original's films and of its play stand, for hd_rooms.py: from the films' data on the owner's discs and from
recordings of the program (PS1_MGS_POSE_DUMP). The output holds game data: keep it on the owner's machines.

    python3 film_cameras.py <film_table.json> <DEMO1.DAT> <DEMO2.DAT> <folder of recordings pose_to_<stage>.txt> <cameras.json>
"""
import json
import struct
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'cinematic-tools'))
import mgs_stream


def main():
    table, *demos, folder, out = sys.argv[1:6]
    table, found, count = json.loads(Path(table).read_text()), {}, 0

    def add(stage, eye, at):
        eye, way = np.array(eye, float), np.array(at, float) - eye
        if np.linalg.norm(way) < 1:
            return
        way = way / np.linalg.norm(way)
        found.setdefault(stage, {}).setdefault((*np.round(eye / 200).astype(int).tolist(), *np.round(way * 3).astype(int).tolist()), [*eye.round().tolist(), *way.round(3).tolist()])

    for disc, demo in enumerate(demos, 1):
        data = Path(demo).read_bytes()
        for n, (_, chunks) in enumerate(mgs_stream.streams(data)):
            film = table.get(f'{disc}.{n}')
            if not film:
                continue
            count += 1
            for kind, p, _ in [c for c in chunks if c[0] == 5][1:]:
                v = struct.unpack_from('<8h', data, p + 4)
                for stage in film['stages']:
                    add(stage, v[:3], v[3:6])
    for file in sorted(Path(folder).glob('pose_to_*.txt')):
        for line in file.read_text(errors='replace').splitlines():
            w = line.split()
            if len(w) > 19 and w[1] == 'camera':
                m = np.array(w[4:20], float).reshape(4, 4)
                turn = m[:3, :3].T
                if abs(np.linalg.det(turn)) > .2:
                    eye = -np.linalg.solve(turn, m[3, :3])
                    add(file.stem[8:], eye, eye + turn[2] * 1000)
    Path(out).write_text(json.dumps({s: list(v.values()) for s, v in sorted(found.items())}))
    print(count, 'films;', ' '.join(f'{s}:{len(v)}' for s, v in sorted(found.items())))


if __name__ == '__main__':
    main()
