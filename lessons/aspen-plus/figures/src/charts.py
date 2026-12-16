"""數據圖。數值全部讀自 code/equilibrium.json（我們自己的平衡模型跑出來的）。
執行：python lessons/aspen-plus/figures/src/charts.py [圖名 ...]
"""

from __future__ import annotations

import json
import logging
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402

logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)
OUT = Path(__file__).resolve().parent.parent
CODE = OUT.parent / "code"
for f in ("WenQuanYi Zen Hei", "Noto Sans CJK TC", "Noto Sans TC", "PingFang TC"):
    if any(f == x.name for x in font_manager.fontManager.ttflist):
        plt.rcParams["font.family"] = [f, "DejaVu Sans"]
        break
plt.rcParams.update({"axes.unicode_minus": False, "mathtext.fontset": "dejavusans",
                     "font.size": 13, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "axes.axisbelow": True, "grid.color": "#e3e6ec",
                     "grid.linewidth": 0.8, "axes.edgecolor": "#8a93a3",
                     "axes.titleweight": "bold", "axes.titlesize": 14,
                     "figure.dpi": 100, "savefig.dpi": 200})
INK, MUTED = "#1d2330", "#5b6475"
BLUE, ORANGE, TEAL, PURPLE, GREEN, RED = ("#2f6fb3", "#d47c18", "#1b8a8f", "#7b4bb3", "#2f9e6e", "#c23b3b")
D = json.loads((CODE / "equilibrium.json").read_text("utf-8"))

GASES = [("H2", "H₂", TEAL), ("CO", "CO", BLUE), ("CO2", "CO₂", ORANGE), ("CH4", "CH₄", PURPLE)]


def save(fig, name):
    fig.savefig(OUT / f"{name}.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("寫入", name)


# ── 5-1 三個操作變數的敏感度 ──────────────────────────────────
def fd5_1_sensitivity():
    keys = [("T", "氣化溫度（°C）", "固定 ER 0.25、S/B 0"),
            ("ER", "當量比 ER", "固定 800 °C、S/B 0"),
            ("SB", "蒸汽／生質比 S/B（kg/kg）", "固定 800 °C、ER 0.25")]
    fig, axes = plt.subplots(1, 3, figsize=(14.4, 5.4), sharey=True)
    for ax, (k, xlabel, fixed) in zip(axes, keys):
        s = D["sweeps"][k]
        xs = s["xs"]
        for g, lab, col in GASES:
            ax.plot(xs, [p["frac"][g] * 100 for p in s["points"]], "-", color=col, lw=2.6, label=lab)
        ax2 = ax.twinx()
        ax2.plot(xs, [p["lhv_MJ_Nm3"] for p in s["points"]], "--", color=MUTED, lw=2.0)
        ax2.set_ylim(0, 12)
        ax2.grid(False)
        ax2.spines["top"].set_visible(False)
        if ax is axes[-1]:
            ax2.set_ylabel("乾氣低位熱值（MJ/Nm³，灰虛線）", color=MUTED, fontsize=12)
        else:
            ax2.set_yticks([])
            ax2.spines["right"].set_visible(False)
        ax.set_xlabel(f"{xlabel}\n（{fixed}）")
        ax.set_title(s["zh"], fontsize=14)
        ax.set_ylim(0, 44)
    axes[0].set_ylabel("乾基莫耳分率（%，含 N₂）")
    axes[0].legend(fontsize=12, frameon=False, loc="upper left", ncol=2)
    fig.suptitle("圖 5-1　一次只改一個變數：平衡模型算出來的趨勢", fontsize=16, fontweight="bold")
    base = D["base_point"]
    b = D["biomass"]
    fig.text(0.005, -0.08,
             "我們自己寫的化學計量平衡模型（lessons/aspen-plus/code/equilibrium.py），"
             "不是 Aspen Plus 的輸出，但用的是 RGibbs 的同一套假設：完全平衡、無焦油、"
             f'CH₄ 是唯一的碳氫化合物。木屑的元素比 C : H : O ＝ 1 : {b["x"]:.2f} : {b["y"]:.2f}。\n'
             f'基準點（800 °C、ER 0.25、空氣）算出乾氣熱值 {base["lhv_MJ_Nm3"]} MJ/Nm³，'
             "落在綜述文獻說的空氣氣化 4–7 MJ/Nm³ 區間內 [1]——模型和文獻對得上。\n"
             "中間那張：ER 拉高，H₂ 和 CO 一起掉、CO₂ 上升、熱值從 8.6 掉到 4.1 MJ/Nm³，"
             "等於把一部分產品燒掉。左邊那張的 H₂ 幾乎是平的，第 5 章會解釋為什麼。",
             fontsize=11, color=MUTED)
    fig.tight_layout()
    save(fig, "fd5-1-sensitivity")


FIGS = {"fd5-1-sensitivity": fd5_1_sensitivity}

if __name__ == "__main__":
    for k in (sys.argv[1:] or list(FIGS)):
        FIGS[k]()
