"""Where the time goes in the slow part of the opening, as played (needs a build with the timeline patch).

    <package>\\python\\python.exe -X utf8 scene_time.py <package> <tests folder> <name> [frames] [skip] [launch_check options]
"""
import collections
import shutil
import subprocess
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
package, tests, name = sys.argv[1], Path(sys.argv[2]), sys.argv[3]
frames, skip = (sys.argv[4:6] + ['900', '300'][len(sys.argv[4:6]):])
out = tests / f'tl_{name}'
shutil.rmtree(out, ignore_errors=True)
log = (tests / f'tl_{name}.txt').resolve()
subprocess.run([sys.executable, '-X', 'utf8', str(here / 'launch_check.py'), package, str(out), '--load', str(tests / 'opening'),
                '--capture-every', '0', '--as-played', '--frames', frames, '--env', f'PS1_TIMELINE={log}', *sys.argv[6:]], check=True)
events = []
for line in log.open():
    n, s, e, t, v = line.rstrip('\n').split('\t')
    events.append((n, int(s), int(e), int(v)))
ticks = [s for n, s, e, v in events if n == 'tick'][int(skip):]
count, seconds = len(ticks) - 1, (ticks[-1] - ticks[0]) / 1e9
print(f'{name}: {count} ticks in {seconds:.2f} s = {count / seconds / 59.94:.1%} of full speed')
spans, values = collections.defaultdict(list), collections.defaultdict(list)
for n, s, e, v in events:
    if ticks[0] <= s and e <= ticks[-1]:
        (values if n[0] == '#' else spans)[n].append(v if n[0] == '#' else (e - s) / 1e6)
for n, x in sorted(spans.items(), key=lambda k: -sum(k[1])):
    if sum(x) / count >= .05:
        x.sort()
        print(f'  {n:46} n={len(x):5} mean={sum(x) / len(x):6.2f} ms p95={x[int(len(x) * .95)]:6.2f} per tick={sum(x) / count:6.2f}')
print('  ' + '  '.join(f'{n[1:]}={sum(x) // len(x)}' for n, x in values.items()))
print('  speed per 100 ticks:', ' '.join(f'{100 / ((ticks[i + 100] - ticks[i]) / 1e9) / 59.94:.0%}' for i in range(0, count - 99, 100)))
