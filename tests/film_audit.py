"""Play films of MGS1 one by one and report every frame in which something was not drawn as meant.

    python film_audit.py <package> <mgsone-recomp/scripts> <film_table.json> <heliport state> <disc 2 state> <output> [film ...]
                         [--model FILE] [--every N] [--runtime EXE]

film_table.json comes from shared/cinematic-tools/film_table.py, the states from launch_check.py --save-at. For each film: jumps to its
stage (stage_jump.py), lets the game start it (PS1_MGS_PLAY_FILM), then lists
  - frames in which an original shows although it has an HD body (PS1_MGS_HD_AUDIT). 'special' is stealth and the like, on purpose;
  - frames which the renderer refused (coarse console picture); 2 at the start are normal;
  - how much sound was made per second of game: 100% is right.
Always at normal speed: with --fast most pictures are skipped. Run several at once with different film lists, not more than the PC
can keep at full speed ("drawn" should stay above 95%).
"""
import argparse
import collections
import json
import re
import subprocess
import sys
from pathlib import Path

START = 17440  # VBlank: the jump from the heliport state has loaded its stage by then; the program waits longer if needed
here = Path(__file__).resolve().parent


def read_audit(path):
    ready, drawn, other = collections.defaultdict(set), collections.defaultdict(set), collections.defaultdict(list)
    for line in path.read_text().splitlines():
        vblank, asset, what, a, b = line.split()
        if what in ('ready', 'drawn'):
            (ready if what == 'ready' else drawn)[int(vblank)].add(asset)
        else:
            other[asset, what].append(int(vblank))
    alone = collections.defaultdict(list)
    for v in drawn:
        for asset in ready[v] - drawn[v]:
            alone[asset].append(v)
    faults = [f'{asset} left out alone in {len(v)} frames from {v[0]}' for asset, v in alone.items()]
    faults += [f'{asset} {what} in {len(v)} frames, {v[0]} to {v[-1]}' for (asset, what), v in other.items()]
    return len(drawn), len(ready), faults


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for name in ('package', 'scripts', 'table', 'state', 'state2', 'output'):
        p.add_argument(name, type=Path)
    p.add_argument('films', nargs='*')
    p.add_argument('--model', type=Path)
    p.add_argument('--every', type=int, default=240)
    p.add_argument('--runtime', type=Path)
    a = p.parse_args()
    table = json.loads(a.table.read_text(encoding='utf-8'))
    a.output.mkdir(parents=True, exist_ok=True)
    for film in a.films or table:
        info = table[film]
        out = a.output / film
        second = film.startswith('2.')
        jump = a.output / f'state-{film}'
        stage = 'opening' if info['sector'] == 0 else info['stages'][0]
        subprocess.run([sys.executable, here / 'stage_jump.py', a.scripts, a.state2 if second else a.state, jump, stage],
                       check=True, stdout=subprocess.DEVNULL)
        frames = START - 17184 + info['frames'] * 2 + 200
        command = [sys.executable, '-X', 'utf8', here / 'launch_check.py', a.package, out, '--load', jump, '--frames', str(frames),
                   '--capture-every', str(a.every), '--env', f'PS1_MGS_PLAY_FILM={START}:{info["sector"]}',
                   '--env', f'PS1_MGS_HD_AUDIT={(out.parent / (film + ".audit")).resolve()}']
        command += ['--disc2'] * second + (['--runtime', a.runtime] if a.runtime else [])
        command += ['--env', f'PS1_MGS_HD_SNAKE={a.model.resolve()}'] if a.model else []
        subprocess.run([str(x) for x in command], stdout=subprocess.DEVNULL)
        metrics = (out / 'metrics.json').read_text() if (out / 'metrics.json').exists() else ''
        number = lambda key: int((re.findall('"' + re.escape(key) + r'": (\d+)', metrics) or [0])[0])
        log = (out / 'runtime.log').read_text(errors='replace') if (out / 'runtime.log').exists() else ''
        drawn, ready, faults = read_audit(out.parent / (film + '.audit')) if (out.parent / (film + '.audit')).exists() else (0, 0, ['no audit'])
        refused = number('host.renderer.vulkan_replay_route.m0_reanchor') - 2
        if refused > 0:
            faults.append(f'{refused} coarse frames')
        if '[Film] sector' not in log:
            faults.append('film never started')
        sound = number('spu.output_sample') / 441 / (frames / 59.94)
        if metrics and not 98 < sound < 104:
            faults.append(f'sound {sound:.0f}%')
        print(f'{film:5} {stage:8} drawn {drawn}/{ready}, sound {sound:.0f}%: ' + ('; '.join(faults) or 'clean'), flush=True)


if __name__ == '__main__':
    main()
