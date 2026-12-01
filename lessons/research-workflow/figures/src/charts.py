"""數據圖。數值全部讀自 code/scans.json（litscan 真的跑出來的），不在這裡寫死。
執行：python lessons/research-workflow/figures/src/charts.py [圖名 ...]
"""

from __future__ import annotations

import json
import logging
import sys
from pathlib import Path

import matplotlib
import matplotlib.ticker as mt

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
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
                     "axes.titleweight": "bold", "axes.titlesize": 15,
                     "figure.dpi": 100, "savefig.dpi": 200})
INK, MUTED, GREY = "#1d2330", "#5b6475", "#8a93a3"
BLUE, ORANGE, TEAL, PURPLE, GREEN, RED = ("#2f6fb3", "#d47c18", "#1b8a8f", "#7b4bb3", "#2f9e6e", "#c23b3b")
D = json.loads((CODE / "scans.json").read_text("utf-8"))
DATE = D["run_date"]


def save(fig, name):
    fig.savefig(OUT / f"{name}.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("寫入", name)


def plain_log(ax, which="x"):
    for axis in ((ax.xaxis,) if which == "x" else (ax.yaxis,)):
        axis.set_major_formatter(mt.FuncFormatter(lambda v, _: f"{v:g}"))
        axis.set_minor_formatter(mt.NullFormatter())


# ── 1-1 讀得完 vs 讀不完 ──────────────────────────────────────
def fd1_1_readable():
    rows = sorted(D["compare"], key=lambda r: r["per_year"])
    y = np.arange(len(rows))
    fig, ax = plt.subplots(figsize=(11, 5.4))
    colors = [GREEN if r["readable"] else RED for r in rows]
    ax.barh(y, [r["per_year"] for r in rows], color=colors, height=0.6)
    for i, r in enumerate(rows):
        ax.text(r["per_year"] * 1.25, i, f'{r["per_year"]:,} 篇／年',
                va="center", fontsize=11.5, color=INK)
    ax.set_xscale("log")
    plain_log(ax, "x")
    ax.set_yticks(y)
    ax.set_yticklabels([r["zh"] for r in rows], fontsize=12)
    ax.set_xlim(10, 3e6)
    cap = 3 * 52 * 60 / 20
    ax.axvline(cap, color=INK, ls="--", lw=1.8)
    ax.text(cap * 1.3, 0.55, f"每週讀 3 小時的上限\n（每篇 20 分鐘 ＝ 一年 {cap:.0f} 篇）",
            fontsize=11.5, color=INK, va="center")
    ax.set_xlabel("最近一個完整年度的論文數（對數軸）")
    ax.set_title("圖 1-1　你的三個題目其實都讀得完，整個領域才讀不完")
    ax.grid(axis="y", visible=False)
    fig.text(0.01, -0.06, f"OpenAlex 標題與摘要檢索，{DATE} 查詢。綠色＝一年讀得完，紅色＝讀不完。"
             "兩者差四到五個數量級——這就是為什麼「把題目收斂到讀得完的粒度」是閱讀策略的第一步。",
             fontsize=10.5, color=MUTED)
    save(fig, "fd1-1-readable")


# ── 1-2 三條研究線的成長 ──────────────────────────────────────
def fd1_2_growth():
    keys = [("ad_ml", BLUE), ("cw_nh4", TEAL), ("rhoto", PURPLE)]
    fig, ax = plt.subplots(figsize=(10.4, 5.4))
    for k, c in keys:
        s = D["scans"][k]
        yrs = {int(a): b for a, b in s["years"].items()}
        xs = sorted(y for y in yrs if y <= int(DATE[:4]))
        ax.plot(xs, [yrs[x] for x in xs], "o-", color=c, lw=2.6, ms=7, label=s["zh"])
        ax.annotate(f'{yrs[xs[-1]]}', (xs[-1], yrs[xs[-1]]), xytext=(6, 0),
                    textcoords="offset points", fontsize=11.5, color=c, va="center")
    ax.set_xlabel("出版年")
    ax.set_ylabel("論文數")
    ax.set_title("圖 1-2　同樣是「你的題目」，成長速度差很多")
    ax.legend(fontsize=11.5, frameon=False, loc="upper left")
    fig.text(0.01, -0.04, f"OpenAlex，{DATE} 查詢。最後一年通常還沒收完整，看趨勢不要看最後一點。"
             "沼氣×機器學習五年內成長十倍以上，紅酵母約三倍，人工濕地×氨氮則是持平——"
             "成長快的題目競爭也快，持平的題目反而可能有空間。", fontsize=10.5, color=MUTED)
    save(fig, "fd1-2-growth")


# ── 4-1 共被引核心 ────────────────────────────────────────────
def fd4_1_snowball():
    sb = D["snowball"]["ad_ml_seed"]
    core = sb["co_cited_core"][:8][::-1]
    y = np.arange(len(core))
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(12.6, 5.2), sharey=True,
                                  gridspec_kw={"width_ratios": [1, 1]})
    ax.barh(y, [w["co_count"] for w in core], color=ORANGE, height=0.6)
    for i, w in enumerate(core):
        ax.text(w["co_count"] + 0.4, i, str(w["co_count"]), va="center", fontsize=11.5)
    ax.set_xlabel("被多少篇「引用種子論文的文章」一起引用")
    ax.set_title("共被引次數：這個子領域的共同底本", fontsize=14)
    ax2.barh(y, [w["cited"] for w in core], color=BLUE, height=0.6)
    for i, w in enumerate(core):
        ax2.text(w["cited"] + 8, i, f'{w["cited"]}', va="center", fontsize=11.5)
    ax2.set_xlabel("這篇自己的總被引次數")
    ax2.set_title("總被引：不一定同一個排序", fontsize=14)
    ax.set_yticks(y)
    ax.set_yticklabels([f'{w["year"]}　{w["title"][:34]}…' for w in core], fontsize=10.5)
    for a in (ax, ax2):
        a.grid(axis="y", visible=False)
    fig.suptitle("圖 4-1　共被引挑出來的「非讀不可」清單", fontsize=15.5, fontweight="bold")
    fig.text(0.01, -0.05,
             f'種子論文：{sb["seed"]["title"][:60]}（{sb["seed"]["year"]}）。'
             f'它被 {sb["n_citers"]} 篇引用；取其中 60 篇，看它們還一起引用了誰。{DATE} 查詢。'
             "兩張圖排序不同的意思是：總被引高的不一定是這個子領域的核心。",
             fontsize=10.5, color=MUTED)
    fig.tight_layout()
    save(fig, "fd4-1-snowball")


# ── b3-1 上升中的子主題 ───────────────────────────────────────
def fdb3_1_rising():
    fig, axes = plt.subplots(1, 2, figsize=(13, 5.4))
    for ax, key, color in ((axes[0], "green_h2", ORANGE), (axes[1], "biogas", TEAL)):
        r = D["rising"][key]
        rows = r["rising"][:5][::-1]
        y = np.arange(len(rows))
        ax.barh(y - 0.17, [x["before_per_year"] for x in rows], 0.34,
                color=GREY, label=f'{r["baseline_window"][0]}–{r["baseline_window"][1]} 平均')
        ax.barh(y + 0.17, [x["recent_per_year"] for x in rows], 0.34,
                color=color, label=f'{r["recent_window"][0]}–{r["recent_window"][1]} 平均')
        for i, x in enumerate(rows):
            ax.text(x["recent_per_year"] * 1.03, i + 0.17, f'×{x["rate_ratio"]}',
                    va="center", fontsize=11, color=color, fontweight="bold")
        ax.set_yticks(y)
        ax.set_yticklabels([x["topic"][:30] for x in rows], fontsize=10.5)
        ax.set_xlabel("每年論文數")
        ax.set_title(f'{r["zh"]}：佔比上升最多的子主題', fontsize=14)
        ax.legend(fontsize=10.5, frameon=False, loc="lower right")
        ax.grid(axis="y", visible=False)
    fig.suptitle("圖 3-1　哪些子主題正在變熱：兩個題目的對照", fontsize=15.5, fontweight="bold")
    fig.text(0.01, -0.05, f"OpenAlex 主題分類，{DATE} 查詢。兩個視窗長度不同，所以比的是每年平均。"
             "綠氫那邊成長 4–6 倍，沼氣這邊 1.5–2 倍——同樣叫「上升」，量級差很多。"
             "注意：主題分類是模型做的，會有錯；佔比上升也不等於重要。",
             fontsize=10.5, color=MUTED)
    fig.tight_layout()
    save(fig, "fdb3-1-rising")


FIGS = {"fd1-1-readable": fd1_1_readable, "fd1-2-growth": fd1_2_growth,
        "fd4-1-snowball": fd4_1_snowball, "fdb3-1-rising": fdb3_1_rising}

if __name__ == "__main__":
    for k in (sys.argv[1:] or list(FIGS)):
        if k in FIGS:
            FIGS[k]()
