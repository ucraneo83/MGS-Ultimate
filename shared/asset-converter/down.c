/* hd_rooms.py: down from each place, the first surface of these. Built by hd_rooms.py itself with cc; without a compiler it does this in Python. */
#include <math.h>
void down(long places, const double *p, long count, const double *t, long *hit, double *depth) {
  for (long i = 0; i < count; ++i) {
    const double *a = t + i * 9, *b = a + 3, *c = a + 6;
    const double ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2], vx = c[0] - a[0], vy = c[1] - a[1], vz = c[2] - a[2];
    const double nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx;
    if (fabs(ny) < 1e-3)
      continue;
    const double lx = fmin(a[0], fmin(b[0], c[0])), hx = fmax(a[0], fmax(b[0], c[0])), lz = fmin(a[2], fmin(b[2], c[2])),
                 hz = fmax(a[2], fmax(b[2], c[2]));
    for (long k = 0; k < places; ++k) {
      const double *q = p + k * 3;
      if (q[0] < lx || q[0] > hx || q[2] < lz || q[2] > hz)
        continue;
      int in = 1, out = 1;
      for (int e = 0; e < 3; ++e) {
        const double *s = a + e * 3, *n = a + (e + 1) % 3 * 3;
        const double side = (n[0] - s[0]) * (q[2] - s[2]) - (n[2] - s[2]) * (q[0] - s[0]);
        in &= side >= 0;
        out &= side <= 0;
      }
      const double d = q[1] - (a[1] - ((q[0] - a[0]) * nx + (q[2] - a[2]) * nz) / ny);
      if ((in || out) && d > 1 && d < depth[k])
        hit[k] = i, depth[k] = d;
    }
  }
}
/* Squared distance to the nearest of these which faces the same way at least so much, 1e12 without one. */
void nearest(long places, const double *p, const double *n, long count, const double *t, const double *m, double least, double *out) {
  for (long i = 0; i < places; ++i) {
    double best = 1e12;
    for (long k = 0; k < count; ++k) {
      const double x = p[i * 3] - t[k * 3], y = p[i * 3 + 1] - t[k * 3 + 1], z = p[i * 3 + 2] - t[k * 3 + 2], d = x * x + y * y + z * z;
      if (d < best && n[i * 3] * m[k * 3] + n[i * 3 + 1] * m[k * 3 + 1] + n[i * 3 + 2] * m[k * 3 + 2] >= least)
        best = d;
    }
    out[i] = best;
  }
}
/* The nearest of these for each place, 600 farther when it faces another way: which one and how far. */
void whose(long places, const double *p, const double *n, long count, const double *t, const double *m, long *which, double *far) {
  for (long i = 0; i < places; ++i) {
    double best = 1e30;
    for (long k = 0; k < count; ++k) {
      const double x = p[i * 3] - t[k * 3], y = p[i * 3 + 1] - t[k * 3 + 1], z = p[i * 3 + 2] - t[k * 3 + 2], d = x * x + y * y + z * z;
      if (d >= best * best)
        continue;
      const double way = n[i * 3] * m[k * 3] + n[i * 3 + 1] * m[k * 3 + 1] + n[i * 3 + 2] * m[k * 3 + 2];
      const double all = sqrt(d) + (way < .5 ? 600 : 0);
      if (all < best)
        best = all, which[i] = k;
    }
    far[i] = best;
  }
}
