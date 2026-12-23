"""List the longest pauses between guest ticks in a timeline file, and what was running: stalls.py <timeline.txt> [count]"""
import sys
ev = []
for l in open(sys.argv[1]):
    n, s, e, t, v = l.rstrip('\n').split('\t')
    ev.append((n, int(s), int(e), t, int(v)))
ticks = [(s, v) for n, s, e, t, v in ev if n == 'tick']
t0 = ticks[0][0]
gaps = sorted(((b[0] - a[0]) / 1e6, a, b) for a, b in zip(ticks[60:], ticks[61:]))[::-1]
print('pauses over 40 ms:', sum(g[0] > 40 for g in gaps), 'over 100 ms:', sum(g[0] > 100 for g in gaps), 'total ms over 100:', round(sum(g[0] for g in gaps if g[0] > 100)))
for g, a, b in gaps[:int(sys.argv[2]) if len(sys.argv) > 2 else 10]:
    inside = sorted(((min(e, b[0]) - max(s, a[0])) / 1e6, n) for n, s, e, t, v in ev if e > a[0] and s < b[0] and n[0] != '#')[::-1]
    print(f'{g:7.1f} ms at {(a[0] - t0) / 1e9:6.2f} s:', ', '.join(f'{n.split(".")[-1]} {d:.0f}' for d, n in inside[:5] if d > 3))
