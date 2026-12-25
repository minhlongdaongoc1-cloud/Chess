// Đổ sáng sơn mài: mỗi điểm ảnh có trọng số bốn chất liệu (vàng lá, son, vỏ trứng, then),
// cộng đèn, vân lá vàng, nét đắp nổi và gợn sóng của cú gõ.
// g++ -O3 -march=native -ffast-math -fopenmp -shared -fPIC lac.cpp -o liblac.so
#include <algorithm>
#include <immintrin.h>
#include <math.h>
#include <stdint.h>
#include <string.h>
#include <vector>
extern "C" {

struct Rip { float u, v, r, w, a; };              // tâm, bán kính mặt sóng, bề rộng, độ dốc
struct Lay {
  float H[9], R[9], L[3];                         // màn hình -> mặt sơn; xoay pháp tuyến; đèn (x, y, cao)
  float amb, dif, sp1, sp2, relief, crink, hole, coat, spot, coatw, fleck, expo, amber, gap, texs, mott, tu, tv;
  int metal, mip, nrip; Rip rip[12];
};

static inline __m128 px4(const uint8_t *p) { int v; memcpy(&v, p, 4); return _mm_cvtepi32_ps(_mm_cvtepu8_epi32(_mm_cvtsi32_si128(v))); }
static inline __m128 samp(const uint8_t *T, int n, float u, float v) {
  float fu = floorf(u), fv = floorf(v); __m128 a = _mm_set1_ps(u - fu), b = _mm_set1_ps(v - fv);
  int x = (int)fu & (n - 1), y = (int)fv & (n - 1), x1 = (x + 1) & (n - 1), y1 = (y + 1) & (n - 1);
  const uint8_t *r0 = T + (long)y * n * 4, *r1 = T + (long)y1 * n * 4;
  __m128 p0 = px4(r0 + x * 4), p1 = px4(r1 + x * 4);
  p0 = _mm_fmadd_ps(_mm_sub_ps(px4(r0 + x1 * 4), p0), a, p0);
  p1 = _mm_fmadd_ps(_mm_sub_ps(px4(r1 + x1 * 4), p1), a, p1);
  return _mm_fmadd_ps(_mm_sub_ps(p1, p0), b, p0);
}
static inline float p8(float x) { x *= x; x *= x; return x * x; }

// W: trọng số RGBA (nhân sẵn alpha); out: ánh sáng tuyến tính RGBA, vẽ chồng lên
void shade(const float *W, float *out, int w, int h, float s, const Lay *P, const uint8_t *const *TG, const uint8_t *const *TE,
           const uint8_t *const *TN, int nt, const float *lut, int ya, int yb) {
  const int m = P->mip, n = nt >> m; const float ts = P->texs / (1 << m), is = 1 / s, tu = P->tu / (1 << m), tv = P->tv / (1 << m);
  const uint8_t *G = TG[m], *E = TE[m], *N = TN[m];
  const float *A = lut + P->metal * 1024 * 3;
  // độ cao để đắp nổi: làm mềm 3 điểm hai chiều
  std::vector<float> B;
  const bool rel = P->relief != 0;
  if (rel) {
    std::vector<float> t((long)w * h); B.resize((long)w * h);
    #pragma omp parallel for schedule(static)
    for (int y = std::max(0, ya - 3); y < std::min(h, yb + 3); y++) { const float *q = W + (long)y * w * 4; float *o = &t[(long)y * w];
      float a = 0, b = q[0] + .6f * q[2] + .25f * q[1];
      for (int x = 0; x < w; x++) { const float *r = q + std::min(x + 1, w - 1) * 4; float c = r[0] + .6f * r[2] + .25f * r[1]; o[x] = a + 2 * b + c; a = b; b = c; } }
    #pragma omp parallel for schedule(static)
    for (int y = std::max(0, ya - 2); y < std::min(h, yb + 2); y++) { const float *a = &t[(long)std::max(y - 1, 0) * w], *b = &t[(long)y * w], *c = &t[(long)std::min(y + 1, h - 1) * w];
      float *o = &B[(long)y * w]; for (int x = 0; x < w; x++) o[x] = (a[x] + 2 * b[x] + c[x]) * (1 / 16.f); }
  }
  const float *H = P->H, *R = P->R;
  #pragma omp parallel for schedule(static)
  for (int y = ya; y < yb; y++) {
    const float Y = (y + .5f) * is;
    for (int x = 0; x < w; x++) {
      const long i = (long)y * w + x; const float *q = W + i * 4; const float a = q[3];
      if (a < .003f) continue;
      const float g = q[0], so = q[1], e = q[2], b = std::max(0.f, a - g - so - e), X = (x + .5f) * is;
      const float iz = 1 / (H[6] * X + H[7] * Y + H[8]), u = (H[0] * X + H[1] * Y + H[2]) * iz, v = (H[3] * X + H[4] * Y + H[5]) * iz;
      float rx = 0, ry = 0;
      for (int k = 0; k < P->nrip; k++) { const Rip &r = P->rip[k]; float du = u - r.u, dv = v - r.v, d = sqrtf(du * du + dv * dv) + 1e-3f, z = (d - r.r) / r.w;
        if (z > -3.2f && z < 2.6f) { float sl = r.a * expf(-z * z * (z < 0 ? .45f : 1.f)) * sinf(2.5f * z) / d; rx += du * sl; ry += dv * sl; } }
      float ex = 0, ey = 0;
      if (rel && x > 1 && y > 1 && x < w - 2 && y < h - 2) { ex = (B[i - 2] - B[i + 2]) * P->relief; ey = (B[i - 2 * w] - B[i + 2 * w]) * P->relief; }
      float lx = P->L[0] - X, ly = P->L[1] - Y, lz = P->L[2]; float il = 1 / sqrtf(lx * lx + ly * ly + lz * lz); lx *= il; ly *= il; lz *= il;
      float hx = lx, hy = ly, hz = lz + 1; il = 1 / sqrtf(hx * hx + hy * hy + hz * hz); hx *= il; hy *= il; hz *= il;
      auto lit = [&](float nx, float ny, float &dl, float &dh) {
        float ax = R[0] * nx + R[1] * ny + R[2], ay = R[3] * nx + R[4] * ny + R[5], az = R[6] * nx + R[7] * ny + R[8], in = 1 / sqrtf(ax * ax + ay * ay + az * az);
        dl = std::max(0.f, (ax * lx + ay * ly + az * lz) * in); dh = std::max(0.f, (ax * hx + ay * hy + az * hz) * in); };
      alignas(16) float o[4], ns[4]; float c[3] = {0, 0, 0}, dl, dh;
      _mm_store_ps(ns, samp(N, n, u * ts + tu, v * ts + tv));
      if (g > .002f) {
        _mm_store_ps(o, samp(G, n, u * ts + tu, v * ts + tv));
        lit((o[0] - 128) * (1 / 127.f) * P->crink + rx + ex, (o[1] - 128) * (1 / 127.f) * P->crink + ry + ey, dl, dh);
        float p = p8(dh), t = o[2] * (1 / 255.f), k = t * (P->amb + P->dif * dl) + P->sp1 * p * dh * dh + P->sp2 * p8(p) * t;
        k *= 1 - .62f * P->amber; float f = std::min(k * 512.f, 1022.f); int j = (int)f; f -= j; const float *l = A + j * 3;
        float ho = std::min(1.f, o[3] * (1 / 255.f) * P->hole);
        for (int z = 0; z < 3; z++) c[z] += g * ((l[z] + (l[z + 3] - l[z]) * f) * (1 - ho) + ho * (z == 0 ? .055f : z == 1 ? .012f : .007f));
      }
      if (so > .002f) {
        lit(rx + ex * .7f + (ns[1] - 128) * .0009f, ry + ey * .7f, dl, dh);
        float t = (ns[0] - 128) * (1 / 127.f) * P->mott, k = std::max(.06f, .72f + .85f * t) * (.35f + .85f * dl), fl = ns[3] * (1 / 255.f);
        c[0] += so * (.470f * k + .30f * fl * p8(dh)); c[1] += so * (.0165f * k * (1 + 1.2f * std::max(0.f, t)) + .16f * fl * p8(dh)); c[2] += so * (.0105f * k);
      }
      if (e > .002f) {
        _mm_store_ps(o, samp(E, n, u * ts + tu, v * ts + tv));
        lit((o[0] - 128) * .0022f + rx + ex, (o[1] - 128) * .0022f + ry + ey, dl, dh);
        float t = o[2] * (1 / 255.f), k = (1 - P->gap + P->gap * t) * (.38f + .74f * dl) + .10f * p8(p8(dh)), ga = o[3] * (1 / 255.f) * P->gap;
        c[0] += e * (.830f * k * (1 - ga) + .045f * ga); c[1] += e * (.735f * k * (1 - ga) + .020f * ga); c[2] += e * (.560f * k * (1 - ga) + .011f * ga);
      }
      if (b > .002f) {
        float fl = ns[3] * (1 / 255.f) * P->fleck, t = 1 + .5f * (ns[0] - 128) * (1 / 127.f);
        if (fl > .01f) { lit((ns[1] - 128) * .011f + rx, (ns[2] - 128) * .011f + ry, dl, dh); fl *= .10f + 2.6f * p8(p8(dh)); }
        c[0] += b * (.0105f * t + .95f * fl); c[1] += b * (.0072f * t + .56f * fl); c[2] += b * (.0060f * t + .14f * fl);
      }
      { // lớp sơn bóng phủ trên cùng: bóng đèn + vệt sáng rộng, méo theo gợn sóng
        float sx = rx + ex * .35f + (ns[2] - 128) * .00022f, sy = ry + ey * .35f + (ns[1] - 128) * .00022f; lit(sx, sy, dl, dh);
        float zx = (X - P->L[0]) / P->coatw - 1.5f * sx, zy = (Y - P->L[1]) / (P->coatw * .62f) - 1.5f * sy;
        float k = P->coat * expf(-(zx * zx + zy * zy)) + P->spot * p8(p8(dh)), f = a * k * (1 - .75f * g / a);
        c[0] += f; c[1] += f * .68f; c[2] += f * .44f;
      }
      float *d = out + i * 4;
      for (int z = 0; z < 3; z++) d[z] = d[z] * (1 - a) + c[z] * P->expo;
      d[3] = d[3] * (1 - a) + a;
    }
  }
}

// Vành quanh một hình bất kỳ: khoảng cách = trộn hai trường khoảng cách, rồi tra dải vật liệu 1 chiều
struct Sdf { float x, y, s; };                     // tâm trên màn hình, tỉ lệ
static inline float sd(const float *A, int sw, int sh, float st, const Sdf &m, float X, float Y) {
  float u = (X - m.x) / m.s / st + sw * .5f, v = (Y - m.y) / m.s / st + sh * .5f, cu = std::min(std::max(u, 0.f), sw - 1.001f), cv = std::min(std::max(v, 0.f), sh - 1.001f);
  int i = (int)cu, j = (int)cv; float a = cu - i, b = cv - j; const float *p = A + (long)j * sw + i;
  float d = (p[0] * (1 - a) + p[1] * a) * (1 - b) + (p[sw] * (1 - a) + p[sw + 1] * a) * b, ox = (u - cu) * st, oy = (v - cv) * st;
  return (d + sqrtf(ox * ox + oy * oy)) * m.s;
}
void rings(float *W, int w, int h, float s, const float *A, const Sdf *ma, const float *B, const Sdf *mb, int sw, int sh, float st, float k,
           const float *prof, int np, float d0, float step) {
  #pragma omp parallel for schedule(static)
  for (int y = 0; y < h; y++) for (int x = 0; x < w; x++) {
    float X = (x + .5f) / s, Y = (y + .5f) / s, d = 0;
    if (k < 1) d += (1 - k) * sd(A, sw, sh, st, *ma, X, Y);
    if (k > 0) d += k * sd(B, sw, sh, st, *mb, X, Y);
    float f = (d - d0) / step; if (f < 0 || f >= np - 1) continue;
    int j = (int)f; f -= j; const float *p = prof + j * 4; float c[4]; for (int z = 0; z < 4; z++) c[z] = p[z] + (p[z + 4] - p[z]) * f;
    if (c[3] < .002f) continue;
    float *o = W + ((long)y * w + x) * 4; for (int z = 0; z < 4; z++) o[z] = o[z] * (1 - c[3]) + c[z];
  }
}

// Bụi vàng: hạt tròn nhỏ, sáng theo từng hạt
void dust(float *out, int w, int h, float s, long n, const float *x, const float *y, const float *r, const float *v, const float *a, const float *lut) {
  for (long i = 0; i < n; i++) {
    float A = a[i]; if (A < .004f) continue;
    float cx = x[i] * s, cy = y[i] * s, rr = r[i] * s; if (rr < .55f) { A *= rr * rr / .3025f; rr = .55f; }
    float R = rr + .5f; int x0 = std::max(0, (int)ceilf(cx - R - .5f)), x1 = std::min(w - 1, (int)floorf(cx + R - .5f)), y0 = std::max(0, (int)ceilf(cy - R - .5f)), y1 = std::min(h - 1, (int)floorf(cy + R - .5f));
    if (x0 > x1 || y0 > y1) continue;
    int j = std::min(std::max((int)(v[i] * 512), 0), 1022); __m128 C = _mm_set_ps(1, lut[j * 3 + 2], lut[j * 3 + 1], lut[j * 3]);
    for (int py = y0; py <= y1; py++) for (int px = x0; px <= x1; px++) { float dx = px + .5f - cx, dy = py + .5f - cy, d = sqrtf(dx * dx + dy * dy); if (d >= R) continue;
      __m128 k = _mm_set1_ps(A * std::min(1.f, R - d)); float *p = out + ((long)py * w + px) * 4; __m128 q = _mm_loadu_ps(p); _mm_storeu_ps(p, _mm_fmadd_ps(_mm_sub_ps(C, q), k, q)); }
  }
}

// Mài tranh: D = tranh ngày (vào và ra), N = tranh đêm, f = trường khoảng cách có nhiễu. Mép mài tới z0:
// ngoài là nét vàng trên then, kế đến một dải son còn nguyên nét, trong cùng là tranh đủ màu; mỗi mép có viền vàng.
void mai(float *D, const float *N, const float *f, long n, float z0, float band, float soft) {
  #pragma omp parallel for schedule(static)
  for (long i = 0; i < n; i++) {
    const float z = z0 - f[i]; float *d = D + i * 4; const float *w = N + i * 4;
    const float k1 = std::min(std::max(z / soft, 0.f), 1.f), k2 = std::min(std::max((z - band) / soft, 0.f), 1.f);
    const float r1 = std::max(0.f, 1 - fabsf(z - 5) / 5) * 1.6f, r2 = std::max(0.f, 1 - fabsf(z - band - 3) / 3.4f) * 1.6f, r3 = std::max(0.f, 1 - fabsf(z - 24) / 1.6f), rim = std::min(1.f, std::max(r1, std::max(r2, r3)));
    float o[4] = {w[0], w[1] + std::max(0.f, w[3] - w[0] - w[1] - w[2]) * k1, w[2], w[3]};
    for (int c = 0; c < 4; c++) { o[c] += (d[c] - o[c]) * k2; o[c] += ((c == 0 || c == 3 ? 1.f : 0.f) - o[c]) * rim; d[c] = o[c]; }
  }
}

// out += g * src (ánh sáng cộng thêm: tia, con trỏ, quầng)
void glow(const float *src, float *out, long n, float g) { for (long i = 0; i < n; i++) if ((i & 3) != 3) out[i] += g * src[i]; }
}
