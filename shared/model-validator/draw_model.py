"""Small shaded, textured picture of triangles, for checking models by eye (needs numpy and Pillow; run it in WSL)."""
import numpy as np
from PIL import Image


def draw(tris, uvs, tex, size=(420, 720), yaw=0.0, box=None, light=(0.3, 0.6, 0.75), nrm=None):
    """tris (n,3,3) y up, uvs (n,3,2) 0..1, tex: one RGBA array per triangle (or a colour tuple)."""
    w, h = size
    c, s = np.cos(yaw), np.sin(yaw)
    rot = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    P = tris @ rot.T
    lo, hi = box if box else (P.reshape(-1, 3).min(0), P.reshape(-1, 3).max(0))
    k = min((w - 20) / max(1, hi[0] - lo[0]), (h - 20) / max(1, hi[1] - lo[1]))
    S = np.stack([w / 2 + (P[..., 0] - (lo[0] + hi[0]) / 2) * k, h / 2 - (P[..., 1] - (lo[1] + hi[1]) / 2) * k, P[..., 2]], -1)
    img = np.full((h, w, 3), (38, 42, 48), np.uint8)
    zb = np.full((h, w), -1e9)
    L = np.array(light) / np.linalg.norm(light)
    for i in range(len(S)):
        (x0, y0, z0), (x1, y1, z1), (x2, y2, z2) = S[i]
        d = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if abs(d) < 1e-6:
            continue
        ax, bx = max(0, int(min(x0, x1, x2))), min(w, int(max(x0, x1, x2)) + 2)
        ay, by = max(0, int(min(y0, y1, y2))), min(h, int(max(y0, y1, y2)) + 2)
        if ax >= bx or ay >= by:
            continue
        Y, X = np.mgrid[ay:by, ax:bx] + 0.0
        b = ((X - x0) * (y2 - y0) - (x2 - x0) * (Y - y0)) / d
        g = ((x1 - x0) * (Y - y0) - (X - x0) * (y1 - y0)) / d
        a = 1 - b - g
        z = a * z0 + b * z1 + g * z2
        m = (a >= -1e-6) & (b >= -1e-6) & (g >= -1e-6) & (z > zb[ay:by, ax:bx])
        if not m.any():
            continue
        if nrm is not None:
            n = (a[m][:, None] * nrm[i, 0] + b[m][:, None] * nrm[i, 1] + g[m][:, None] * nrm[i, 2]) @ rot.T
        else:
            n = np.repeat(np.cross(P[i, 1] - P[i, 0], P[i, 2] - P[i, 0])[None], m.sum(), 0)
        n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        shade = 0.45 + 0.75 * np.clip(n @ L, 0, 1)
        t = tex[i]
        if isinstance(t, tuple):
            col, ok = np.tile(np.array(t, float), (m.sum(), 1)), np.ones(m.sum(), bool)
        else:
            u = a[m] * uvs[i, 0, 0] + b[m] * uvs[i, 1, 0] + g[m] * uvs[i, 2, 0]
            v = a[m] * uvs[i, 0, 1] + b[m] * uvs[i, 1, 1] + g[m] * uvs[i, 2, 1]
            px = t[(v * t.shape[0]).astype(int) % t.shape[0], (u * t.shape[1]).astype(int) % t.shape[1]]
            col, ok = px[:, :3].astype(float), px[:, 3] > 100
        yy, xx = np.nonzero(m)
        yy, xx = yy[ok] + ay, xx[ok] + ax
        img[yy, xx] = np.clip(col[ok] * shade[ok][:, None], 0, 255)
        zb[yy, xx] = z[m][ok]
    return Image.fromarray(img)
