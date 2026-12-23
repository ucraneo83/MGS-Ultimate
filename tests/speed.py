"""True game speed at the dock, as played: no counters, no GPU timers, only an outside stopwatch.

    <package>\\python\\python.exe -X utf8 speed.py <package> <tests folder> <height> [long frames] [normal]

Compares a short and a long run, so start-up time cancels out. The game keeps itself at 59.94 VBlanks
a second, so 100% is the most it can show. "normal" uses normal process priority instead of high.
Needs the dock state made by: launch_check.py <package> <tests>/dock --frames 10500 --save-at 10400
                              --capture-every 0 --input routes/to-dock.input
"""
import re
import shutil
import subprocess
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
package, tests, height = sys.argv[1], Path(sys.argv[2]), sys.argv[3]
runs = (200, int(sys.argv[4]) if len(sys.argv) > 4 else 1100)
wall = []
for n in runs:
    out = tests / f'speed_{height}_{n}'
    shutil.rmtree(out, ignore_errors=True)
    command = [sys.executable, '-X', 'utf8', str(here / 'launch_check.py'), package, str(out), '--height', height, '--as-played',
               '--frames', str(n), '--capture-every', '0', '--load', str(tests / 'dock'), '--input', str(here / 'routes/dock-walk.input')]
    if 'normal' not in sys.argv:
        command.append('--high-priority')
    text = subprocess.run(command, check=True, capture_output=True, text=True).stdout
    wall.append(float(re.search(r'wall=([0-9.]+)', text)[1]))
rate = (runs[1] - runs[0]) / (wall[1] - wall[0])
print(f'{height}p: {rate:.1f} VBlanks/s = {rate / 59.94:.1%} of full speed (runs of {wall[0]:.1f} and {wall[1]:.1f} s)')
