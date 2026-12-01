import csv

# Ölçüt, Ağırlık(%), Yol A (1-5), Yol B (1-5), Dayanak
criteria = [
    ("Beklenen hızlanma (Amdahl, iletişim dahil)", 25, 2, 5, "Yol A: 1.44x (objdump) vs Yol B: 24.6x-83.5x (model)"),
    ("İletişim / veri hareketi payı",              15, 5, 5, "Yol A: %0; Yol B: %1.0-%3.8 (n*=2 << 170)"),
    ("Ek alan",                                    15, 5, 3, "Yol A: ~500 GE; Yol B: ~1.2 KB yerel tampon + PE"),
    ("Enerji / güç (tahmin)",                      10, 3, 4, "Yol B'de komut getirme/çözme ek yükü kalkar"),
    ("Yazılım değişikliği ve esneklik",            10, 4, 3, "Yol A: .insn; Yol B: MMIO sürücü (parametre yazmaçla esnek)"),
    ("Tasarım ve doğrulama zorluğu",               10, 4, 3, "Yol A: birleşimsel; Yol B: FSM + APB + tampon"),
    ("Gerçekleştirilebilirlik (araç, zaman, risk)",          15, 5, 4, "Yol B için dersin apb_dotacc şablonu mevcut"),
]

def calc_scores(weights):
    a_tot = sum(w * c[2] for w, c in zip(weights, criteria)) / 100.0
    b_tot = sum(w * c[3] for w, c in zip(weights, criteria)) / 100.0
    return a_tot, b_tot

# CSV olarak depoya kaydet
with open("profile/decision_matrix.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Olcut", "Agirlik_%", "Yol_A_Puan", "Yol_B_Puan", "Dayanak"])
    for c in criteria:
        w.writerow(c)
    a0, b0 = calc_scores([c[1] for c in criteria])
    w.writerow(["AGIRLIKLI TOPLAM", 100, f"{a0:.2f}", f"{b0:.2f}", "Secilen: Yol B"])

print("=== KARAR MATRİSİ (Temel Ağırlıklar) ===")
for c in criteria:
    print(f"- {c[0]:42s} | %{c[1]:2d} | A:{c[2]} | B:{c[3]}")
print(f"==> Ağırlıklı Toplam: Yol A = {a0:.2f} / 5.00 | Yol B = {b0:.2f} / 5.00\n")

# Duyarlılık analizi: farklı öncelik senaryoları
scenarios = {
    "Alan & Basitlik Odaklı (Alan %30, Zorluk %20, Hızlanma %10)": [10, 10, 30, 5, 10, 20, 15],
    "Performans Odaklı (Hızlanma %40, İletişim %20)":              [40, 20, 10, 10, 5, 5, 10],
    "Eşit Ağırlıklı (Tüm ölçütler eşit)":                          [14.3, 14.3, 14.3, 14.3, 14.3, 14.3, 14.2],
}

print("=== DUYARLILIK ANALİZİ ===")
for name, wts in scenarios.items():
    sa, sb = calc_scores(wts)
    winner = "Yol B" if sb > sa else "Yol A"
    print(f"- {name}\n  Yol A = {sa:.2f} | Yol B = {sb:.2f} -> Kazanan: {winner}")
