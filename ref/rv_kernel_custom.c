#include <stdint.h>

static inline int32_t sw_score(uint32_t q, uint32_t t) {
    int32_t r;
    asm volatile(".insn r 0x0B, 0, 0, %0, %1, %2"
                 : "=r"(r) : "r"(q), "r"(t));
    return r;
}

static inline int32_t sw_gap(int32_t h_val, int32_t g_val) {
    int32_t r;
    asm volatile(".insn r 0x0B, 1, 0, %0, %1, %2"
                 : "=r"(r) : "r"(h_val), "r"(g_val));
    return r;
}

static inline int32_t max2(int32_t a, int32_t b) {
    return a > b ? a : b;
}

int32_t sw_row_custom(const uint8_t *t, int n, uint8_t qi,
                      int32_t *H, int32_t *E, int32_t best) {
    int32_t diag = 0, Hleft = 0, F = -6;
    for (int j = 1; j <= n; j++) {
        int32_t s   = sw_score(qi, t[j - 1]);
        int32_t Hup = H[j];
        int32_t ej  = sw_gap(Hup, E[j]);
        F           = sw_gap(Hleft, F);
        E[j]        = ej;
        int32_t h   = max2(0, max2(diag + s, max2(ej, F)));
        diag        = Hup;
        H[j]        = h;
        Hleft       = h;
        if (h > best) best = h;
    }
    return best;
}
