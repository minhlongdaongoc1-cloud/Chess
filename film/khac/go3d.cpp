// Cảnh mở đầu: ván khắc gỗ là trường độ cao dò bằng cây cực đại, còn đục, phoi, giấy, miếng xơ mướp là lưới tam giác (Embree).
// Hệ toạ độ: (x, y) đúng bằng toạ độ bản in 1920x1080, z hướng lên khỏi mặt ván. Nhìn từ trên xuống thì chữ ngược, y như ván thật.
#include <embree4/rtcore.h>
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <vector>

struct V { float x, y, z; };
static inline V operator+(V a, V b) { return {a.x + b.x, a.y + b.y, a.z + b.z}; }
static inline V operator-(V a, V b) { return {a.x - b.x, a.y - b.y, a.z - b.z}; }
static inline V operator*(V a, float k) { return {a.x * k, a.y * k, a.z * k}; }
static inline V operator*(V a, V b) { return {a.x * b.x, a.y * b.y, a.z * b.z}; }
static inline float dot(V a, V b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
static inline V cheo(V a, V b) { return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x}; }
static inline V chuan(V a) { return a * (1.f / std::sqrt(std::max(dot(a, a), 1e-20f))); }
static inline float kep(float x, float a = 0, float b = 1) { return x < a ? a : x > b ? b : x; }
static inline float ss(float a, float b, float x) { x = kep((x - a) / (b - a)); return x * x * (3 - 2 * x); }
static inline V v3(const float *p) { return {p[0], p[1], p[2]}; }
static inline uint32_t bam(uint32_t a) { a ^= a >> 16; a *= 0x7feb352dU; a ^= a >> 15; a *= 0x846ca68bU; a ^= a >> 16; return a; }

struct Ban {                                   // một tấm bản đồ độ cao, hai trạng thái (0: chưa khắc, 1: đã khắc)
    int W = 0, H = 0;
    float x0, y0, k;
    const float *h[2];
    const uint8_t *t[2];                       // r g b mực sáng khuất, căn bậc hai
    std::vector<std::vector<float>> mx;
    std::vector<int> mw, mh;
} B[2];

struct Tham {
    float C[3], F[3], R[3], U[3], tg, zf, kt;  // máy quay
    float L[3], Lm[3], Lr, px, py, ps;         // đèn chính, vũng sáng
    float Wd[3], Wu[3], Wv[3], Wa, Wb, Wm[3];  // cửa sổ sáng
    float am[3], ph[3];                        // sáng nền, đèn phụ phía máy
    float nx[3], ny[3], nw;                    // ba vết đang khắc: tâm x, lưỡi đã tới y
    float ep[8], ma, can, loe[2];                           // hai lượt xoa: mép x, chiều, y0, y1; độ thấm
    int luoi, giay;
};

static RTCDevice dev;
static RTCScene canh;
struct Luoi { int mat; std::vector<float> v, n, c; std::vector<unsigned> t; };
static std::vector<Luoi> ds;
static const uint8_t *truoc_, *sau_;
static const float *doc_;                      // dốc dập nổi (gx, gy), bóng mực
static int GW, GH, DW, DH;

extern "C" void dat_ban(int i, int W, int H, float x0, float y0, float k, const float *ha, const uint8_t *ta, const float *hb, const uint8_t *tb) {
    Ban &b = B[i];
    b.W = W, b.H = H, b.x0 = x0, b.y0 = y0, b.k = k;
    b.h[0] = ha, b.h[1] = hb, b.t[0] = ta, b.t[1] = tb;
    b.mx.clear(), b.mw.clear(), b.mh.clear();
    int w = W - 1, h = H - 1;
    std::vector<float> m((size_t)w * h);
#pragma omp parallel for
    for (int y = 0; y < h; y++)
        for (int x = 0; x < w; x++) {
            float q = -1e9f;
            for (int s = 0; s < 2; s++)
                for (int j = 0; j < 2; j++)
                    for (int l = 0; l < 2; l++) q = std::max(q, b.h[s][(size_t)(y + j) * W + x + l]);
            m[(size_t)y * w + x] = q;
        }
    b.mx.push_back(m), b.mw.push_back(w), b.mh.push_back(h);
    while (b.mx.size() < 9 && std::min(w, h) > 2) {
        int w2 = (w + 1) / 2, h2 = (h + 1) / 2;
        std::vector<float> n((size_t)w2 * h2);
        const std::vector<float> &a = b.mx.back();
        for (int y = 0; y < h2; y++)
            for (int x = 0; x < w2; x++) {
                float q = -1e9f;
                for (int j = 0; j < 2; j++)
                    for (int l = 0; l < 2; l++) q = std::max(q, a[(size_t)std::min(2 * y + j, h - 1) * w + std::min(2 * x + l, w - 1)]);
                n[(size_t)y * w2 + x] = q;
            }
        b.mx.push_back(n), b.mw.push_back(w2), b.mh.push_back(h2);
        w = w2, h = h2;
    }
}

// nướng bóng đổ của đèn xiên và độ khuất vào từng điểm của ván
extern "C" void nuong(const float *h, int W, int H, float k, const float *L, float ang, float *bong, float *khuat) {
    float ll = std::hypot(L[0], L[1]), dx = L[0] / ll, dy = L[1] / ll, tn = L[2] / ll;
#pragma omp parallel for schedule(dynamic, 16)
    for (int y = 0; y < H; y++)
        for (int x = 0; x < W; x++) {
            auto at = [&](float u, float v) { int i = (int)(u + .5f), j = (int)(v + .5f); i = i < 0 ? 0 : i >= W ? W - 1 : i, j = j < 0 ? 0 : j >= H ? H - 1 : j; return h[(size_t)j * W + i]; };
            float h0 = h[(size_t)y * W + x], m = -9, d = 1.2f;
            while (d < 130 * k) {
                m = std::max(m, (at(x + dx * d, y + dy * d) - h0) * k / d);
                d = d * 1.075f + .6f;
            }
            bong[(size_t)y * W + x] = ss(-ang, ang, tn - m);
            float o = 0;
            for (int a = 0; a < 10; a++) {
                float g = a * .6283185f + (bam(x * 73856093u ^ y * 19349663u) & 1023) * 6.1e-4f, c = std::cos(g), s = std::sin(g), q = 0;
                for (float r = 1.3f, j = 0; j < 9; j++, r *= 1.78f) q = std::max(q, (at(x + c * r, y + s * r) - h0) * k / r);
                o += q / std::sqrt(1 + q * q);
            }
            khuat[(size_t)y * W + x] = 1 - o / 10;
        }
}

extern "C" void dat_anh(const uint8_t *truoc, const uint8_t *sau, int W, int H, const float *doc, int W2, int H2) { truoc_ = truoc, sau_ = sau, GW = W, GH = H, doc_ = doc, DW = W2, DH = H2; }

extern "C" void moi() {
    if (!dev) dev = rtcNewDevice("threads=1");
    if (canh) rtcReleaseScene(canh);
    canh = rtcNewScene(dev);
    rtcSetSceneBuildQuality(canh, RTC_BUILD_QUALITY_LOW);
    ds.clear();
}

extern "C" void luoi(int mat, int nv, const float *v, const float *n, const float *c, int nt, const int *t) {
    ds.emplace_back();
    Luoi &l = ds.back();
    l.mat = mat;
    l.v.assign(v, v + 3 * nv), l.n.assign(n, n + 3 * nv), l.c.assign(c, c + 3 * nv), l.t.assign(t, t + 3 * nt);
    RTCGeometry g = rtcNewGeometry(dev, RTC_GEOMETRY_TYPE_TRIANGLE);
    std::copy(v, v + 3 * nv, (float *)rtcSetNewGeometryBuffer(g, RTC_BUFFER_TYPE_VERTEX, 0, RTC_FORMAT_FLOAT3, 12, nv));
    std::copy(t, t + 3 * nt, (int *)rtcSetNewGeometryBuffer(g, RTC_BUFFER_TYPE_INDEX, 0, RTC_FORMAT_UINT3, 12, nt));
    rtcCommitGeometry(g);
    rtcAttachGeometryByID(canh, g, (unsigned)ds.size() - 1);
    rtcReleaseGeometry(g);
}

extern "C" void xong() { rtcCommitScene(canh); }

static inline float cao(const Ban &b, const float *h, float x, float y) {
    x = kep(x, 0, b.W - 1.001f), y = kep(y, 0, b.H - 1.001f);
    int i = (int)x, j = (int)y;
    float a = x - i, c = y - j;
    const float *p = h + (size_t)j * b.W + i;
    return (p[0] * (1 - a) + p[1] * a) * (1 - c) + (p[b.W] * (1 - a) + p[b.W + 1] * a) * c;
}
static inline void mau6(const Ban &b, const uint8_t *t, float x, float y, float *o) {
    x = kep(x, 0, b.W - 1.001f), y = kep(y, 0, b.H - 1.001f);
    int i = (int)x, j = (int)y;
    float a = x - i, c = y - j;
    const uint8_t *p = t + ((size_t)j * b.W + i) * 6, *q = p + b.W * 6;
    for (int k = 0; k < 6; k++) o[k] = ((p[k] * (1 - a) + p[k + 6] * a) * (1 - c) + (q[k] * (1 - a) + q[k + 6] * a) * c) * (1 / 255.f);
}
static inline int trang(const Tham &T, float x, float y) {
    for (int i = 0; i < 3; i++)
        if (std::fabs(x - T.nx[i]) < T.nw) return y < T.ny[i];
    return 1;
}

// tia gặp ván: trả về t, hoặc vô cực nếu ra khỏi tấm
static float do_van(const Ban &b, const Tham &T, bool hai, V o, V d, float t, float tm) {
    int L = 5, n = 0;
    const float e = 2e-3f;
    while (t < tm && n++ < 900) {
        float x = (o.x + d.x * t - b.x0) * b.k, y = (o.y + d.y * t - b.y0) * b.k, z = o.z + d.z * t;
        if (x < 0 || y < 0 || x >= b.W - 1 || y >= b.H - 1) return 1e30f;
        int s = 1 << L, ci = std::min((int)x >> L, b.mw[L] - 1), cj = std::min((int)y >> L, b.mh[L] - 1);
        float M = b.mx[L][(size_t)cj * b.mw[L] + ci];
        float tx = d.x > 0 ? ((ci + 1) * s - x) / (d.x * b.k) : d.x < 0 ? (ci * s - x) / (d.x * b.k) : 1e30f;
        float ty = d.y > 0 ? ((cj + 1) * s - y) / (d.y * b.k) : d.y < 0 ? (cj * s - y) / (d.y * b.k) : 1e30f;
        float dt = std::max(0.f, std::min(tx, ty)) + e / b.k;
        if (z > M) {
            if (z + d.z * dt > M) { t += dt; if (L < 8 && L + 1 < (int)b.mx.size()) L++; continue; }
            if (L > 0) { t += std::max(0.f, (M - z) / d.z - 1e-5f); L--; continue; }
        } else if (L > 0) { L--; continue; }
        float a = t;
        for (int i = 1; i <= 3; i++) {
            float c = t + dt * i / 3, X = o.x + d.x * c, Y = o.y + d.y * c;
            const float *h = b.h[hai ? trang(T, X, Y) : 1];
            if (o.z + d.z * c < cao(b, h, (X - b.x0) * b.k, (Y - b.y0) * b.k)) {
                for (int j = 0; j < 7; j++) {
                    float m = (a + c) / 2;
                    X = o.x + d.x * m, Y = o.y + d.y * m;
                    (o.z + d.z * m < cao(b, b.h[hai ? trang(T, X, Y) : 1], (X - b.x0) * b.k, (Y - b.y0) * b.k) ? c : a) = m;
                }
                return a;
            }
            a = c;
        }
        t += dt;
        if (L < 2) L++;
    }
    return 1e30f;
}

static inline float rong(float w, float x) { return ss(1 + w, 1 - w, std::fabs(x)); }
static V troi(const Tham &T, V d, float r) {        // ánh sáng nền theo hướng, đã nhoè theo độ nhám r
    float c = dot(d, v3(T.Wd));
    V o = v3(T.am) * (.55f + .45f * d.z);
    if (c > .02f) {
        float a = dot(d, v3(T.Wu)) / c / T.Wa, b = dot(d, v3(T.Wv)) / c / T.Wb, w = .12f + 1.5f * r;
        o = o + v3(T.Wm) * (rong(w, a) * rong(w, b) / (1 + 1.6f * r));
    }
    float f = std::max(0.f, dot(d, v3(T.F)) * -1.f);
    return o + v3(T.ph) * (f * f * .5f);
}
static inline float ggx(V n, V v, V l, float r) {
    V h = chuan(v + l);
    float a = r * r, a2 = a * a, nh = std::max(0.f, dot(n, h)), d = nh * nh * (a2 - 1) + 1, nl = std::max(1e-3f, dot(n, l)), nv = std::max(1e-3f, dot(n, v)), k = a / 2;
    float vh = std::max(0.f, dot(v, h)), F = .04f + .96f * std::pow(1 - vh, 5.f);
    return a2 / (3.14159f * d * d) * F / (4 * (nl * (1 - k) + k) * (nv * (1 - k) + k));
}
static bool khuat_(V p, V d, float xa) {
    RTCRay r;
    r.org_x = p.x, r.org_y = p.y, r.org_z = p.z, r.dir_x = d.x, r.dir_y = d.y, r.dir_z = d.z, r.tnear = 0, r.tfar = xa, r.mask = -1, r.flags = 0, r.time = 0;
    RTCOccludedArguments a;
    rtcInitOccludedArguments(&a);
    rtcOccluded1(canh, &r, &a);
    return r.tfar < 0;
}
static inline void co_so(V n, V &a, V &b) {
    float s = std::copysign(1.f, n.z), q = -1 / (s + n.z), c = n.x * n.y * q;
    a = {1 + s * n.x * n.x * q, s * c, -s * n.x}, b = {c, s + n.y * n.y * q, -n.y};
}
static inline V anh(const uint8_t *t, float x, float y) {
    x = kep(x / 1920 * GW - .5f, 0, GW - 1.001f), y = kep(y / 1080 * GH - .5f, 0, GH - 1.001f);
    int i = (int)x, j = (int)y;
    float a = x - i, c = y - j, o[3];
    const uint8_t *p = t + ((size_t)j * GW + i) * 3, *q = p + GW * 3;
    static float lut[256];
    static bool co = [] { for (int i = 0; i < 256; i++) { float c = i / 255.f; lut[i] = c <= .04045f ? c / 12.92f : std::pow((c + .055f) / 1.055f, 2.4f); } return true; }();
    (void)co;
    for (int k = 0; k < 3; k++) o[k] = (lut[p[k]] * (1 - a) + lut[p[k + 3]] * a) * (1 - c) + (lut[q[k]] * (1 - a) + lut[q[k + 3]] * a) * c;
    return {o[0], o[1], o[2]};
}
static inline void doc3(float x, float y, float *o) {
    x = kep(x / 1920 * DW - .5f, 0, DW - 1.001f), y = kep(y / 1080 * DH - .5f, 0, DH - 1.001f);
    int i = (int)x, j = (int)y;
    float a = x - i, c = y - j;
    const float *p = doc_ + ((size_t)j * DW + i) * 5, *q = p + DW * 5;
    for (int k = 0; k < 5; k++) o[k] = (p[k] * (1 - a) + p[k + 5] * a) * (1 - c) + (q[k] * (1 - a) + q[k + 5] * a) * c;
}

struct Diem { V m; V in; float g; };                // màu sáng, màu tranh không chiếu sáng, có trúng mặt in không

static Diem to_mau(const Tham &T, V o, V d, const float *u) {
    RTCRayHit q;
    q.ray.org_x = o.x, q.ray.org_y = o.y, q.ray.org_z = o.z, q.ray.dir_x = d.x, q.ray.dir_y = d.y, q.ray.dir_z = d.z;
    q.ray.tnear = 0, q.ray.tfar = 1e30f, q.ray.mask = -1, q.ray.flags = 0, q.ray.time = 0, q.hit.geomID = RTC_INVALID_GEOMETRY_ID, q.hit.instID[0] = RTC_INVALID_GEOMETRY_ID;
    if (T.luoi) {
        RTCIntersectArguments a;
        rtcInitIntersectArguments(&a);
        rtcIntersect1(canh, &q, &a);
    }
    float t = q.hit.geomID == RTC_INVALID_GEOMETRY_ID ? 1e30f : q.ray.tfar;
    V L0 = v3(T.L), Lm = v3(T.Lm), la, lb;
    co_so(L0, la, lb);
    float rr = T.Lr * std::sqrt(u[0]), fi = 6.2831853f * u[1];
    V L = chuan(L0 + la * (rr * std::cos(fi)) + lb * (rr * std::sin(fi)));
    float rc = std::sqrt(u[2]), f2 = 6.2831853f * u[3];
    V ho = {rc * std::cos(f2), rc * std::sin(f2), std::sqrt(std::max(0.f, 1 - u[2]))};       // hướng ngẫu nhiên quanh pháp tuyến
    float tb = 1e30f;
    int lop = 1;
    if (d.z < 0) {
        float t0 = std::max(0.f, (.9f - o.z) / d.z);
        float X = o.x + d.x * t0, Y = o.y + d.y * t0;
        const Ban &p = B[0];
        if (p.W && T.can > u[4] && X > p.x0 && Y > p.y0 && X < p.x0 + (p.W - 2) / p.k && Y < p.y0 + (p.H - 2) / p.k) {
            float z1 = (-22 - o.z) / d.z;
            tb = do_van(p, T, true, o, d, t0, std::min(z1, t));
            if (tb < 1e29f) lop = 0;
        }
        if (tb > 1e29f) tb = do_van(B[1], T, false, o, d, t0, std::min(t, (-96 - o.z) / d.z));
    }
    if (tb < t) {                                    // mặt ván
        V p = o + d * tb;
        const Ban &b = B[lop];
        int s = lop ? 1 : trang(T, p.x, p.y);
        float X = (p.x - b.x0) * b.k, Y = (p.y - b.y0) * b.k, m[6], e = lop ? 1.f : .9f;
        const float *h = b.h[s];
        V n = chuan({(cao(b, h, X - e, Y) - cao(b, h, X + e, Y)) * b.k / (2 * e), (cao(b, h, X, Y - e) - cao(b, h, X, Y + e)) * b.k / (2 * e), 1});
        mau6(b, b.t[s], X, Y, m);
        V al = {m[0] * m[0], m[1] * m[1], m[2] * m[2]}, v = d * -1.f;
        float mu = m[3], kh = m[5], r2 = ((p.x - T.px) * (p.x - T.px) + (p.y - T.py) * (p.y - T.py)) / (2 * T.ps * T.ps), vung = std::exp(-r2);
        float sg = m[4], nl = std::max(0.f, dot(n, L));
        V q0 = p + n * .05f;
        if (T.luoi && sg * nl > .003f && khuat_(q0, L, 6000)) sg = 0;
        float ao = kh;
        if (T.luoi) {
            V a, c;
            co_so(n, a, c);
            if (khuat_(q0, chuan(a * ho.x + c * ho.y + n * ho.z), 900)) ao *= .12f;
        }
        V Lk = Lm * (vung * sg);
        V o1 = al * (Lk * nl + troi(T, n, .9f) * ao * (.25f + .75f * vung));
        V r = d - n * (2 * dot(d, n));
        float nhm = mu * .19f + (1 - mu) * .62f + .10f * (al.x > .2f), nv = std::max(0.f, dot(n, v)), F = (.045f + .955f * std::pow(1 - nv, 5.f)) * (mu * .95f + .22f);
        if (r.z < .02f) r.z = .02f;
        V o2 = troi(T, chuan(r), nhm) * (F * ao * ao * (.35f + .65f * vung)) + Lk * (nl * ggx(n, v, L, nhm) * (mu * .95f + .25f));
        return {o1 + o2, {0, 0, 0}, 0};
    }
    if (t > 1e29f) return {v3(T.am) * .12f, {0, 0, 0}, 0};
    const Luoi &l = ds[q.hit.geomID];
    const unsigned *tr = &l.t[q.hit.primID * 3];
    float a = q.hit.u, b = q.hit.v, w = 1 - a - b;
    auto lay = [&](const std::vector<float> &x) { return v3(&x[tr[0] * 3]) * w + v3(&x[tr[1] * 3]) * a + v3(&x[tr[2] * 3]) * b; };
    V n = chuan(lay(l.n)), c = lay(l.c), p = o + d * t, v = d * -1.f, ng = chuan({q.hit.Ng_x, q.hit.Ng_y, q.hit.Ng_z});
    if (dot(ng, n) < 0) ng = ng * -1.f;
    float r2 = ((p.x - T.px) * (p.x - T.px) + (p.y - T.py) * (p.y - T.py)) / (2 * T.ps * T.ps), vung = std::exp(-r2);
    if (l.mat == 3) {                                // tờ giấy: c = (x, y trên bản in, chạm ván 0..1); pháp tuyến lưới là mặt lưng
        bool lung = dot(ng, v) > 0;
        V tx = anh(lung ? sau_ : truoc_, c.x, c.y);
        V N = lung ? n : n * -1.f;
        float day = 1;
        if (lung) {
            float g[5], ep = 0;
            doc3(c.x, c.y, g);
            for (int i = 0; i < 2; i++) {
                const float *e = T.ep + 4 * i;
                ep = std::max(ep, ss(-30, 60, (e[0] - c.x) * e[1]) * ss(e[2] - 60, e[2] + 60, c.y) * (1 - ss(e[3] - 60, e[3] + 60, c.y)));
            }
            float np = 1 - .85f * ep * c.z;                    // chưa xoa thì giấy còn phập phồng
            V tu = {-g[0] * ep * c.z - g[3] * np, -g[1] * ep * c.z - g[4] * np, 0};
            N = chuan(N + tu);
            day = 1 - T.ma * ep * g[2];
        }
        float nl = dot(N, L), bo = 0, bo2 = 0;
        V q1 = p + (lung ? ng : ng * -1.f) * .35f, q2 = p - (lung ? ng : ng * -1.f) * .35f;
        if (nl > 0) bo = khuat_(q1, L, 6000) ? 0 : nl;
        else if (c.z < .5f) bo2 = khuat_(q2, L, 6000) ? 0 : -nl;
        V e1, e2;
        co_so(N, e1, e2);
        V hh = chuan(e1 * ho.x + e2 * ho.y + N * ho.z);
        V nen = khuat_(q1, hh, 1500) ? v3(T.am) * .25f : hh.z < 0 ? v3(T.am) * .35f + Lm * (.030f * vung) : troi(T, hh, .5f);
        V nen2 = troi(T, N * -1.f, .9f) * (c.z < .5f ? 1.f : 0.f);
        V xuyen = {1.0f, .84f, .60f};
        V o1 = (tx * (Lm * (bo * vung) + nen * 1.05f) + tx * xuyen * (Lm * (bo2 * vung * .42f) + nen2 * .22f)) * day;
        return {o1, lung ? V{0, 0, 0} : tx, lung ? 0.f : 1.f};
    }
    if (dot(n, v) < 0 && l.mat != 0) n = n * -1.f;
    if (dot(ng, v) < 0) ng = ng * -1.f;
    float nl = std::max(0.f, dot(n, L)), sg = nl > 0 && !khuat_(p + ng * .04f, L, 6000) ? 1.f : 0.f;
    V e1, e2;
    co_so(n, e1, e2);
    V hh = chuan(e1 * ho.x + e2 * ho.y + n * ho.z), Lk = Lm * (sg * vung);
    float ao = khuat_(p + ng * .05f, hh, 200) ? .15f : 1.f;
    V dat = V{.055f, .034f, .020f} * (Lm.x * .16f * vung + T.am[0]);
    V nen = hh.z < 0 ? dat : troi(T, hh, .6f);
    V r = d - n * (2 * dot(d, n));
    if (l.mat == 0) {                                // thép
        V F0 = {.58f, .57f, .55f};
        V rf = r.z < -.05f ? dat * .9f : troi(T, r, .16f + .25f * c.y);
        float w1 = (c.z - T.loe[0]) / .07f, lo = T.loe[1] * std::exp(-w1 * w1);
        return {F0 * (rf * (.4f + .6f * ao) + Lk * (nl * ggx(n, v, L, .26f) * 9.f) + V{1.f, .93f, .80f} * lo) * c.x + F0 * nen * .04f, {0, 0, 0}, 0};
    }
    float bs = l.mat == 1 ? .9f : 0.f;               // 1: cán gỗ bóng, 2: phoi, 4: xơ mướp
    V o1 = c * (Lk * nl + nen * ao);
    if (l.mat == 2 || l.mat == 4) o1 = o1 + c * V{1.f, .75f, .5f} * (Lm * (vung * .20f * std::max(0.f, -dot(n, L) + .1f)));
    if (bs > 0) o1 = o1 + (r.z < 0 ? dat : troi(T, r, .3f)) * (bs * (.04f + .5f * std::pow(1 - std::max(0.f, dot(n, v)), 5.f))) + Lk * (nl * ggx(n, v, L, .33f) * bs);
    return {o1, {0, 0, 0}, 0};
}

extern "C" void ve3d(const Tham *T_, int W, int H, int spp, int s0, int khung, float *acc) {
    const Tham &T = *T_;
    V C = v3(T.C), F = v3(T.F), R = v3(T.R), U = v3(T.U);
    static const float G[9] = {0.9295701282320229f, 0.8641006233012996f, 0.8032421272075599f, 0.7466698871896943f, 0.6940820227819142f, 0.6451979149209258f, 0.5997567085080788f, 0.5575159204358708f, 0.5182501456509667f};
#pragma omp parallel for schedule(dynamic, 4)
    for (int y = 0; y < H; y++)
        for (int x = 0; x < W; x++) {
            float *a = acc + ((size_t)y * W + x) * 7;
            uint32_t h = bam(bam(x * 1973u + y * 9277u * 7919u + 77u) + khung * 2654435761u);
            float x8[9];
            for (int k = 0; k < 9; k++) h = bam(h + 0x9e3779b9u), x8[k] = (h >> 8) * (1 / 16777216.f);
            for (int i = s0; i < s0 + spp; i++) {
                float u[9];
                for (int k = 0; k < 9; k++) { u[k] = x8[k] + (i + 1) * G[k]; u[k] -= std::floor(u[k]); }
                float sx = (x + u[0] - W * .5f) / (W * .5f) * T.tg, sy = -(y + u[1] - H * .5f) / (W * .5f) * T.tg;
                V d = F + R * sx + U * sy, o = C;
                if (T.kt > 0) {
                    float r = T.kt * std::sqrt(u[2]), g = 6.2831853f * u[3];
                    V l = R * (r * std::cos(g)) + U * (r * std::sin(g));
                    V tt = C + d * T.zf;
                    o = C + l, d = tt - o;
                }
                Diem q = to_mau(T, o, chuan(d), u + 4);
                float m = std::max(q.m.x, std::max(q.m.y, q.m.z));
                if (m > 7) q.m = q.m * (7 / m);
                a[0] += q.m.x, a[1] += q.m.y, a[2] += q.m.z, a[3] += q.in.x, a[4] += q.in.y, a[5] += q.in.z, a[6] += q.g;
            }
        }
}
