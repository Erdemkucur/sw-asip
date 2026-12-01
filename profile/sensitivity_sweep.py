#!/usr/bin/env python3
"""Karar matrisi duyarlilik taramasi (profile/decision_matrix.py'yi tamamlar).
Puanlar ve ana agirliklar decision_matrix.py ile ayni; sayi turu: modellenmis."""
import csv

NAMES = ["Hizlanma", "Iletisim", "Alan", "Enerji", "Yazilim/esneklik",
         "Tasarim/dogrulama", "Gerceklestirilebilirlik"]
BASE_W = [25, 15, 15, 10, 10, 10, 15]
A = [2, 5, 5, 3, 4, 4, 5]
B = [5, 5, 3, 4, 3, 3, 4]

def score(w, s):
    return sum(wi * si for wi, si in zip(w, s)) / sum(w)

def scaled(idx, new_w):
    """idx. olcutun agirligini new_w yap, digerlerini orantili olcekle (toplam 100)."""
    rest = sum(BASE_W) - BASE_W[idx]
    k = (100 - new_w) / rest
    return [new_w if i == idx else BASE_W[i] * k for i in range(len(BASE_W))]

def threshold(idx, a_scores=A):
    """B'nin A'yi gectigi en kucuk agirlik (0.1 adimla); yoksa None."""
    for t in range(0, 1000):
        w = t / 10
        if w > 100: break
        ww = scaled(idx, w)
        if score(ww, B) > score(ww, a_scores):
            return w
    return None

print("=== Temel agirlik ===")
print(f"A={score(BASE_W, A):.2f}  B={score(BASE_W, B):.2f}\n")

print("=== Tek olcut taramasi (digerleri orantili olceklenir) ===")
print("Olcut                   | Base | B'nin kazanmaya basladigi agirlik")
for i, n in enumerate(NAMES):
    t = threshold(i)
    hi = scaled(i, 60); lo = scaled(i, 0)
    d_hi = score(hi, B) - score(hi, A); d_lo = score(lo, B) - score(lo, A)
    if d_lo <= 0 < d_hi:
        s = f"B, w > ~%{t:.1f} iken kazanir"
    elif d_lo > 0 >= d_hi:
        w_c = next(x/10 for x in range(0, 1000) if score(scaled(i, x/10), B) <= score(scaled(i, x/10), A))
        s = f"B, w < ~%{w_c:.1f} iken kazanir"
    else:
        s = "karari tek basina degistirmez"
    print(f"{n:23s} | %{BASE_W[i]:<3d} | {s}")

print("\n=== Hizlanma x Alan agirligi (digerleri orantili) ===")
print("Hizlanma\\Alan | " + " ".join(f"%{a:<3d}" for a in (5, 15, 25, 35)))
for h in (10, 20, 25, 30, 40):
    row = []
    for a in (5, 15, 25, 35):
        rest_idx = [i for i in range(7) if i not in (0, 2)]
        rest = sum(BASE_W[i] for i in rest_idx)
        k = (100 - h - a) / rest
        w = [0]*7
        w[0], w[2] = h, a
        for i in rest_idx: w[i] = BASE_W[i] * k
        row.append("B" if score(w, B) > score(w, A) else "A")
    print(f"%{h:<12d} | " + "    ".join(row))

print("\n=== Yol A'ya paketli komut (K3, ~2.88x) eklenirse: hizlanma puani 2 -> 3 ===")
A3 = [3] + A[1:]
print(f"Base: A={score(BASE_W, A3):.2f}  B={score(BASE_W, B):.2f}")
t = threshold(0, A3)
print(f"B'nin kazanmaya basladigi hizlanma agirligi: ~%{t:.1f}")

with open("sensitivity_sweep.csv", "w", newline="") as f:
    wr = csv.writer(f)
    wr.writerow(["hizlanma_agirligi", "A", "B", "kazanan"])
    for h in range(0, 61, 5):
        w = scaled(0, h)
        sa, sb = score(w, A), score(w, B)
        wr.writerow([h, f"{sa:.2f}", f"{sb:.2f}", "B" if sb > sa else "A"])
