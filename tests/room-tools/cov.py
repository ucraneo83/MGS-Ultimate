# cov.py stage asset n : how far before the door the first surface is, new and original, both sides
import sys
st, asset, num = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
SP = (__import__('os').environ['MGS_TOOLS']+'/')
exec(open(SP + 'gaps2.py').read().split('def go(')[0])
exec(open(SP + 'rooms2.py').read())
N, O = tile_rooms(st) if st in rv.hd_rooms.TILES else [x[0] for x in both_rooms(st)]
e = [x for x in D[st] if x[2] == asset][num]
q = GZ(asset); M = np.array(e[5], float).reshape(3, 3) / 4096; t = np.array(e[4], float)
p = q.reshape(-1, 3); lo, hi = p.min(0), p.max(0)
w = 0 if hi[0] - lo[0] >= hi[2] - lo[2] else 2
k = 2 - w; half = (hi[k] - lo[k]) / 2
print(st, asset, 'door', lo, hi, 'at', t, 'across', (M @ np.eye(3)[w]).round(1), 'out', (M @ np.eye(3)[k]).round(1))
for name, T in (('new', N), ('original', O)):
    T = T[(abs(T.mean(1) - t) < 9000).all(1)]
    for f in (1, -1):
        d = np.zeros(3); d[k] = f  # from the middle of the door outwards
        r = []
        for a in (-.6, -.3, .1, .5, .9, 1.3, 1.6):
            x = (lo + hi) / 2; x[w] = lo[w] + a * (hi[w] - lo[w]); x[1] = lo[1] + .5 * (hi[1] - lo[1])
            start = M @ x + t
            r.append(int(min(ray(T, start, M @ d, 4000), 4000)))
        print(f'  {name:9} side {f:2}: free distance at -.6 -.3 .1 .5 .9 1.3 1.6 of the width:', r)
