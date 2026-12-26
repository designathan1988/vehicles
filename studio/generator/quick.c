/* Depth-buffered triangles with interpolated normals: previews in a blink. */
#include <math.h>
void draw(const float *p, const float *n, const int *t, const float *c, long count, int w, int h, float *zb, float *out, int *who) {
  /* p: x, y in pixels, z depth; n: per corner; c: per triangle rgb; out: normal xyz per pixel, who: triangle */
  for (long k = 0; k < count; k++) {
    const float *a = p + 3 * t[3 * k], *b = p + 3 * t[3 * k + 1], *d = p + 3 * t[3 * k + 2];
    if (a[2] < .05f || b[2] < .05f || d[2] < .05f) continue;
    float area = (b[0] - a[0]) * (d[1] - a[1]) - (b[1] - a[1]) * (d[0] - a[0]);
    if (fabsf(area) < 1e-9f) continue;
    float x0 = fminf(a[0], fminf(b[0], d[0])), x1 = fmaxf(a[0], fmaxf(b[0], d[0])), y0 = fminf(a[1], fminf(b[1], d[1])), y1 = fmaxf(a[1], fmaxf(b[1], d[1]));
    int i0 = (int)fmaxf(0, floorf(x0)), i1 = (int)fminf(w - 1, ceilf(x1)), j0 = (int)fmaxf(0, floorf(y0)), j1 = (int)fminf(h - 1, ceilf(y1));
    for (int j = j0; j <= j1; j++) for (int i = i0; i <= i1; i++) {
      float x = i + .5f, y = j + .5f;
      float u = ((x - a[0]) * (d[1] - a[1]) - (y - a[1]) * (d[0] - a[0])) / area, v = ((b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0])) / area;
      if (u < -1e-4f || v < -1e-4f || u + v > 1.0001f) continue;
      float iz = (1 - u - v) / a[2] + u / b[2] + v / d[2], z = 1 / iz;
      long q = (long)j * w + i;
      if (z >= zb[q]) continue;
      zb[q] = z; who[q] = (int)k;
      const float *na = n + 3 * t[3 * k], *nb = n + 3 * t[3 * k + 1], *nd = n + 3 * t[3 * k + 2];
      for (int m = 0; m < 3; m++) out[3 * q + m] = ((1 - u - v) * na[m] / a[2] + u * nb[m] / b[2] + v * nd[m] / d[2]) * z;
    }
  }
}
