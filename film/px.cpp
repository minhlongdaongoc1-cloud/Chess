// Phần nặng của máy vẽ: cộng dồn khung con (nhoè chuyển động), hậu kỳ, rắc 1.000.000 chấm.
// g++ -O3 -march=native -fopenmp -shared -fPIC px.cpp -o px.so
#include <immintrin.h>
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <vector>
#include <algorithm>
extern "C" {

// acc += w * half(src); n = số kênh (w*h*4)
void accum(const uint16_t *src, float *acc, long n, float w) {
  const __m256 W = _mm256_set1_ps(w);
  #pragma omp parallel for schedule(static)
  for (long i = 0; i < n; i += 8) {
    __m256 v = _mm256_cvtph_ps(_mm_loadu_si128((const __m128i *)(src + i)));
    _mm256_storeu_ps(acc + i, _mm256_fmadd_ps(v, W, _mm256_loadu_ps(acc + i)));
  }
}
void clearf(float *a, long n) { memset(a, 0, n * sizeof(float)); }

static void box1(const float *s, float *d, int n, int r, int stride) {
  float acc[3] = {0, 0, 0}, inv = 1.f / (2 * r + 1);
  auto at = [&](int i) { return s + (long)std::min(std::max(i, 0), n - 1) * stride; };
  for (int i = -r; i <= r; i++) for (int c = 0; c < 3; c++) acc[c] += at(i)[c];
  for (int i = 0; i < n; i++) {
    float *o = d + (long)i * stride;
    for (int c = 0; c < 3; c++) { o[c] = acc[c] * inv; acc[c] += at(i + r + 1)[c] - at(i - r)[c]; }
  }
}
static void blur(std::vector<float> &a, int w, int h, float sigma) {
  int r = std::max(1, (int)lroundf(sqrtf(4 * sigma * sigma + 1) / 2 - .5f));
  std::vector<float> b(a.size());
  for (int p = 0; p < 3; p++) {
    #pragma omp parallel for
    for (int y = 0; y < h; y++) box1(&a[(long)y * w * 3], &b[(long)y * w * 3], w, r, 3);
    #pragma omp parallel for
    for (int x = 0; x < w; x++) box1(&b[(long)x * 3], &a[(long)x * 3], h, r, w * 3);
  }
}

static float LUT[4098]; static bool lutok = false;
static void mklut() {
  for (int i = 0; i < 4098; i++) { double x = i / 4096.0; x *= x;
    LUT[i] = (float)(255.0 * (x <= 0.0031308 ? 12.92 * x : 1.055 * pow(x, 1 / 2.4) - 0.055)); }
  lutok = true;
}
struct Look { float bloom, bloom_sigma, halo, halo_sigma, vig, grain, paper, lift; int px, py; unsigned seed; };

// acc: RGBA tuyến tính -> rgb24 (sRGB)
void post(const float *acc, uint8_t *out, int w, int h, const Look *L, const float *noise, const float *paper, int nt) {
  if (!lutok) mklut();
  const int q = 4; int bw = (w + q - 1) / q, bh = (h + q - 1) / q;
  std::vector<float> a, b;
  bool B = L->bloom > 0, Hh = L->halo > 0;
  if (B || Hh) {
    a.assign((long)bw * bh * 3, 0.f);
    #pragma omp parallel for
    for (int y = 0; y < bh; y++) for (int x = 0; x < bw; x++) {
      float s[3] = {0, 0, 0}; int n = 0;
      for (int j = y * q; j < std::min(h, y * q + q); j++) for (int i = x * q; i < std::min(w, x * q + q); i++) {
        const float *p = acc + ((long)j * w + i) * 4; s[0] += p[0]; s[1] += p[1]; s[2] += p[2]; n++; }
      for (int c = 0; c < 3; c++) a[((long)y * bw + x) * 3 + c] = s[c] / n;
    }
    if (Hh) { b = a; blur(b, bw, bh, L->halo_sigma / q); }
    if (B) blur(a, bw, bh, L->bloom_sigma / q);
  }
  float cx = w * .5f, cy = h * .5f, ir2 = 1.f / (cx * cx + cy * cy);
  #pragma omp parallel for schedule(static)
  for (int y = 0; y < h; y++) {
    unsigned s = (L->seed * 2654435761u) ^ ((unsigned)y * 40503u); s ^= s >> 13; s *= 0x5bd1e995; s ^= s >> 15;
    const float *nz = noise + (long)((L->seed * 7919u + y) % nt) * nt; unsigned nx = (L->seed * 104729u) % nt;
    const float *pp = paper + (long)((((y + L->py) % nt) + nt) % nt) * nt;
    float fy = (y + .5f) / q - .5f; int y0 = (int)floorf(fy); float ty = fy - y0;
    int ya = std::max(0, y0), yb = std::min(bh - 1, y0 + 1);
    for (int x = 0; x < w; x++) {
      const float *p = acc + ((long)y * w + x) * 4; float v[3] = {p[0], p[1], p[2]};
      if (B || Hh) {
        float fx = (x + .5f) / q - .5f; int x0 = (int)floorf(fx); float tx = fx - x0;
        int xa = std::max(0, x0), xb = std::min(bw - 1, x0 + 1);
        long i00 = ((long)ya * bw + xa) * 3, i01 = ((long)ya * bw + xb) * 3, i10 = ((long)yb * bw + xa) * 3, i11 = ((long)yb * bw + xb) * 3;
        float w00 = (1 - tx) * (1 - ty), w01 = tx * (1 - ty), w10 = (1 - tx) * ty, w11 = tx * ty;
        for (int c = 0; c < 3; c++) {
          float o = v[c];
          if (B) v[c] += L->bloom * (a[i00 + c] * w00 + a[i01 + c] * w01 + a[i10 + c] * w10 + a[i11 + c] * w11 - o);
          if (Hh) v[c] += L->halo * (b[i00 + c] * w00 + b[i01 + c] * w01 + b[i10 + c] * w10 + b[i11 + c] * w11) * (c == 0 ? 1.f : c == 1 ? .55f : .35f);
        }
      }
      float dx = x + .5f - cx, dy = y + .5f - cy, vg = 1 - L->vig * (dx * dx + dy * dy) * ir2;
      float pm = 1 + L->paper * pp[(unsigned)((((x + L->px) % nt) + nt) % nt)];
      float g = nz[(x + nx) % nt];
      for (int c = 0; c < 3; c++) {
        float u = v[c] * vg * pm + L->lift; u = u < 0 ? 0 : u; if (u > .92f) u = .92f + .08f * (1 - expf(-(u - .92f) / .08f));
        float k = sqrtf(u) * 4096.f; int i = (int)k; if (i > 4096) i = 4096;
        float e = LUT[i] + (LUT[i + 1] - LUT[i]) * (k - i);
        float amp = L->grain * (.45f + .55f * (1 - e / 255.f)) ;
        s = s * 1664525u + 1013904223u; float d = ((s >> 16) & 0xffff) / 65536.f; s = s * 1664525u + 1013904223u; d += ((s >> 16) & 0xffff) / 65536.f - 1.f;
        e += g * amp + d * .5f; out[((long)y * w + x) * 3 + c] = (uint8_t)std::min(255.f, std::max(0.f, e + .5f));
      }
    }
  }
}

// --- 1.000.000 chấm ------------------------------------------------------------------
// Vẽ thẳng lên đệm RGBA half của Skia (premultiplied, tuyến tính).
struct Field {
  float cx, cy, R;                 // tâm, bán kính đĩa (px thật)
  float u, r0, r1;                 // thời gian từ lúc tách; bán kính chấm trước / sau (px, hoặc đơn vị đĩa khi 3D)
  float spin, swirl;               // góc quay, độ xoáy vi sai
  float A, eps;                    // độ sâu giếng, độ nhọn đáy
  float rip, ripk, ripw;           // gợn sóng: biên độ, số sóng, pha
  float m[12];                     // ma trận 3x4 khi mode = 1
  float focus, coc, fog0, fog1, alpha, deep, grow, lit;
  float bg[3];
  int mode, nl; float dtl;
};
static inline void dab(uint16_t *dst, int w, int h, float x, float y, float r, float cr, float cg, float cb, float A) {
  if (r < .5f) { A *= r * r * 4; r = .5f; }
  if (A < .002f) return;
  float R = r + .5f; int x0 = (int)ceilf(x - R - .5f), x1 = (int)floorf(x + R - .5f), y0 = (int)ceilf(y - R - .5f), y1 = (int)floorf(y + R - .5f);
  if (x1 < 0 || y1 < 0 || x0 >= w || y0 >= h) return;
  x0 = std::max(x0, 0); y0 = std::max(y0, 0); x1 = std::min(x1, w - 1); y1 = std::min(y1, h - 1);
  __m128 C = _mm_set_ps(1, cb, cg, cr); float R2 = R * R, in = r - .5f, in2 = in > 0 ? in * in : 0;
  for (int j = y0; j <= y1; j++) { float dy = j + .5f - y; uint16_t *p = dst + ((long)j * w + x0) * 4;
    for (int k = x0; k <= x1; k++, p += 4) { float dx = k + .5f - x, d2 = dx * dx + dy * dy; if (d2 >= R2) continue;
      float cov = d2 <= in2 ? 1.f : std::min(1.f, R - sqrtf(d2)); cov *= A;
      __m128 q = _mm_cvtph_ps(_mm_loadl_epi64((const __m128i *)p));
      q = _mm_add_ps(q, _mm_mul_ps(_mm_sub_ps(C, q), _mm_set1_ps(cov)));
      _mm_storel_epi64((__m128i *)p, _mm_cvtps_ph(q, 0)); } }
}
void field(uint16_t *dst, int w, int h, const Field *F, long n, const float *p0, const float *p1,
           const float *c0, const float *c1, const float *dl, const float *lut) {
  float lA = 1.f / logf(F->eps / (1 + F->eps));
  for (long i = 0; i < n; i++) {
    float v = (F->u - dl[i]) / F->dtl, e = 0;
    if (v > 0) { int k = (int)v; e = k >= F->nl - 1 ? lut[F->nl - 1] : lut[k] + (lut[k + 1] - lut[k]) * (v - k); }
    float X = p0[i * 2] + (p1[i * 2] - p0[i * 2]) * e, Y = p0[i * 2 + 1] + (p1[i * 2 + 1] - p0[i * 2 + 1]) * e;
    float q = std::min(1.f, e * 1.25f); q = q < 0 ? 0 : q;
    float r = F->r0 + (F->r1 - F->r0) * q;
    float cr = c0[i * 3] + (c1[i * 3] - c0[i * 3]) * q, cg = c0[i * 3 + 1] + (c1[i * 3 + 1] - c0[i * 3 + 1]) * q, cb = c0[i * 3 + 2] + (c1[i * 3 + 2] - c0[i * 3 + 2]) * q;
    if (F->mode == 0) { dab(dst, w, h, F->cx + X * F->R, F->cy + Y * F->R, r, cr, cg, cb, F->alpha); continue; }
    float rho = sqrtf(X * X + Y * Y) + 1e-6f, a = F->spin + F->swirl / (rho + .10f), ca = cosf(a), sa = sinf(a);
    float x = X * ca - Y * sa, y = X * sa + Y * ca;
    float L = logf((rho + F->eps) / (1 + F->eps)) * lA;
    float z = -F->A * L + F->rip * sinf(rho * F->ripk - F->ripw) * (1 - L * L) * (1.05f - rho);
    const float *m = F->m; float ww = m[8] * x + m[9] * y + m[10] * z + m[11]; if (ww < .02f) continue;
    float iw = 1.f / ww, sx = (m[0] * x + m[1] * y + m[2] * z + m[3]) * iw, sy = (m[4] * x + m[5] * y + m[6] * z + m[7]) * iw;
    float rs = r * F->R * iw * (1 + F->grow * L), cc = F->coc * fabsf(iw - F->focus) * F->R, rr = sqrtf(rs * rs + cc * cc);
    if (sx < -rr || sy < -rr || sx > w + rr || sy > h + rr) continue;
    float al = F->alpha * rs * rs / (rr * rr), fg = std::min(1.f, std::max(0.f, (ww - F->fog0) / (F->fog1 - F->fog0))), dk = (1 - F->deep * L) * (1 - fg);
    if (F->lit > 0) {   // ánh sáng xiên từ trên trái: đọc ra lòng giếng
      float hp = -F->A * lA / (rho + F->eps), lam = (hp * .58f * (x + y) / rho + .57f) / (.57f * sqrtf(1 + hp * hp));
      dk *= 1 + F->lit * (std::min(1.7f, std::max(.05f, lam)) - 1); }
    dab(dst, w, h, sx, sy, rr, F->bg[0] + (cr - F->bg[0]) * dk, F->bg[1] + (cg - F->bg[1]) * dk, F->bg[2] + (cb - F->bg[2]) * dk, al);
  }
}
}
