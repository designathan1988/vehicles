/* Distance from points to a flat polyline. Built once by fast.py. */
#include <math.h>
void nearest(const double *q, long n, const double *a, const double *b, long m, double *dist, long *seg, double *share, unsigned char *odd) {
#pragma omp parallel for schedule(static)
  for (long i = 0; i < n; i++) {
    double x = q[2 * i], y = q[2 * i + 1], best = 1e300, bt = 0;
    long bk = 0;
    int c = 0;
    for (long k = 0; k < m; k++) {
      double ax = a[2 * k], ay = a[2 * k + 1], dx = b[2 * k] - ax, dy = b[2 * k + 1] - ay, wx = x - ax, wy = y - ay;
      double dd = dx * dx + dy * dy, t = dd > 0 ? (wx * dx + wy * dy) / dd : 0;
      t = t < 0 ? 0 : t > 1 ? 1 : t;
      double ox = wx - t * dx, oy = wy - t * dy, d = ox * ox + oy * oy;
      if (d < best) { best = d; bk = k; bt = t; }
      if ((ay > y) != (ay + dy > y) && x < ax + dx * (y - ay) / dy) c ^= 1;
    }
    dist[i] = sqrt(best); seg[i] = bk; share[i] = bt; odd[i] = (unsigned char)c;
  }
}

/* Openness of places: share of rays over the hemisphere that travel `reach` without a hit, weighed by the cosine. */
#include <stdlib.h>
#include <string.h>
typedef struct { float lo[3], hi[3]; int left, count, first; } Node;
static int build(Node *nodes, int *used, int *order, const float *c, const float *lo, const float *hi, int first, int count) {
  int id = (*used)++;
  Node *n = &nodes[id];
  for (int k = 0; k < 3; k++) { n->lo[k] = 1e30f; n->hi[k] = -1e30f; }
  float cl[3] = {1e30f, 1e30f, 1e30f}, ch[3] = {-1e30f, -1e30f, -1e30f};
  for (int i = first; i < first + count; i++) {
    int t = order[i];
    for (int k = 0; k < 3; k++) {
      if (lo[3 * t + k] < n->lo[k]) n->lo[k] = lo[3 * t + k];
      if (hi[3 * t + k] > n->hi[k]) n->hi[k] = hi[3 * t + k];
      if (c[3 * t + k] < cl[k]) cl[k] = c[3 * t + k];
      if (c[3 * t + k] > ch[k]) ch[k] = c[3 * t + k];
    }
  }
  n->first = first; n->count = count; n->left = -1;
  if (count <= 4) return id;
  int a = 0;
  for (int k = 1; k < 3; k++) if (ch[k] - cl[k] > ch[a] - cl[a]) a = k;
  float mid = (cl[a] + ch[a]) * 0.5f;
  int i = first, j = first + count - 1;
  while (i <= j) { if (c[3 * order[i] + a] < mid) i++; else { int s = order[i]; order[i] = order[j]; order[j--] = s; } }
  int left = i - first;
  if (left == 0 || left == count) left = count / 2;
  nodes[id].count = 0;
  int l = build(nodes, used, order, c, lo, hi, first, left);
  build(nodes, used, order, c, lo, hi, first + left, count - left);
  nodes[id].left = l;
  nodes[id].first = -1;
  return id;
}
void openness(const float *p, const float *nrm, long np, const float *v, const int *t, long nt, const float *dirs, int nd, float reach, float *out) {
  float *c = malloc(nt * 12), *lo = malloc(nt * 12), *hi = malloc(nt * 12);
  int *order = malloc(nt * 4);
  for (long i = 0; i < nt; i++) {
    order[i] = i;
    for (int k = 0; k < 3; k++) {
      float a = v[3 * t[3 * i] + k], b = v[3 * t[3 * i + 1] + k], d = v[3 * t[3 * i + 2] + k];
      lo[3 * i + k] = fminf(a, fminf(b, d)); hi[3 * i + k] = fmaxf(a, fmaxf(b, d)); c[3 * i + k] = (a + b + d) / 3;
    }
  }
  Node *nodes = malloc(sizeof(Node) * (2 * nt + 2));
  int used = 0;
  build(nodes, &used, order, c, lo, hi, 0, nt);
  int *right = malloc(sizeof(int) * used);
  for (int i = used - 1; i >= 0; i--) { /* first index past the subtree */
    right[i] = nodes[i].left < 0 ? i + 1 : right[right[i + 1]]; /* the left child follows its parent, the right one follows the left's subtree */
  }
#pragma omp parallel for schedule(dynamic, 256)
  for (long i = 0; i < np; i++) {
    const float *n = nrm + 3 * i;
    float s = n[2] >= 0 ? 1.f : -1.f, a = -1.f / (s + n[2]), b = n[0] * n[1] * a;
    float X[3] = {1.f + s * n[0] * n[0] * a, s * b, -s * n[0]}, Y[3] = {b, s + n[1] * n[1] * a, -n[1]};
    float o[3], sum = 0;
    for (int k = 0; k < 3; k++) o[k] = p[3 * i + k] + n[k] * 0.0025f;
    for (int d = 0; d < nd; d++) {
      float r[3], inv[3], far = reach;
      for (int k = 0; k < 3; k++) { r[k] = X[k] * dirs[3 * d] + Y[k] * dirs[3 * d + 1] + n[k] * dirs[3 * d + 2]; inv[k] = 1.f / (fabsf(r[k]) < 1e-9f ? 1e-9f : r[k]); }
      int j = 0;
      while (j < used) { /* depth-first walk with skips: children follow their parent */
        const Node *q = &nodes[j];
        float t0 = 0, t1 = far;
        for (int k = 0; k < 3; k++) { float u = (q->lo[k] - o[k]) * inv[k], w = (q->hi[k] - o[k]) * inv[k]; if (u > w) { float z = u; u = w; w = z; } if (u > t0) t0 = u; if (w < t1) t1 = w; }
        if (t0 > t1) { j = right[j]; continue; }
        if (q->left < 0) {
          for (int m = q->first; m < q->first + q->count; m++) {
            const int *f = t + 3 * order[m];
            const float *A = v + 3 * f[0], *B = v + 3 * f[1], *C = v + 3 * f[2];
            float e1[3] = {B[0] - A[0], B[1] - A[1], B[2] - A[2]}, e2[3] = {C[0] - A[0], C[1] - A[1], C[2] - A[2]};
            float h[3] = {r[1] * e2[2] - r[2] * e2[1], r[2] * e2[0] - r[0] * e2[2], r[0] * e2[1] - r[1] * e2[0]};
            float det = e1[0] * h[0] + e1[1] * h[1] + e1[2] * h[2];
            if (fabsf(det) < 1e-12f) continue;
            float g = 1.f / det, w[3] = {o[0] - A[0], o[1] - A[1], o[2] - A[2]};
            float uu = g * (w[0] * h[0] + w[1] * h[1] + w[2] * h[2]);
            if (uu < 0 || uu > 1) continue;
            float z[3] = {w[1] * e1[2] - w[2] * e1[1], w[2] * e1[0] - w[0] * e1[2], w[0] * e1[1] - w[1] * e1[0]};
            float vv = g * (r[0] * z[0] + r[1] * z[1] + r[2] * z[2]);
            if (vv < 0 || uu + vv > 1) continue;
            float tt = g * (e2[0] * z[0] + e2[1] * z[1] + e2[2] * z[2]);
            if (tt > 1e-4f && tt < far) far = tt;
          }
          j = right[j];
        } else j++;
      }
      sum += far >= reach ? 1.f : (far / reach) * (far / reach);
    }
    out[i] = sum / nd;
  }
  free(c); free(lo); free(hi); free(order); free(nodes); free(right);
}
