# hid2.py stage ...: doors of the game which a new wall covers (rays along the door's normal, both sides)
import sys
ST = sys.argv[1:]
SP = (__import__('os').environ['MGS_TOOLS']+'/')
exec(open(SP + 'gaps2.py').read().split('def go(')[0])
exec(open(SP + 'rooms2.py').read())
n = 0
for st in ST:
    if st not in D or not D[st]:
        continue
    N, O = tile_rooms(st) if st in rv.hd_rooms.TILES else [x[0] for x in both_rooms(st)]
    for e in D[st]:
        q = GZ(int(e[2])); M = np.array(e[5], float).reshape(3, 3) / 4096; t = np.array(e[4], float)
        p = q.reshape(-1, 3); lo, hi = p.min(0), p.max(0)
        w = 0 if hi[0] - lo[0] >= hi[2] - lo[2] else 2
        k = 2 - w; half = (hi[k] - lo[k]) / 2; c = []; n += 1
        for T in (N, O):
            near = T[(abs(T.mean(1) - t) < 7000).all(1)]
            for f in (1, -1):
                h = 0
                for a in (.15, .35, .5, .65, .85):
                    for b in (.3, .6, .85):
                        x = (lo + hi) / 2; x[w] = lo[w] + a * (hi[w] - lo[w]); x[1] = lo[1] + b * (hi[1] - lo[1])
                        d = np.zeros(3); d[k] = -f
                        h += ray(near, M @ (x - d * (420 + half)) + t, M @ d, 400) < 399
                c.append(h)
        if c[0] > c[2] + 3 or c[1] > c[3] + 3:
            print(st, e[2], list(map(int, t)), 'covered of 15: new', c[:2], 'original', c[2:])
print('done', n, 'doors')
