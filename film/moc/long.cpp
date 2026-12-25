// Bộ dựng lông: mỗi sợi là một đường cong thật, đổ bóng qua khối mật độ, nhiều mẫu thời gian trong một khung hình.
//   g++ -O3 -march=native -ffast-math -fopenmp -shared -fPIC long.cpp -o liblong.so
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <vector>
#include <omp.h>

struct Fur {                      // một bó lông
    long n; long K;               // số sợi, số đốt mỗi sợi
    const float *P, *V;           // gốc sợi giữa lúc mở màn trập; quãng gốc đi được trong lúc mở
    const float *D, *F, *VF;      // hướng mọc (đơn vị), lực uốn, độ đổi của lực uốn
    const float *Q, *N;           // vectơ tới tâm chùm lông, pháp tuyến của da
    const float *C0, *C1;         // màu gốc sợi, màu ngọn (tuyến tính)
    const float *A;               // 8 số: dài, rộng, xoăn, tần số xoăn, pha, độ chụm, thứ tự tỉa [0,1], tự sáng
    float dens;                   // số sợi trên một đơn vị diện tích; > 0 thì tự tỉa bớt khi ở xa
    float taper, tip;             // độ thon, bề rộng phần ngọn (hạt lúa)
    float kd, ks, ks2, gloss, shift, tt, root, two;
};
struct Mesh {
    long nv, nt;
    const float *P, *V, *N, *UV, *C;
    const int32_t *I;
    const float *tex; long tw, th;
    float spec, gloss, coat, sheen, emis, wrap, occ, two;
};
struct Light { float d[3], e[3], wrap, k, spec; int32_t vol; };
struct Cam { float a[12], b[12], f, cx, cy, focus, lens; };       // ma trận 3x4 lúc mở và lúc đóng màn trập
struct Env { float sky[3], gnd[3], fill[3], fog[3], fogk, fog0, aok; int32_t aovol; float box; };

static inline uint32_t hs(uint32_t x) { x ^= x >> 16; x *= 0x7feb352dU; x ^= x >> 15; x *= 0x846ca68bU; return x ^ (x >> 16); }
static inline float h1(uint32_t x) { return (hs(x) >> 8) * (1.f / 16777216.f); }
static inline float dot(const float *a, const float *b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }
static inline void nrm(float *a) { float k = 1.f / std::sqrt(dot(a, a) + 1e-20f); a[0] *= k; a[1] *= k; a[2] *= k; }
static inline float cl(float x) { return x < 0 ? 0 : x > 1 ? 1 : x; }
static inline float ex(float x) { x = x < 0 ? 0 : x; return 1.f / (1.f + x + .48f * x * x + .235f * x * x * x); }   // ~ e^-x
static inline float ss(float a, float b, float x) { x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x); }

// ---------------------------------------------------------------- khối mật độ nhìn từ đèn
struct Vol {
    int nx = 0, ny = 0, nz = 0;
    float c[3], u[3], v[3], w[3], r = 1, rz = 1;
    std::vector<float> g;
    void init(const float *d, const float *cc, float rr, float rrz, int n, int m) {
        nx = ny = n; nz = m; r = rr; rz = rrz;
        for (int i = 0; i < 3; i++) c[i] = cc[i], w[i] = -d[i];
        nrm(w);
        float a[3] = {0, 1, 0};
        if (std::fabs(w[1]) > .9f) a[0] = 1, a[1] = 0;
        u[0] = a[1] * w[2] - a[2] * w[1]; u[1] = a[2] * w[0] - a[0] * w[2]; u[2] = a[0] * w[1] - a[1] * w[0]; nrm(u);
        v[0] = w[1] * u[2] - w[2] * u[1]; v[1] = w[2] * u[0] - w[0] * u[2]; v[2] = w[0] * u[1] - w[1] * u[0];
        g.assign((size_t)nx * ny * nz, 0.f);
    }
    inline void to(const float *p, float &a, float &b, float &k) const {
        float q[3] = {p[0] - c[0], p[1] - c[1], p[2] - c[2]};
        a = (dot(q, u) / r * .5f + .5f) * nx - .5f; b = (dot(q, v) / r * .5f + .5f) * ny - .5f; k = (dot(q, w) / rz * .5f + .5f) * nz;
    }
    inline void put(const float *p, float od) {
        float a, b, k; to(p, a, b, k);
        if (a < 0 || b < 0 || a >= nx - 1 || b >= ny - 1 || k >= nz) return;
        int i = (int)a, j = (int)b, l = k < 0 ? 0 : (int)k; a -= i; b -= j;
        float *q = &g[((size_t)l * ny + j) * nx + i];
        q[0] += od * (1 - a) * (1 - b); q[1] += od * a * (1 - b); q[nx] += od * (1 - a) * b; q[nx + 1] += od * a * b;
    }
    void sum() {
        size_t m = (size_t)nx * ny;
        for (int l = 1; l < nz; l++) { float *q = &g[l * m], *p = q - m;
            for (size_t i = 0; i < m; i++) q[i] += p[i]; }
    }
    inline float get(const float *p, float bias = 1.35f) const {
        float a, b, k; to(p, a, b, k); k -= bias;
        if (a < 0 || b < 0 || a >= nx - 1 || b >= ny - 1 || k < 0) return 0;
        if (k > nz - 1.001f) k = nz - 1.001f;
        int i = (int)a, j = (int)b, l = (int)k; a -= i; b -= j; k -= l;
        const float *q = &g[((size_t)l * ny + j) * nx + i], *t = l + 1 < nz ? q + (size_t)nx * ny : q;
        float x = (q[0] * (1 - a) + q[1] * a) * (1 - b) + (q[nx] * (1 - a) + q[nx + 1] * a) * b;
        float y = (t[0] * (1 - a) + t[1] * a) * (1 - b) + (t[nx] * (1 - a) + t[nx + 1] * a) * b;
        return x + (y - x) * k;
    }
};
static Vol VOL[4];
static Light LT[4]; static int NL = 0;
static Env EN;
static Cam CM;
static float EYE[3];
static int W, H;

// các đỉnh đã tô màu, chờ vẽ
static std::vector<float> VX, VY, VZ, UX, UY, UZ, CR, CG, CB, WD;
static std::vector<int32_t> SK;       // số đốt của từng sợi
static std::vector<uint32_t> SID;
static std::vector<size_t> SO;
static std::vector<Mesh> ME;

static const int KM = 24;
static inline void gen(const Fur &B, long i, float X[][3]) {
    const float *P = B.P + 3 * i, *D = B.D + 3 * i, *F = B.F + 3 * i, *A = B.A + 8 * i;
    int K = (int)B.K;
    float h = A[0] / K, e[3] = {0, 0, 0}, g[3] = {0, 0, 0};
    bool curl = A[2] > 1e-4f;
    if (curl) {
        float a[3] = {D[1], D[2], D[0]};
        e[0] = a[1] * D[2] - a[2] * D[1]; e[1] = a[2] * D[0] - a[0] * D[2]; e[2] = a[0] * D[1] - a[1] * D[0]; nrm(e);
        g[0] = e[1] * D[2] - e[2] * D[1]; g[1] = e[2] * D[0] - e[0] * D[2]; g[2] = e[0] * D[1] - e[1] * D[0];
    }
    X[0][0] = P[0]; X[0][1] = P[1]; X[0][2] = P[2];
    for (int k = 0; k < K; k++) {
        float s = (k + .5f) / K, d[3] = {D[0] + F[0] * s, D[1] + F[1] * s, D[2] + F[2] * s};
        if (curl) {
            float a = A[4] + A[3] * s, c = std::cos(a) * A[2], t = std::sin(a) * A[2];
            for (int j = 0; j < 3; j++) d[j] += e[j] * c + g[j] * t;
        }
        nrm(d);
        for (int j = 0; j < 3; j++) X[k + 1][j] = X[k][j] + d[j] * h;
    }
    if (A[5] > 0 && B.Q) {
        const float *Q = B.Q + 3 * i;
        for (int k = 1; k <= K; k++) { float s = (float)k / K, c = A[5] * s * std::sqrt(s); for (int j = 0; j < 3; j++) X[k][j] += Q[j] * c; }
    }
}

static inline void fog(const float *p, float *c) {
    if (EN.fogk <= 0) return;
    float d[3] = {p[0] - EYE[0], p[1] - EYE[1], p[2] - EYE[2]}, t = std::sqrt(dot(d, d)) - EN.fog0;
    float k = 1 - ex((t > 0 ? t : 0) * EN.fogk);
    for (int j = 0; j < 3; j++) c[j] += (EN.fog[j] - c[j]) * k;
}

extern "C" {

void setup(int w, int h, const Cam *c, const Light *l, int nl, const Env *e, const float *vc, const float *vr, int res, int nz) {
    W = w; H = h; CM = *c; NL = nl; EN = *e;
    for (int i = 0; i < nl; i++) LT[i] = l[i], nrm(LT[i].d);
    float M[12]; for (int i = 0; i < 12; i++) M[i] = .5f * (c->a[i] + c->b[i]);
    for (int j = 0; j < 3; j++) EYE[j] = -(M[j] * M[3] + M[4 + j] * M[7] + M[8 + j] * M[11]);
    for (int i = 0; i < nl; i++) if (l[i].vol >= 0) VOL[l[i].vol].init(l[i].d, vc, vr[0], vr[1], res, nz);
    if (e->aovol >= 0) { float up[3] = {0.05f, 1, 0.08f}; VOL[e->aovol].init(up, vc, vr[0], vr[1], res, nz); }
    for (auto *q : {&VX, &VY, &VZ, &UX, &UY, &UZ, &CR, &CG, &CB, &WD}) q->clear();
    SK.clear(); SID.clear(); SO.clear(); ME.clear();
}

// lông và khối đặc che sáng: gọi cho mọi vật trước, rồi volsum()
void occ_fur(const Fur *B, int step, float k) {
    std::vector<int> vs; for (int i = 0; i < NL; i++) if (LT[i].vol >= 0) vs.push_back(LT[i].vol);
    if (EN.aovol >= 0) vs.push_back(EN.aovol);
    int nv = vs.size();
    #pragma omp parallel for num_threads(std::min(nv, omp_get_max_threads()))
    for (int q = 0; q < nv; q++) {
        Vol &G = VOL[vs[q]];
        float cell = 4 * G.r * G.r / (G.nx * G.ny), X[KM + 1][3];
        for (long i = 0; i < B->n; i += step) {
            const float *A = B->A + 8 * i;
            if (A[0] <= 1e-5f || A[1] <= 0) continue;
            gen(*B, i, X);
            for (int j = 1; j <= B->K; j++) {
                float t[3] = {X[j][0] - X[j - 1][0], X[j][1] - X[j - 1][1], X[j][2] - X[j - 1][2]}, l2 = dot(t, t), c = dot(t, G.w);
                float s = (float)j / B->K, area = std::sqrt(std::max(0.f, l2 - c * c)) * A[1] * (1 - s * B->taper);
                float m[3] = {.5f * (X[j][0] + X[j - 1][0]), .5f * (X[j][1] + X[j - 1][1]), .5f * (X[j][2] + X[j - 1][2])};
                G.put(m, k * step * area / cell);
            }
        }
    }
}
void occ_mesh(const Mesh *M) {
    if (M->occ <= 0) return;
    for (int q = 0; q < 4; q++) {
        Vol &G = VOL[q]; if (!G.nx) continue;
        float st = 1.5f * G.r / G.nx, cell = 4 * G.r * G.r / (G.nx * G.ny);
        for (long t = 0; t < M->nt; t++) {
            const int32_t *I = M->I + 3 * t; const float *a = M->P + 3 * I[0], *b = M->P + 3 * I[1], *c = M->P + 3 * I[2];
            float e[3], f[3]; for (int j = 0; j < 3; j++) e[j] = b[j] - a[j], f[j] = c[j] - a[j];
            float l = std::sqrt(std::max(dot(e, e), dot(f, f))); int n = std::min(64, 1 + (int)(l / st));
            float x[3] = {e[1] * f[2] - e[2] * f[1], e[2] * f[0] - e[0] * f[2], e[0] * f[1] - e[1] * f[0]}, ar = .5f * std::sqrt(dot(x, x));
            float o = M->occ * std::min(1.5f, ar / (.5f * n * (n + 1)) / cell);   // rải đều theo diện tích để bóng không bị vằn
            for (int i = 0; i < n; i++) for (int k = 0; k + i < n; k++) {
                float x = (i + .33f) / n, y = (k + .33f) / n, p[3]; for (int j = 0; j < 3; j++) p[j] = a[j] + e[j] * x + f[j] * y;
                G.put(p, o);
            }
        }
    }
}
void volsum() {
    #pragma omp parallel for
    for (int q = 0; q < 4; q++) if (VOL[q].nx) VOL[q].sum();
}
void volfree() { for (auto &v : VOL) v.nx = 0; }
void od(int q, long n, const float *P, float *out) { for (long i = 0; i < n; i++) out[i] = VOL[q].get(P + 3 * i); }

// sinh sợi, bỏ sợi khuất và sợi ngoài khung, tô màu từng đỉnh
void add_fur(const Fur *Bp) {
    const Fur &B = *Bp; int K = (int)B.K;
    float M[12]; for (int i = 0; i < 12; i++) M[i] = .5f * (CM.a[i] + CM.b[i]);
    std::vector<uint32_t> keep; std::vector<float> wk; keep.reserve(B.n); wk.reserve(B.n);
    for (long i = 0; i < B.n; i++) {
        const float *P = B.P + 3 * i, *N = B.N + 3 * i, *A = B.A + 8 * i;
        if (A[0] <= 1e-5f || A[1] <= 0) continue;
        float L = A[0] + (B.Q && A[5] > 0 ? .08f : 0.f), z = dot(M + 8, P) + M[11];
        if (z < -L) continue;
        float zz = std::max(z, .02f), mg = CM.f * L / zz + 60 + CM.lens * std::fabs(1 - CM.focus / zz), x = CM.cx + CM.f * (dot(M, P) + M[3]) / zz, y = CM.cy - CM.f * (dot(M + 4, P) + M[7]) / zz;
        if (z > L && (x < -mg || y < -mg || x > W + mg || y > H + mg)) continue;
        if (!B.two) {
            float v[3] = {EYE[0] - P[0], EYE[1] - P[1], EYE[2] - P[2]};
            if (dot(v, N) < -.55f * std::sqrt(dot(v, v))) continue;
        }
        float k = 1;
        if (B.dens > 0) {                                                  // khoảng 0,9 sợi trên mỗi điểm ảnh là đủ kín
            float px = CM.f / std::max(z, .05f); k = cl(px * px * .9f / B.dens); if (k < .02f) k = .02f;
            if (A[6] > k) continue;
        }
        keep.push_back(i); wk.push_back(1 / k);
    }
    size_t n = keep.size(), o = VX.size(), sb = SK.size();
    for (auto *q : {&VX, &VY, &VZ, &UX, &UY, &UZ, &CR, &CG, &CB, &WD}) q->resize(o + n * (K + 1));
    SK.resize(sb + n, K); SID.resize(sb + n); SO.resize(sb + n);
    static uint32_t salt = 0; salt = (uint32_t)(sb * 7919 + 13);
    #pragma omp parallel for schedule(static, 4096)
    for (size_t e = 0; e < n; e++) {
        long i = keep[e]; float X[KM + 1][3]; gen(B, i, X);
        const float *A = B.A + 8 * i, *N = B.N + 3 * i, *c0 = B.C0 + 3 * i, *c1 = B.C1 + 3 * i, *V = B.V ? B.V + 3 * i : nullptr, *VF = B.VF ? B.VF + 3 * i : nullptr;
        size_t v = o + e * (K + 1); SO[sb + e] = v; SID[sb + e] = salt + (uint32_t)i;
        for (int k = 0; k <= K; k++) {
            float s = (float)k / K, T[3]; int a = k ? k - 1 : 0, b = k < K ? k + 1 : K;
            for (int j = 0; j < 3; j++) T[j] = X[b][j] - X[a][j]; nrm(T);
            const float *p = X[k];
            float C[3]; for (int j = 0; j < 3; j++) C[j] = c0[j] + (c1[j] - c0[j]) * s;
            float vw[3] = {EYE[0] - p[0], EYE[1] - p[1], EYE[2] - p[2]}; nrm(vw);
            float out[3] = {0, 0, 0}, rd = B.root + (1 - B.root) * std::sqrt(s);
            for (int l = 0; l < NL; l++) {
                const Light &Q = LT[l]; float dp = Q.vol >= 0 ? VOL[Q.vol].get(p) * Q.k : 0, tr[3];
                for (int j = 0; j < 3; j++) tr[j] = ex(dp * (.16f + 1.05f * (1 - std::min(C[j], 1.f))));
                float tl = dot(T, Q.d), st = std::sqrt(std::max(0.f, 1 - tl * tl)), nl = cl((dot(N, Q.d) + Q.wrap) / (1 + Q.wrap)), lv = dot(Q.d, vw);
                float h[3] = {Q.d[0] + vw[0], Q.d[1] + vw[1], Q.d[2] + vw[2]}; nrm(h);
                float df = B.kd * (.3f + .7f * st) * nl, s1 = 0, s2 = 0, g = (tr[0] + tr[1] + tr[2]) * .333f;
                float t1[3] = {T[0] + N[0] * B.shift, T[1] + N[1] * B.shift, T[2] + N[2] * B.shift}; nrm(t1);
                float t2[3] = {T[0] - N[0] * B.shift * 1.6f, T[1] - N[1] * B.shift * 1.6f, T[2] - N[2] * B.shift * 1.6f}; nrm(t2);
                float a1 = dot(t1, h), a2 = dot(t2, h), sh = ss(-.35f, .35f, dot(N, Q.d));
                s1 = std::pow(std::max(0.f, 1 - a1 * a1), B.gloss * .5f) * B.ks * sh * Q.spec;
                s2 = std::pow(std::max(0.f, 1 - a2 * a2), B.gloss * .16f) * B.ks2 * sh * Q.spec;
                float fw = std::max(0.f, -lv); float tt = B.tt * fw * fw * fw * st;
                for (int j = 0; j < 3; j++) out[j] += Q.e[j] * (C[j] * tr[j] * (df + s2) + g * s1 + C[j] * (.35f + .65f * C[j]) * tr[j] * tt);
            }
            float ao = EN.aovol >= 0 ? VOL[EN.aovol].get(p) * EN.aok : 0, up = .5f + .5f * N[1];
            for (int j = 0; j < 3; j++) {
                float ab = .16f + 1.05f * (1 - std::min(C[j], 1.f));
                out[j] += C[j] * (EN.sky[j] * (.25f + .75f * up) * ex(ao * ab) + EN.gnd[j] * (1 - up) + EN.fill[j]) * rd + C[j] * A[7];
            }
            fog(p, out);
            VX[v + k] = p[0]; VY[v + k] = p[1]; VZ[v + k] = p[2];
            float q = .5f * A[0] * s * s;
            UX[v + k] = (V ? V[0] : 0) + (VF ? VF[0] * q : 0); UY[v + k] = (V ? V[1] : 0) + (VF ? VF[1] * q : 0); UZ[v + k] = (V ? V[2] : 0) + (VF ? VF[2] * q : 0);
            CR[v + k] = out[0]; CG[v + k] = out[1]; CB[v + k] = out[2];
            float w = 1 - s * B.taper; if (B.tip > 0) w = std::max(w, 0.f) + B.tip * ss(.62f, .74f, s) * (1 - ss(.9f, 1.f, s));
            WD[v + k] = A[1] * w * wk[e];
        }
    }
}
void add_mesh(const Mesh *M) { ME.push_back(*M); }
long count() { return (long)SK.size(); }

struct Px { float q, r, g, b; };

static inline void seg(Px *Bf, float x0, float y0, float q0, float x1, float y1, float q1, const float *a, const float *b, float w0, float w1) {
    float dx = x1 - x0, dy = y1 - y0, ax = std::fabs(dx), ay = std::fabs(dy);
    bool st = ay > ax;                                                    // đi dọc theo trục dài
    if (st) { std::swap(x0, y0); std::swap(x1, y1); std::swap(dx, dy); std::swap(ax, ay); }
    if (ax < 1e-6f) return;
    int LM = st ? H : W, SM = st ? W : H;
    float m = dy / dx, sl = std::sqrt(1 + m * m), iv = 1 / dx;
    float lo = std::min(x0, x1), hi = std::max(x0, x1);
    int i0 = std::max(0, (int)std::ceil(lo - .5f)), i1 = std::min(LM - 1, (int)std::ceil(hi - .5f) - 1);
    for (int i = i0; i <= i1; i++) {
        float t = (i + .5f - x0) * iv, y = y0 + t * dy, w = (w0 + (w1 - w0) * t) * sl * .5f, q = q0 + (q1 - q0) * t;
        int j0 = (int)std::ceil(y - w - .5f), j1 = (int)std::ceil(y + w - .5f) - 1;
        if (j0 < 0) j0 = 0; if (j1 > SM - 1) j1 = SM - 1;
        for (int j = j0; j <= j1; j++) {
            Px &p = st ? Bf[(size_t)i * W + j] : Bf[(size_t)j * W + i];
            if (q <= p.q) continue;
            float k = 1;
            if (w > 1.2f) { float u = (j + .5f - y) / w; k = .62f + .5f * std::sqrt(std::max(0.f, 1 - u * u)); }   // sợi to thì tròn như ống
            p.q = q; p.r = (a[0] + (b[0] - a[0]) * t) * k; p.g = (a[1] + (b[1] - a[1]) * t) * k; p.b = (a[2] + (b[2] - a[2]) * t) * k;
        }
    }
}

static inline float box(const float *r, const float *d, float a, float b) {                                       // hộp đèn mềm phản chiếu trên mặt bóng
    float u[3] = {d[2], 0, -d[0]}; nrm(u);
    float v[3] = {u[1] * d[2] - u[2] * d[1], u[2] * d[0] - u[0] * d[2], u[0] * d[1] - u[1] * d[0]}, c = dot(r, d);
    if (c <= .05f) return 0;
    float x = std::fabs(dot(r, u) / c), y = std::fabs(dot(r, v) / c);
    return (1 - ss(a * .8f, a, x)) * (1 - ss(b * .8f, b, y));
}

static void shade(const Mesh &M, const float *p, const float *n0, const float *uv, const float *c0, float *out) {
    float n[3] = {n0[0], n0[1], n0[2]}, v[3] = {EYE[0] - p[0], EYE[1] - p[1], EYE[2] - p[2]}, C[3] = {c0[0], c0[1], c0[2]}; nrm(n); nrm(v);
    float nv = dot(n, v); if (nv < 0 && M.two) { for (int j = 0; j < 3; j++) n[j] = -n[j]; nv = -nv; }
    if (M.tex) {
        float x = uv[0] * M.tw - .5f, y = uv[1] * M.th - .5f;
        if (x >= 0 && y >= 0 && x < M.tw - 1 && y < M.th - 1) {
            int i = (int)x, k = (int)y; x -= i; y -= k; const float *q = M.tex + 4 * (k * M.tw + i), *t = q + 4 * M.tw; float s[4];
            for (int j = 0; j < 4; j++) s[j] = (q[j] * (1 - x) + q[4 + j] * x) * (1 - y) + (t[j] * (1 - x) + t[4 + j] * x) * y;
            for (int j = 0; j < 3; j++) C[j] = C[j] * (1 - s[3]) + s[j];
        }
    }
    float f = 1 - cl(nv), fr = .04f + .96f * f * f * f * f * f, up = .5f + .5f * n[1];
    float r[3] = {2 * nv * n[0] - v[0], 2 * nv * n[1] - v[1], 2 * nv * n[2] - v[2]}, ps[3] = {p[0] + n[0] * .05f, p[1] + n[1] * .05f, p[2] + n[2] * .05f};
    float ao = EN.aovol >= 0 ? ex(VOL[EN.aovol].get(ps, 2.6f) * EN.aok * .8f) : 1;
    for (int j = 0; j < 3; j++) out[j] = C[j] * (EN.sky[j] * (.25f + .75f * up) * ao + EN.gnd[j] * (1 - up) + EN.fill[j]) + C[j] * M.emis;
    for (int l = 0; l < NL; l++) {
        const Light &Q = LT[l]; float g0 = dot(n, Q.d), tr = Q.vol >= 0 ? ex(VOL[Q.vol].get(ps, 2.6f) * Q.k * .9f) : 1, nl = cl((g0 + M.wrap) / (1 + M.wrap));
        tr = 1 - (1 - tr) * ss(-.05f, .45f, g0);                                                     // sát ranh giới sáng tối thì bỏ bóng tự đổ, tránh răng cưa
        float h[3] = {Q.d[0] + v[0], Q.d[1] + v[1], Q.d[2] + v[2]}; nrm(h);
        float sp = M.spec * std::pow(cl(dot(n, h)), M.gloss) * Q.spec, sh = M.sheen * f * f * (.3f + .7f * nl), cb = M.coat > 0 && EN.box > 0 ? M.coat * fr * EN.box * box(r, Q.d, .42f, .62f) : 0;
        for (int j = 0; j < 3; j++) out[j] += Q.e[j] * tr * (C[j] * (nl + sh) + sp * (nl > 0) + cb);
    }
    if (M.coat > 0) for (int j = 0; j < 3; j++) out[j] += M.coat * fr * (EN.sky[j] * cl(.5f + .8f * r[1]) + EN.gnd[j] * cl(.5f - .8f * r[1]));
    fog(p, out);
}

static void tris(Px *Bf, const Mesh &M, float t, float jx, float jy, float lx, float ly) {
    float A[12]; for (int i = 0; i < 12; i++) A[i] = CM.a[i] + (CM.b[i] - CM.a[i]) * t;
    std::vector<float> S(M.nv * 3); float tm = t - .5f;
    for (long i = 0; i < M.nv; i++) {
        float p[3]; for (int j = 0; j < 3; j++) p[j] = M.P[3 * i + j] + (M.V ? M.V[3 * i + j] * tm : 0);
        float z = dot(A + 8, p) + A[11], q = z > .02f ? 1 / z : 0, o = CM.lens * (1 - CM.focus * q);
        S[3 * i] = CM.cx + jx + CM.f * (dot(A, p) + A[3]) * q + lx * o; S[3 * i + 1] = CM.cy + jy - CM.f * (dot(A + 4, p) + A[7]) * q + ly * o; S[3 * i + 2] = q;
    }
    for (long k = 0; k < M.nt; k++) {
        const int32_t *I = M.I + 3 * k; const float *a = &S[3 * I[0]], *b = &S[3 * I[1]], *c = &S[3 * I[2]];
        if (a[2] <= 0 || b[2] <= 0 || c[2] <= 0) continue;
        float ar = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]);
        if (ar == 0 || (ar > 0 && !M.two)) continue;                      // mặt trước đi ngược chiều kim đồng hồ khi trục y hướng xuống
        float iv = 1 / ar; if (ar > 0) {} 
        int x0 = std::max(0, (int)std::floor(std::min({a[0], b[0], c[0]}))), x1 = std::min(W - 1, (int)std::ceil(std::max({a[0], b[0], c[0]})));
        int y0 = std::max(0, (int)std::floor(std::min({a[1], b[1], c[1]}))), y1 = std::min(H - 1, (int)std::ceil(std::max({a[1], b[1], c[1]})));
        for (int y = y0; y <= y1; y++) for (int x = x0; x <= x1; x++) {
            float X = x + .5f, Y = y + .5f;
            float w1 = ((X - a[0]) * (c[1] - a[1]) - (Y - a[1]) * (c[0] - a[0])) * iv, w2 = ((b[0] - a[0]) * (Y - a[1]) - (b[1] - a[1]) * (X - a[0])) * iv, w0 = 1 - w1 - w2;
            if (w0 < 0 || w1 < 0 || w2 < 0) continue;
            float q = w0 * a[2] + w1 * b[2] + w2 * c[2]; Px &d = Bf[(size_t)y * W + x];
            if (q <= d.q) continue;
            float z = 1 / q, e0 = w0 * a[2] * z, e1 = w1 * b[2] * z, e2 = w2 * c[2] * z, p[3], n[3], C[3], uv[2] = {0, 0}, o[3];
            for (int j = 0; j < 3; j++) {
                p[j] = e0 * M.P[3 * I[0] + j] + e1 * M.P[3 * I[1] + j] + e2 * M.P[3 * I[2] + j];
                n[j] = e0 * M.N[3 * I[0] + j] + e1 * M.N[3 * I[1] + j] + e2 * M.N[3 * I[2] + j];
                C[j] = e0 * M.C[3 * I[0] + j] + e1 * M.C[3 * I[1] + j] + e2 * M.C[3 * I[2] + j];
            }
            if (M.UV) for (int j = 0; j < 2; j++) uv[j] = e0 * M.UV[2 * I[0] + j] + e1 * M.UV[2 * I[1] + j] + e2 * M.UV[2 * I[2] + j];
            shade(M, p, n, uv, C, o); d = {q, o[0], o[1], o[2]};
        }
    }
}

// vẽ N mẫu; bg: nền đã tô (h,w,3), bgq: 1/độ sâu của nền; out: (h,w,4) trung bình, kênh 4 là độ phủ
void raster(int N, const float *bg, const float *bgq, float *out, uint32_t seed) {
    size_t px = (size_t)W * H; int nt = std::min(N, omp_get_max_threads());
    std::vector<Px> base(px);
    for (size_t i = 0; i < px; i++) base[i] = {bgq ? bgq[i] : 0.f, bg[3 * i], bg[3 * i + 1], bg[3 * i + 2]};
    memset(out, 0, px * 4 * sizeof(float));
    float iN = 1.f / N;
    #pragma omp parallel num_threads(nt)
    {
        std::vector<Px> B(px); std::vector<float> acc(nt > 1 ? px * 4 : 0, 0.f); float *ac = nt > 1 ? acc.data() : out;
        #pragma omp for schedule(dynamic, 1)
        for (int s = 0; s < N; s++) {
            memcpy(B.data(), base.data(), px * sizeof(Px));
            float jx = (s + .5f) * iN - .5f, jy = std::fmod(.5f + s * .61803399f, 1.f) - .5f;
            size_t ns = SK.size();
            for (size_t e = 0; e < ns; e++) {
                uint32_t id = SID[e] * 2654435761u + seed; int K = SK[e]; size_t v = SO[e];
                float t = (s + h1(id)) * iN, tm = t - .5f, A[12];         // mỗi sợi một thời điểm riêng nên vệt mờ không bị nhân bóng
                for (int i = 0; i < 12; i++) A[i] = CM.a[i] + (CM.b[i] - CM.a[i]) * t;
                float lx = 0, ly = 0;
                if (CM.lens > 0) { float a = 6.2831853f * h1(id + s * 77u + 5u), r = std::sqrt(h1(id + s * 131u + 9u)); lx = r * std::cos(a); ly = r * std::sin(a); }
                float x[KM + 1], y[KM + 1], q[KM + 1];
                for (int k = 0; k <= K; k++) {
                    float X = VX[v + k] + UX[v + k] * tm, Y = VY[v + k] + UY[v + k] * tm, Z = VZ[v + k] + UZ[v + k] * tm;
                    float z = A[8] * X + A[9] * Y + A[10] * Z + A[11], i = z > .02f ? 1 / z : 0, o = CM.lens * (1 - CM.focus * i);
                    q[k] = i; x[k] = CM.cx + jx + CM.f * (A[0] * X + A[1] * Y + A[2] * Z + A[3]) * i + lx * o; y[k] = CM.cy + jy - CM.f * (A[4] * X + A[5] * Y + A[6] * Z + A[7]) * i + ly * o;
                }
                for (int k = 0; k < K; k++) {
                    if (q[k] <= 0 || q[k + 1] <= 0) continue;
                    float a[3] = {CR[v + k], CG[v + k], CB[v + k]}, b[3] = {CR[v + k + 1], CG[v + k + 1], CB[v + k + 1]};
                    seg(B.data(), x[k], y[k], q[k], x[k + 1], y[k + 1], q[k + 1], a, b, WD[v + k] * CM.f * q[k], WD[v + k + 1] * CM.f * q[k + 1]);
                }
            }
            float a = 6.2831853f * std::fmod(s * .754877666f + .13f, 1.f), r = std::sqrt((s + .5f) * iN);
            for (auto &M : ME) tris(B.data(), M, (s + .5f) * iN, jx, jy, CM.lens > 0 ? r * std::cos(a) : 0, CM.lens > 0 ? r * std::sin(a) : 0);
            const Px *b = B.data(), *z = base.data();
            for (size_t i = 0; i < px; i++) { ac[4 * i] += b[i].r; ac[4 * i + 1] += b[i].g; ac[4 * i + 2] += b[i].b; ac[4 * i + 3] += b[i].q > z[i].q ? 1.f : 0.f; }
        }
        if (nt > 1) {
            #pragma omp critical
            for (size_t i = 0; i < px * 4; i++) out[i] += acc[i];
        }
    }
    for (size_t i = 0; i < px * 4; i++) out[i] *= iN;
}

// đường cong phim, độ đậm, tối góc, hạt; in: (h,w,c) tuyến tính, out: rgb 8 bit
void grade(const float *in, int c, uint8_t *out, int w, int h, float ev, float con, float sat, float vig, float grain, uint32_t seed) {
    static float LUT[4097]; static bool ok = false;
    if (!ok) { for (int i = 0; i <= 4096; i++) { float x = i / 4096.f; LUT[i] = 255 * (x <= .0031308f ? 12.92f * x : 1.055f * std::pow(x, 1 / 2.4f) - .055f); } ok = true; }
    // đường cong của Lottes: xám giữa .18 -> .18, sáng nhất 9
    float a = con, d = .97f, mi = .18f, mo = .185f, hm = 9.f, ma = std::pow(mi, a), had = std::pow(hm, a * d), mad = std::pow(mi, a * d), ha = std::pow(hm, a);
    float b = (-ma + ha * mo) / ((had - mad) * mo), cc = (had * ma - ha * mad * mo) / ((had - mad) * mo);
    #pragma omp parallel for
    for (int y = 0; y < h; y++) {
        uint32_t r = hs(seed * 9781u + y * 6271u);
        for (int x = 0; x < w; x++) {
            const float *p = in + (size_t)(y * (long)w + x) * c; float u = (x + .5f) / w * 2 - 1, v = (y + .5f) / h * 2 - 1, vg = 1 - vig * std::pow((u * u * .8f + v * v * .6f), 1.6f), q[3];
            for (int j = 0; j < 3; j++) { float t = std::max(1e-6f, p[j] * ev * vg), z = std::pow(t, a); q[j] = z / (std::pow(z, d) * b + cc); }
            float l = .2126f * q[0] + .7152f * q[1] + .0722f * q[2];
            r = r * 1664525u + 1013904223u; float g1 = ((r >> 8) & 0xffff) / 65535.f; r = r * 1664525u + 1013904223u; float g = g1 + ((r >> 8) & 0xffff) / 65535.f - 1;
            for (int j = 0; j < 3; j++) {
                float t = cl(l + (q[j] - l) * sat) * 4096; int i = std::min(4095, (int)t); float e = LUT[i] + (LUT[i + 1] - LUT[i]) * (t - i);
                r = r * 1664525u + 1013904223u;
                e += g * grain * (1 - .6f * std::fabs(e / 127.5f - 1)) + ((r >> 8) & 0xffff) / 65536.f; out[3 * ((size_t)y * w + x) + j] = (uint8_t)std::min(255.f, std::max(0.f, e));
            }
        }
    }
}
}
