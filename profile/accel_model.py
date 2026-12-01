import math

# Profil analizinden ölçülen sabitler
F_HOTSPOT = 0.998147
CYC_BASE_CELL = 26   # RV32IM+Zbb (CPI=1 varsayımı)
CYC_YOLA_CELL = 18   # Yol A: sw.score + sw.gap (objdump ölçümü, CPI=1)

# Yol B (APB MMIO) model varsayımları (Hafta 6 ders örneğiyle uyumlu)
APB_CYC_PER_ACCESS = 3   # SETUP + ACCESS + boşta
T_KURULUM = 5 * APB_CYC_PER_ACCESS  # LEN_Q, LEN_T, CTRL(START), STATUS, RESULT = 15 çevrim

def yol_a_cycles(m, n):
    return CYC_YOLA_CELL * m * n

def base_cycles(m, n):
    return CYC_BASE_CELL * m * n

def yol_b_breakdown(m, n, pe_count=1):
    # 4 baz / 32-bit sözcük paketli aktarım
    words = math.ceil(m / 4) + math.ceil(n / 4)
    t_aktarim = words * APB_CYC_PER_ACCESS
    # Hesap: pe_count işlem birimi (anti-diyagonal boru hattı / dalga cephesi)
    t_hesap = math.ceil(m / pe_count) * n + (pe_count - 1)
    t_toplam = T_KURULUM + t_aktarim + t_hesap
    return T_KURULUM, t_aktarim, t_hesap, t_toplam

def amdahl(s):
    return 1.0 / ((1.0 - F_HOTSPOT) + (F_HOTSPOT / s))

print("=== Tipik İş Boyutu (m=150, n=170 -> 25.500 hücre) ===")
m_typ, n_typ = 150, 170
t_base = base_cycles(m_typ, n_typ)
t_yola = yol_a_cycles(m_typ, n_typ)
print(f"Taban (RV32IM+Zbb): {t_base:,} çevrim")
print(f"Yol A (Özel komut): {t_yola:,} çevrim | s={t_base/t_yola:.2f}x | Amdahl S={amdahl(t_base/t_yola):.2f}x")

for pe in [1, 4, 8]:
    tk, ta, th, tt = yol_b_breakdown(m_typ, n_typ, pe_count=pe)
    comm_pct = 100.0 * (tk + ta) / tt
    s_vs_base = t_base / tt
    print(f"\nYol B (APB, P={pe} PE):")
    print(f"  T_kurulum={tk}, T_aktarim={ta}, T_hesap={th:,} -> T_toplam={tt:,} çevrim")
    print(f"  İletişim payı: %{comm_pct:.2f} | Tabana göre s={s_vs_base:.2f}x | Amdahl S={amdahl(s_vs_base):.2f}x")

print("\n=== Başa Baş Noktası (n*, m=n varsayımıyla) ===")
for pe in [1, 4, 8]:
    n_star = None
    for n in range(1, 500):
        if yol_b_breakdown(n, n, pe_count=pe)[3] <= yol_a_cycles(n, n):
            n_star = n
            break
    print(f"Yol B (P={pe} PE) vs Yol A başa baş noktası: n* = {n_star} baz (tipik n=170 >> n*)")
