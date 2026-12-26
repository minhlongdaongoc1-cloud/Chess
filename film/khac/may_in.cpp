// Máy in: mỗi hình được tô vào bộ đệm "mã mực" (không khử răng cưa, phóng ss lần), rồi
//   gop()  gộp mẫu thành tỉ lệ từng màu mực ở mỗi điểm ảnh (nhiều lượt = nhoè chuyển động),
//   giay() in mực lên giấy điệp: thớ giấy, vỏ sò lấp lánh, vân ván, mực mới còn ướt, bóng các lớp nổi,
//   van()  khắc vào ván đen: nền là gỗ phủ mực, chỗ bị khắc lộ thớ gỗ sáng dưới ánh đèn.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstring>

static const int NK = 12;   // 8 mã mực + cao + tươi + lụa + 1 dự phòng
static inline float cl(float x, float a = 0.f, float b = 1.f) { return x < a ? a : x > b ? b : x; }
static inline float sst(float a, float b, float x) { x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x); }
static inline uint32_t hsh(uint32_t x, uint32_t y, uint32_t s) {
    uint32_t h = x * 374761393u + y * 668265263u + s * 2246822519u;
    h = (h ^ (h >> 13)) * 1274126177u;
    return h ^ (h >> 16);
}

struct Tam {                // ảnh lặp 4 kênh
    const float *p; int n;
    inline void lay(float u, float v, float *o) const {
        float fu = std::floor(u), fv = std::floor(v), a = u - fu, b = v - fv;
        int m = n - 1, x0 = (int)fu & m, y0 = (int)fv & m, x1 = (x0 + 1) & m, y1 = (y0 + 1) & m;
        const float *A = p + 4 * (size_t)(y0 * n + x0), *B = p + 4 * (size_t)(y0 * n + x1), *C = p + 4 * (size_t)(y1 * n + x0), *D = p + 4 * (size_t)(y1 * n + x1);
        for (int k = 0; k < 4; k++) o[k] = (A[k] * (1 - a) + B[k] * a) * (1 - b) + (C[k] * (1 - a) + D[k] * a) * b;
    }
};

static uint8_t SRGB[4097];
static bool dung_ = [] { for (int i = 0; i <= 4096; i++) { float x = i / 4096.f; x = x <= .0031308f ? 12.92f * x : 1.055f * std::pow(x, 1 / 2.4f) - .055f; SRGB[i] = (uint8_t)(x * 255 + .5f); } return true; }();
static float SL[4097];
static bool dung2_ = [] { for (int i = 0; i <= 4096; i++) { float x = i / 4096.f; SL[i] = 255.f * (x <= .0031308f ? 12.92f * x : 1.055f * std::pow(x, 1 / 2.4f) - .055f); } return true; }();
static inline float srgb(float x) { x = cl(x) * 4096; int i = (int)x; if (i >= 4096) return SL[4096]; float f = x - i; return SL[i] * (1 - f) + SL[i + 1] * f; }

// Toạ độ giấy của điểm ảnh. Máy quay đang lao: M là các mốc liên tiếp trong lúc màn trập mở, mỗi chặng lấy một mẫu ở phần `le`
// (xê dịch ngẫu nhiên theo điểm ảnh, để vệt nhoè mịn chứ không thành hàng chấm).
static inline void toa_do(const float *A, bool chay, float le, int x, int y, float &u, float &v) {
    float w = 1 / (A[6] * x + A[7] * y + A[8]);
    u = (A[0] * x + A[1] * y + A[2]) * w; v = (A[3] * x + A[4] * y + A[5]) * w;
    if (!chay) return;
    const float *B = A + 9;
    w = 1 / (B[6] * x + B[7] * y + B[8]);
    u += ((B[0] * x + B[1] * y + B[2]) * w - u) * le; v += ((B[3] * x + B[4] * y + B[5]) * w - v) * le;
}

extern "C" {

// id: (H*ss) x (W*ss) RGBA; R = mã mực 0..7 (+8: in trên lụa), G = độ cao, B = độ tươi. mep: ảnh lặp cho mép mực gợn, biên độ amp (điểm ảnh)
void gop(const uint8_t *id, int W, int H, int ss, const float *muc, int nt, const float *M, float amp, uint16_t *acc) {
    int WS = W * ss, HS = H * ss;
    const uint32_t *q = (const uint32_t *)id;
    Tam T{muc, nt};
#pragma omp parallel for schedule(static)
    for (int y = 0; y < H; y++) {
        uint16_t *a = acc + (size_t)y * W * NK;
        for (int x = 0; x < W; x++, a += NK) {
            int dx = 0, dy = 0;
            if (amp > 0) {
                float iw = 1 / (M[6] * x + M[7] * y + M[8]), u = (M[0] * x + M[1] * y + M[2]) * iw, v = (M[3] * x + M[4] * y + M[5]) * iw, o[4], o2[4];
                T.lay(u, v, o); T.lay(u + 517.f, v + 811.f, o2);
                dx = (int)std::lround(o[3] * amp * ss); dy = (int)std::lround(o2[3] * amp * ss);
            }
            int X = std::min(std::max(x * ss + dx, 0), WS - ss), Y = std::min(std::max(y * ss + dy, 0), HS - ss);
            for (int j = 0; j < ss; j++) {
                const uint32_t *r = q + (size_t)(Y + j) * WS + X;
                for (int i = 0; i < ss; i++) { uint32_t c = r[i]; a[c & 7]++; a[8] += (c >> 8) & 255; a[9] += (c >> 16) & 255; a[10] += (c >> 3) & 1; }
            }
        }
    }
}

// tách một mặt phẳng ra ảnh xám: k = 0..7 mực, 8 cao, 9 tươi, 10 = tổng mực (1 - giấy)
void mat(const uint16_t *acc, int W, int H, int n, int k, float *o) {
    float s = 1.f / n / (k == 8 || k == 9 ? 255.f : 1.f);
#pragma omp parallel for schedule(static)
    for (int i = 0; i < W * H; i++) { const uint16_t *a = acc + (size_t)i * NK; o[i] = k == 10 ? 1 - a[0] * s : a[k] * s; }
}

struct Giay {
    float giay[3], muc[8][3];      // màu tuyến tính; muc[0] không dùng
    float lx, ly, noi;             // hướng ánh sáng xiên, độ nổi thớ giấy
    float van, mat, vien;          // vân ván trong mực, độ mất mực, viền mực đọng
    float lap, pha;                // lấp lánh vỏ sò, pha ánh sáng
    float uot, bx, bw;             // độ bóng của mực ướt, vị trí và bề rộng dải sáng
    float vig, sang, bao, nhieu;   // tối góc, phơi sáng, bão hoà, hạt
    float tg;                      // gam mềm vùng sáng
    int hat;
};

// rim: mực tổng đã làm mờ nhẹ; bong: bóng đổ 0..1 (có thể rỗng)
// M: một ma trận giấy, hoặc nm mốc trong lúc màn trập mở (máy quay lao nhanh thì thớ giấy và đốm mất mực cũng nhoè theo)
void giay(const uint16_t *acc, int W, int H, int n, const float *to, const float *mu, int nt, const float *M, int nm, const float *rim, const float *bong, const Giay *g, uint8_t *out) {
    Tam TP{to, nt}, TM{mu, nt};
    const int nl = std::max(1, nm - 1);
    float s = 1.f / n, sm = 1.f / nl, dam = 1 - .65f * std::min(1.f, (nl - 1) / 8.f);      // đang lao thì mực in đậm hơn, hình không bạc đi
#pragma omp parallel for schedule(static)
    for (int y = 0; y < H; y++) {
        const uint16_t *a = acc + (size_t)y * W * NK;
        uint8_t *o = out + (size_t)y * W * 3;
        for (int x = 0; x < W; x++, a += NK, o += 3) {
            float ink = 1 - a[0] * s, tuoi = a[9] * s / 255.f, kho = g->mat * (1 - .75f * tuoi);
            float le = nm > 1 ? (hsh(x, y, g->hat + 77) & 4095) / 4096.f : 0;
            float ho = 0, gx = 0, gy = 0, loe = 0, p[4] = {0, 0, 0, 0}, m[4] = {0, 0, 0, 0}, m2[4] = {0, 0, 0, 0};
            for (int l = 0; l < nl; l++) {
                float u, v; toa_do(M + 9 * l, nm > 1, le, x, y, u, v);
                float q[4], pr[4], pd[4], w[4], w2[4];
                TP.lay(u, v, q); TP.lay(u + 1.2f, v, pr); TP.lay(u, v + 1.2f, pd);
                TM.lay(u * .83f + 100, v * .83f, w); TM.lay(u * 2.1f, v * 2.1f + 37, w2);
                // mất mực: chỗ giấy lõm và chỗ ván thiếu mực để lộ giấy
                float d = w[1] * .62f + w2[1] * .38f - q[0] * .22f + w[2] * .20f;
                ho += sst(1.02f - kho * .52f, 1.28f - kho * .42f, d) * .92f + .16f * kho * sst(.15f, .9f, w2[1]);
                gx += pr[0] - q[0]; gy += pd[0] - q[0];
                for (int k = 0; k < 4; k++) p[k] += q[k] * sm, m[k] += w[k] * sm, m2[k] += w2[k] * sm;
                // vỏ sò: mỗi mảnh nghiêng một kiểu, loé khi ánh sáng quét qua
                int ux = (int)std::lround(u) & (nt - 1), uy = (int)std::lround(v) & (nt - 1);
                float hat = to[4 * ((size_t)uy * nt + ux) + 2];
                if (hat > .5f) {
                    float ph = (hat - .5f) * 41.f + g->pha + (x * .0021f - y * .0013f), z = .5f + .5f * std::cos(ph);
                    z *= z; z *= z; z *= z; z *= z;
                    loe += z * sm;
                }
            }
            ho *= sm * (1 - .82f * a[10] * s) * dam; gx *= sm; gy *= sm;
            float w0 = a[0] * s, c[3] = {0, 0, 0}, trang = 0;
            float net = rim ? cl(ink - rim[(size_t)y * W + x], -1, 1) : 0;
            for (int k = 1; k < 8; k++) {
                if (!a[k]) continue;
                float f = a[k] * s, giu = 1 - ho * (k == 6 ? .85f : 1.f);
                w0 += f * (1 - giu); f *= giu;
                float day = 1 + g->van * (m[0] * .75f + m[2] * .35f) - g->vien * net * 1.3f - .16f * tuoi;
                if (k == 5) trang += f, day = 1 + .5f * g->van * m[0];
                for (int j = 0; j < 3; j++) c[j] += f * g->muc[k][j] * day;
            }
            float va = 1 + .030f * p[1] + .018f * m[2];
            for (int j = 0; j < 3; j++) c[j] += w0 * g->giay[j] * (j == 2 ? va * va : va);
            // ánh sáng xiên trên thớ giấy
            float sh = 1 + g->noi * (gx * g->lx + gy * g->ly) * (.45f + .55f * w0 + .3f * trang);
            float cx = (x + .5f) / W - .5f, cy = (y + .5f) / H - .5f;
            sh *= g->sang * (1 - g->vig * (cx * cx * 1.55f + cy * cy * 1.9f)) * (1 + .05f * (-cx * .8f - cy));
            if (bong) sh *= 1 - bong[(size_t)y * W + x];
            for (int j = 0; j < 3; j++) c[j] *= sh;
            if (loe > 0 && (w0 + trang) > .3f) {
                float l = g->lap * loe * (w0 * .8f + trang * 1.2f) * (bong ? 1 - bong[(size_t)y * W + x] : 1);
                c[0] += l; c[1] += l * .97f; c[2] += l * .88f;
            }
            // mực còn ướt: dải sáng lụa trườn qua, bẻ theo vân ván
            if (tuoi > .003f && g->uot > 0) {
                float t = ((x - g->bx) + (y - H * .5f) * .45f + m[0] * 60 + m2[0] * 26) / g->bw, l = std::exp(-t * t) * (.55f + .45f * m2[0]);
                l = g->uot * tuoi * cl(l) * (1 - w0);
                c[0] += l * .30f; c[1] += l * .28f; c[2] += l * .25f;
            }
            float Y = .2126f * c[0] + .7152f * c[1] + .0722f * c[2];
            uint32_t h = hsh(x, y, g->hat);
            float gr = ((h & 1023) + ((h >> 10) & 1023)) / 1023.f - 1;
            for (int j = 0; j < 3; j++) {
                float z = Y + (c[j] - Y) * g->bao;
                if (g->tg > 0 && z > g->tg) z = g->tg + (1 - g->tg) * (1 - std::exp(-(z - g->tg) / (1 - g->tg)));
                float q = srgb(z) + gr * g->nhieu;
                o[j] = (uint8_t)cl(q + .5f, 0, 255);
            }
        }
    }
}

struct Den { float x, y, z, r, g, b, tam; };   // đèn điểm: vị trí (điểm ảnh, cao), màu, bán kính tắt
struct Van {
    float go[3], den[3];           // gỗ lộ ra, mặt ván phủ mực
    float nen, tu;                 // sáng nền, độ tự sáng của nét khắc
    float ban[8][3];               // màu tự sáng theo mã 1..7
    float go8[8][3];               // màu gỗ lộ ra theo mã 1..7
    float vig, sang, nhieu, bong, sau;
    int nd, hat;
};

// ván đêm. cao: ảnh nét khắc đã làm mờ (để lấy mặt vát), quang: quầng sáng cộng thêm (3 kênh, có thể rỗng)
void van(const uint16_t *acc, int W, int H, int n, const float *go, int nt, const float *M, int nm, const float *cao, const float *quang, const Van *g, const Den *D, uint8_t *out) {
    Tam TG{go, nt};
    const int nl = std::max(1, nm - 1);
    float s = 1.f / n, sm = 1.f / nl;
#pragma omp parallel for schedule(static)
    for (int y = 0; y < H; y++) {
        const uint16_t *a = acc + (size_t)y * W * NK;
        uint8_t *o = out + (size_t)y * W * 3;
        for (int x = 0; x < W; x++, a += NK, o += 3) {
            size_t i = (size_t)y * W + x;
            float le = nm > 1 ? (hsh(x, y, g->hat + 77) & 4095) / 4096.f : 0, gx = 0, gy = 0, p[2] = {0, 0}, q1 = 0;                              // thớ gỗ, nhoè theo máy quay như ở giay()
            for (int l = 0; l < nl; l++) {
                float u, v; toa_do(M + 9 * l, nm > 1, le, x, y, u, v);
                float w[4], pr[4], pd[4], q[4];
                TG.lay(u, v, w); TG.lay(u + 1, v, pr); TG.lay(u, v + 1, pd); TG.lay(u * .31f + 9, v * .31f, q);
                gx += (pr[0] - w[0]) * sm; gy += (pd[0] - w[0]) * sm; p[0] += w[0] * sm; p[1] += w[1] * sm; q1 += q[1] * sm;
            }
            float k0 = a[0] * s, cat = 1 - k0;
            float hx = cao ? (cao[y * (size_t)W + std::min(x + 1, W - 1)] - cao[y * (size_t)W + std::max(x - 1, 0)]) : 0;
            float hy = cao ? (cao[std::min(y + 1, H - 1) * (size_t)W + x] - cao[std::max(y - 1, 0) * (size_t)W + x]) : 0;
            // pháp tuyến: thớ gỗ + mặt vát của nét khắc (khắc = lõm)
            gx *= .16f + .50f * cat; gy *= .16f + .50f * cat;
            float nx = -gx * 1.4f + hx * g->sau, ny = -gy * 1.4f + hy * g->sau, nz = 1, il = 1 / std::sqrt(nx * nx + ny * ny + 1);
            nx *= il; ny *= il; nz = il;
            float c[3] = {0, 0, 0}, alb = (1 + .22f * p[1] + .16f * q1);
            float tu[3] = {0, 0, 0}, gm[3] = {0, 0, 0};
            for (int k = 1; k < 8; k++) if (a[k]) { float f = a[k] * s; for (int j = 0; j < 3; j++) tu[j] += f * g->ban[k][j], gm[j] += f * g->go8[k][j]; }
            float kd[3], F0 = .045f;
            for (int j = 0; j < 3; j++) { kd[j] = k0 * g->den[j] * (1 + .5f * p[1]) + gm[j] * alb; c[j] = kd[j] * g->nen; }
            for (int d = 0; d < g->nd; d++) {
                float lx = D[d].x - x, ly = D[d].y - y, lz = D[d].z, r2 = lx * lx + ly * ly + lz * lz, r = std::sqrt(r2), tat = 1 / (1 + r2 / (D[d].tam * D[d].tam));
                tat *= tat * (1 + .0f);
                lx /= r; ly /= r; lz /= r;
                float df = cl(nx * lx + ny * ly + nz * lz);
                float hxx = lx, hyy = ly, hzz = lz + 1, hl = 1 / std::sqrt(hxx * hxx + hyy * hyy + hzz * hzz), nh = cl((nx * hxx + ny * hyy + nz * hzz) * hl);
                float gl = nh * nh; gl *= gl; gl *= gl; gl *= gl; gl = gl * (.35f + .65f * gl * gl);      // mặt mực bóng dọc thớ
                float sp = g->bong * k0 * gl * (.55f + .8f * cl(.5f + p[0])) * (1 + F0);
                const float L[3] = {D[d].r, D[d].g, D[d].b};
                for (int j = 0; j < 3; j++) c[j] += tat * L[j] * (kd[j] * df * 1.6f + sp);
            }
            float khe = cao ? cl(1.25f - .5f * cao[i], .3f, 1.f) : 1;
            for (int j = 0; j < 3; j++) c[j] = c[j] * (cat > 0 ? (1 - cat) + cat * khe : 1) + tu[j] * g->tu * (.8f + .3f * alb * .5f);
            if (quang) for (int j = 0; j < 3; j++) c[j] += quang[i * 3 + j];
            float cx = (x + .5f) / W - .5f, cy = (y + .5f) / H - .5f, sh = g->sang * (1 - g->vig * (cx * cx * 1.6f + cy * cy * 2.0f));
            uint32_t h = hsh(x, y, g->hat);
            float gr = ((h & 1023) + ((h >> 10) & 1023)) / 1023.f - 1;
            for (int j = 0; j < 3; j++) {
                float z = c[j] * sh;
                z = z > .55f ? .55f + .45f * (1 - std::exp(-(z - .55f) / .45f)) : z;
                o[j] = (uint8_t)cl(srgb(z) + gr * g->nhieu + .5f, 0, 255);
            }
        }
    }
}
}
