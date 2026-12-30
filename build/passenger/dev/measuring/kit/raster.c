/* raster.c: the slow loop of look.py in C. Compiled by look.py the first time; without a compiler look.py does it itself, slowly. */
#include <math.h>
void raster(int n, const double *q, const double *z, const unsigned char *ok, int W, int H, int *I, double *D, double *B) {
  for (int i = 0; i < n; i++) { if (!ok[i]) continue; const double *a = q + 6 * i, *b = a + 2, *c = a + 4, *zz = z + 3 * i;
    double x0 = fmin(a[0], fmin(b[0], c[0])), x1 = fmax(a[0], fmax(b[0], c[0])), y0 = fmin(a[1], fmin(b[1], c[1])), y1 = fmax(a[1], fmax(b[1], c[1])); if (x1 < 0 || y1 < 0 || x0 > W || y0 > H) continue;
    int X0 = (int)fmax(0, ceil(x0 - .5)), X1 = (int)fmin(W - 1, floor(x1 - .5)), Y0 = (int)fmax(0, ceil(y0 - .5)), Y1 = (int)fmin(H - 1, floor(y1 - .5)); double d = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]);
    for (int y = Y0; y <= Y1; y++) for (int x = X0; x <= X1; x++) { double px = x + .5, py = y + .5, w1 = ((px - a[0]) * (c[1] - a[1]) - (py - a[1]) * (c[0] - a[0])) / d, w2 = ((b[0] - a[0]) * (py - a[1]) - (b[1] - a[1]) * (px - a[0])) / d, w0 = 1 - w1 - w2; if (w0 < -1e-7 || w1 < -1e-7 || w2 < -1e-7) continue;
      double g = w0 / zz[0] + w1 / zz[1] + w2 / zz[2], t = 1 / fmax(g, 1e-9); int k = y * W + x; if (t < D[k]) { D[k] = t; I[k] = i; B[3 * k] = w0 / zz[0] * t; B[3 * k + 1] = w1 / zz[1] * t; B[3 * k + 2] = w2 / zz[2] * t; } } } }
