import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

fig, ax = plt.subplots(figsize=(7.2, 2.5), dpi=220)
ax.set_xlim(0, 100); ax.set_ylim(0, 36); ax.axis("off")

def box(x, y, w, h, text, fc="#ffffff", ec="#333333", fs=6.4, lw=0.9):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.2,rounding_size=0.8", fc=fc, ec=ec, lw=lw))
    ax.text(x + w/2, y + h/2, text, ha="center", va="center", fontsize=fs, linespacing=1.2)

def arrow(x1, y1, x2, y2, both=False):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="<|-|>" if both else "-|>",
                                 mutation_scale=6, lw=0.9, color="#222222", shrinkA=0, shrinkB=0))

box(1, 11, 16, 14, "CV32E40X\nRV32IM+Zbb\n\nyoklamalı MMIO\nsürücüsü", fc="#e8eef9")
box(21, 14, 12, 8, "OBI → APB\nköprüsü", fc="#f3f3f3")
arrow(17.4, 18, 20.6, 18, both=True)
arrow(33.4, 18, 38.6, 18, both=True)
ax.text(36, 19.2, "APB", ha="center", va="bottom", fontsize=6.2)

ax.add_patch(FancyBboxPatch((39, 1), 60, 34, boxstyle="round,pad=0.2,rounding_size=1.0",
                            fc="#fbfaf3", ec="#8a6d00", lw=1.2, linestyle="--"))
ax.text(69, 32.6, "apb_sw hızlandırıcısı", ha="center", va="center", fontsize=7.2, fontweight="bold", color="#6b5400")

xs = [41.5, 62, 82.5]; w = 15.5
box(xs[0], 20, w, 8.5, "MMIO yazmaçları\nCTRL · STATUS\nLEN_Q/T · RESULT", fs=5.8)
box(xs[1], 20, w, 8.5, "Denetim FSM'i\nBUSY / DONE\n(yoklama · irq)", fs=5.8)
box(xs[2], 20, w, 8.5, "Skor kaydı\nen büyük H → RESULT", fs=5.8)
box(xs[0], 4, w, 11, "Yerel tamponlar\nQBUF 256 B\nTBUF 256 B\n(4 baz / sözcük)", fc="#e9f5ec", fs=5.8)
box(xs[1], 4, w, 11, "H / E satır\ntamponları\n10 bit × 255\n(≈0,64 KB)", fc="#e9f5ec", fs=5.8)
box(xs[2], 4, w, 11, "P × PE\n10 bit işaretli\nSmith-Waterman\n(anti-diyagonal)", fc="#fdebe6", fs=5.8)

arrow(xs[0]+w/2, 20, xs[0]+w/2, 15.4)
arrow(xs[0]+w+0.3, 9.5, xs[1]-0.3, 9.5, both=True)
arrow(xs[1]+w+0.3, 9.5, xs[2]-0.3, 9.5, both=True)
arrow(xs[1]+w/2, 15.4, xs[1]+w/2, 19.6)
arrow(xs[2]+w/2, 15.4, xs[2]+w/2, 19.6)
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "yolb_block.png")
plt.savefig(out, bbox_inches="tight", pad_inches=0.04, facecolor="white")
