"""Open and close the game many times, to find errors which only happen now and then while it closes.

    <package>\\python\\python.exe -X utf8 close_check.py <package> <state folder> <seconds> <runtime.exe> [another runtime.exe ...]

Several programs take turns, so that both see the same conditions. Eight copies run at once, because such errors show up
when the PC is busy. <state folder> is a folder written by launch_check.py --save-at.
"""
import re
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

package, state, seconds, programs = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), float(sys.argv[3]), sys.argv[4:]
out = state.parent / 'close_check'
start, results = time.time(), {p: [] for p in programs}


def one(i):
    if time.time() - start > seconds:
        return
    program, folder = programs[i % len(programs)], out / str(i)
    shutil.rmtree(folder, ignore_errors=True)
    r = subprocess.run([sys.executable, '-X', 'utf8', str(Path(__file__).with_name('launch_check.py')), str(package), str(folder),
                        '--runtime', str(package / 'bin' / program), '--load', str(state), '--frames', '5', '--capture-every', '0'],
                       capture_output=True, text=True)
    code = re.search(r'exit=(\S+)', r.stdout)
    results[program].append(code[1] if code else 'no result')
    if results[program][-1] == '0':
        shutil.rmtree(folder, ignore_errors=True)


with ThreadPoolExecutor(8) as pool:
    list(pool.map(one, range(int(seconds * 4) + 4)))
for p, codes in results.items():
    bad = [c for c in codes if c != '0']
    print(f'{p}: {len(codes)} closings, {len(bad)} with an error', sorted(set(bad)) or '')
