/* Small textured triangle renderer for looking at rooms without the game: gcc -O3 -shared -fPIC raster.c -o raster.so -lm */
#include <math.h>
#include <stdint.h>
typedef struct { float x, y, z, u, v, r, g, b; } V;
static float mn(float a, float b) { return a < b ? a : b; }
static float mx(float a, float b) { return a > b ? a : b; }
/* tri: n*3*8 floats in eye space (z forward): x y z u v r g b (light, 1 = as the picture is); cull: 1 leaves out those which run clockwise, -1 the others */
void render(int n, const float *tri, const int32_t *which, const int32_t *size, const int64_t *at, const uint8_t *px, int W, int H, float focal, int cull, const uint8_t *soft, int pass, float *zb, uint8_t *out) { /* soft pictures are mixed in, in the second pass */
  for (int i = 0; i < n; ++i) {
    if (soft[which[i]] != pass) continue;
    const V *s = (const V *)(tri + i * 24);
    V p[4]; int c = 0;
    const float near = 20;
    for (int k = 0; k < 3; ++k) {
      const V *a = &s[k], *b = &s[(k + 1) % 3];
      if (a->z >= near) p[c++] = *a;
      if ((a->z >= near) != (b->z >= near)) {
        float t = (near - a->z) / (b->z - a->z); V m; const float *fa = (const float *)a, *fb = (const float *)b; float *fm = (float *)&m;
        for (int j = 0; j < 8; ++j) fm[j] = fa[j] + (fb[j] - fa[j]) * t;
        p[c++] = m;
      }
    }
    const int t = which[i], tw = size[t * 2], th = size[t * 2 + 1]; const uint8_t *im = px + at[t];
    for (int f = 2; f < c; ++f) {
      const V *q[3] = {&p[0], &p[f - 1], &p[f]}; float X[3], Y[3], Z[3];
      for (int k = 0; k < 3; ++k) Z[k] = 1 / q[k]->z, X[k] = W * .5f + q[k]->x * focal * Z[k], Y[k] = H * .5f - q[k]->y * focal * Z[k];
      float d = (X[1] - X[0]) * (Y[2] - Y[0]) - (X[2] - X[0]) * (Y[1] - Y[0]);
      if (fabsf(d) < 1e-6f || d * cull > 0) continue;
      int x0 = (int)mx(0, floorf(mn(X[0], mn(X[1], X[2])))), x1 = (int)mn(W - 1, ceilf(mx(X[0], mx(X[1], X[2])))), y0 = (int)mx(0, floorf(mn(Y[0], mn(Y[1], Y[2])))), y1 = (int)mn(H - 1, ceilf(mx(Y[0], mx(Y[1], Y[2]))));
      for (int y = y0; y <= y1; ++y) for (int x = x0; x <= x1; ++x) {
        float fx = x + .5f, fy = y + .5f, B = ((fx - X[0]) * (Y[2] - Y[0]) - (X[2] - X[0]) * (fy - Y[0])) / d, G = ((X[1] - X[0]) * (fy - Y[0]) - (fx - X[0]) * (Y[1] - Y[0])) / d, A = 1 - B - G;
        if (A < 0 || B < 0 || G < 0) continue;
        float z = A * Z[0] + B * Z[1] + G * Z[2];
        if (z <= zb[y * W + x]) continue;
        float a = A * Z[0] / z, b = B * Z[1] / z, g = G * Z[2] / z, u = a * q[0]->u + b * q[1]->u + g * q[2]->u, v = a * q[0]->v + b * q[1]->v + g * q[2]->v;
        int tx = (int)floorf(u * tw) % tw, ty = (int)floorf(v * th) % th; if (tx < 0) tx += tw; if (ty < 0) ty += th;
        const uint8_t *e = im + (ty * tw + tx) * 4;
        if (!pass && e[3] <= 100) continue;
        if (!pass) zb[y * W + x] = z;
        const float cover = pass ? e[3] / 255.f : 1;
        const float l[3] = {a * q[0]->r + b * q[1]->r + g * q[2]->r, a * q[0]->g + b * q[1]->g + g * q[2]->g, a * q[0]->b + b * q[1]->b + g * q[2]->b};
        for (int k = 0; k < 3; ++k) out[(y * W + x) * 3 + k] = (uint8_t)(mn(255, e[k] * l[k]) * cover + out[(y * W + x) * 3 + k] * (1 - cover));
      }
    }
  }
}
