#include <math.h>
// Fills a depth picture with the nearest triangle and its place in it. v: screen x, y, depth for each corner.
void raster(const double *v, const int *t, long nt, int w, int h, float *z, int *id, float *ba, float *bb) {
  for (long k = 0; k < nt; k++) {
    const double *a = v + 3 * t[3 * k], *b = v + 3 * t[3 * k + 1], *c = v + 3 * t[3 * k + 2];
    if (a[2] < .05 || b[2] < .05 || c[2] < .05) continue;
    double det = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]);
    if (fabs(det) < 1e-9) continue;
    int x0 = fmax(0, floor(fmin(a[0], fmin(b[0], c[0])))), x1 = fmin(w - 1, ceil(fmax(a[0], fmax(b[0], c[0]))));
    int y0 = fmax(0, floor(fmin(a[1], fmin(b[1], c[1])))), y1 = fmin(h - 1, ceil(fmax(a[1], fmax(b[1], c[1]))));
    for (int y = y0; y <= y1; y++) for (int x = x0; x <= x1; x++) {
      double px = x + .5, py = y + .5;
      double u = ((px - a[0]) * (c[1] - a[1]) - (py - a[1]) * (c[0] - a[0])) / det, q = ((b[0] - a[0]) * (py - a[1]) - (b[1] - a[1]) * (px - a[0])) / det;
      if (u < 0 || q < 0 || u + q > 1) continue;
      double d = 1 / ((1 - u - q) / a[2] + u / b[2] + q / c[2]);
      long i = (long)y * w + x;
      if (d < z[i]) { z[i] = d; id[i] = k; ba[i] = u * d / b[2]; bb[i] = q * d / c[2]; }
    }
  }
}
