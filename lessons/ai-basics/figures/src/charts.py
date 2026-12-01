"""四個示範的數據圖。數值全部讀自 code/demos.json，不在這裡寫死。
執行：python lessons/ai-basics/figures/src/charts.py [圖名 ...]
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
D = json.loads((CODE / "demos.json").read_text("utf-8"))


def save(fig, name):
    fig.savefig(OUT / f"{name}.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("寫入", name)


def plain_log(ax, which="y"):
    for axis in ((ax.yaxis,) if which == "y" else (ax.xaxis,)):
        axis.set_major_formatter(mt.FuncFormatter(lambda v, _: f"{v:g}"))
        axis.set_minor_formatter(mt.NullFormatter())


# ── 示範 1：外推 ───────────────────────────────────────────────
def fd6_1_extrapolation():
    e = D["extrapolation"]
    rows = e["rows"]
    degs = [r["degree"] for r in rows]
    x = np.arange(len(degs))
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(12.6, 5.4),
                                  gridspec_kw={"width_ratios": [1.15, 1]})

    w = 0.27
    ax.bar(x - w, [r["train_rmse"] for r in rows], w, label="訓練誤差", color=GREY)
    ax.bar(x, [r["inrange_rmse"] for r in rows], w, label="訓練範圍內", color=BLUE)
    ax.bar(x + w, [r["extrap_rmse"] for r in rows], w, label="訓練範圍外（外推）", color=RED)
    ax.set_yscale("log")
    plain_log(ax, "y")
    ax.set_xticks(x)
    ax.set_xticklabels([f"{d} 次" for d in degs])
    ax.set_xlabel("多項式次數")
    ax.set_ylabel("RMSE（對數軸）")
    ax.set_title("次數越高，訓練誤差越小——但外推越糟", fontsize=14)
    ax.legend(fontsize=11, frameon=False, loc="upper left")
    b = next(r for r in rows if r["degree"] == e["best_inrange_degree"])
    ax.annotate(f'範圍內最準的 {b["degree"]} 次\n外推也差 {round(b["extrap_rmse"]/b["inrange_rmse"])} 倍',
                xy=(degs.index(b["degree"]) + w, b["extrap_rmse"]), xytext=(-0.3, 300),
                fontsize=11.5, color=RED,
                arrowprops=dict(arrowstyle="->", color=RED, lw=1.3))

    rng = np.random.default_rng(D["seed"])
    def truth(v):
        return 8.0 * v / (2.0 + v)
    n = e["n_train"]
    xt = rng.uniform(0, 6, n)
    yt = truth(xt) + rng.normal(0, e["noise_sd"], n)
    xs = np.linspace(0, 10, 400)
    ax2.axvspan(0, 6, color=BLUE, alpha=0.07)
    ax2.axvspan(6, 10, color=RED, alpha=0.07)
    ax2.plot(xs, truth(xs), color=INK, lw=2.6, label="真實關係")
    for deg, c in ((3, GREEN), (9, ORANGE), (15, RED)):
        p = np.poly1d(np.polyfit(xt, yt, deg))
        ax2.plot(xs, p(xs), color=c, lw=2.0, ls="--", label=f"{deg} 次多項式")
    ax2.plot(xt, yt, "o", color=GREY, ms=4, alpha=0.7, label="訓練資料")
    ax2.set_ylim(-2, 14)
    ax2.set_xlim(0, 10)
    ax2.set_xlabel("基質濃度（模擬）")
    ax2.set_ylabel("反應速率（模擬）")
    ax2.set_title("離開訓練範圍（灰線右側）就各走各的", fontsize=14)
    ax2.axvline(6, color=INK, ls=":", lw=1.6)
    ax2.text(6.1, 13.2, "訓練資料到此為止", fontsize=11, color=INK)
    ax2.legend(fontsize=10.5, frameon=False, loc="lower right")
    fig.suptitle("圖 6-1　模型在它沒看過的範圍沒有意見", fontsize=15.5, fontweight="bold")
    fig.text(0.01, -0.03, "模擬資料。真實關係是飽和曲線 v = 8x/(2+x)，加上標準差 0.35 的雜訊，"
             f'訓練樣本 {n} 點、只取 x ∈ [0, 6]。', fontsize=10.5, color=MUTED)
    fig.tight_layout()
    save(fig, "fd6-1-extrapolation")


# ── 示範 2：資料洩漏 ───────────────────────────────────────────
def fd6_2_leakage():
    k = D["leakage"]
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(12.4, 5.0),
                                  gridspec_kw={"width_ratios": [1, 1.25]})
    names = ["隨機 5 折\n（錯的做法）", "依時間切分\n（對的做法）", "打亂時間後\n（對照）"]
    vals = [k["r2_random_kfold"], k["r2_time_split"], k["r2_shuffled_control"]]
    colors = [RED, GREEN, GREY]
    bars = ax.bar(names, vals, color=colors, width=0.56)
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.02, f"{v:.3f}", ha="center",
                fontsize=13, fontweight="bold")
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("測試 R²")
    ax.set_title(f'同一份資料、同一個模型，差 {k["inflation"]:.3f}', fontsize=14)
    ax.annotate("", xy=(0, k["r2_random_kfold"]), xytext=(1, k["r2_time_split"]),
                arrowprops=dict(arrowstyle="<->", color=INK, lw=1.4))
    ax.text(0.5, (k["r2_random_kfold"] + k["r2_time_split"]) / 2 + 0.05, "高估",
            ha="center", fontsize=12.5, color=INK, fontweight="bold")

    rng = np.random.default_rng(D["seed"] + 1)
    n = k["n"]
    t = np.arange(n)
    y = 40 + 3.0 * np.sin(2 * np.pi * t / 7) + np.cumsum(rng.normal(0, 0.12, n)) + rng.normal(0, 0.8, n)
    cut = int(n * 0.8)
    ax2.plot(t[:cut], y[:cut], color=BLUE, lw=1.1, label="訓練（前 80%）")
    ax2.plot(t[cut:], y[cut:], color=ORANGE, lw=1.1, label="測試（後 20%）")
    rs = np.random.default_rng(D["seed"] + 2)
    pick = rs.choice(n, 60, replace=False)
    ax2.plot(t[pick], y[pick], "x", color=RED, ms=6, mew=1.6,
             label="隨機切分時被放進訓練集的點")
    ax2.axvline(cut, color=INK, ls=":", lw=1.6)
    ax2.set_xlabel("天")
    ax2.set_ylabel("每日產氣量（模擬）")
    ax2.set_title("紅叉散在整段時間上——模型看得到未來", fontsize=14)
    ax2.legend(fontsize=10.5, frameon=True, facecolor="white", loc="upper left")
    fig.suptitle("圖 6-2　時序資料用隨機切分驗證，分數是假的", fontsize=15.5, fontweight="bold")
    fig.text(0.01, -0.04, "模擬資料：每日產氣量＝基線＋每週節奏＋隨機漂移＋雜訊，用前 1、2、3、7 天的值當特徵。"
             "「打亂時間後」那根是對照——把時間順序破壞掉，R² 就掉到 0 附近，證明前兩根的分數來自自相關。",
             fontsize=10.5, color=MUTED)
    fig.tight_layout()
    save(fig, "fd6-2-leakage")


# ── 示範 3：不平衡資料 ─────────────────────────────────────────
def fd6_3_imbalance():
    m = D["imbalance"]
    tri, real = m["trivial"], m["threshold_model"]
    keys = [("accuracy", "準確率"), ("recall", "召回率\n（抓到幾成異常）"),
            ("precision", "精確率"), ("f1", "F1"), ("balanced_accuracy", "平衡準確率")]
    x = np.arange(len(keys))
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(12.4, 5.0),
                                  gridspec_kw={"width_ratios": [1.3, 1]})
    w = 0.36
    ax.bar(x - w / 2, [tri[k] for k, _ in keys], w, label="全部猜「正常」", color=GREY)
    ax.bar(x + w / 2, [real[k] for k, _ in keys], w, label="真的有在學的模型", color=TEAL)
    for i, (k, _) in enumerate(keys):
        ax.text(i - w / 2, tri[k] + 0.02, f"{tri[k]:.2f}", ha="center", fontsize=11)
        ax.text(i + w / 2, real[k] + 0.02, f"{real[k]:.2f}", ha="center", fontsize=11)
    ax.set_xticks(x)
    ax.set_xticklabels([n for _, n in keys], fontsize=11)
    ax.set_ylim(0, 1.15)
    ax.set_ylabel("分數")
    ax.set_title("只看準確率，爛模型看起來比較好", fontsize=14)
    ax.legend(fontsize=11, frameon=False, loc="upper right")
    ax.annotate("準確率幾乎一樣", xy=(0, 0.985), xytext=(0.1, 1.07), fontsize=11.5, color=RED,
                arrowprops=dict(arrowstyle="->", color=RED, lw=1.3))
    ax.annotate("召回率差這麼多", xy=(1, real["recall"]), xytext=(1.25, 0.62), fontsize=11.5,
                color=RED, arrowprops=dict(arrowstyle="->", color=RED, lw=1.3))

    sizes = [m["n"] - m["n_anomaly"], m["n_anomaly"]]
    ax2.pie(sizes, labels=[f'正常 {sizes[0]}', f'異常 {sizes[1]}'],
            colors=["#dfe3ea", RED], autopct=lambda p: f"{p:.1f}%",
            textprops=dict(fontsize=12), startangle=90)
    ax2.set_title(f'資料長這樣：{m["n"]} 筆裡只有 {m["n_anomaly"]} 個異常', fontsize=14)
    fig.suptitle("圖 6-3　異常只有 2% 時，準確率 98.5% 等於什麼都沒做",
                 fontsize=15.5, fontweight="bold")
    fig.text(0.01, -0.04, f'模擬資料 {m["n"]} 筆（設定異常率 {m["anomaly_rate"]:.0%}，實際抽到 {m["n_anomaly"]} 個）。「全部猜正常」抓到 0 個異常，'
             f'門檻模型抓到 {real["tp"]} 個（代價是 {real["fp"]} 個誤報）。'
             "要看異常偵測做得好不好，看召回率與精確率，不要看準確率。",
             fontsize=10.5, color=MUTED)
    fig.tight_layout()
    save(fig, "fd6-3-imbalance")


# ── 示範 4：樣本數 ─────────────────────────────────────────────
def fd6_4_samplesize():
    s = D["sample_size"]
    rows = s["rows"]
    n = [r["n"] for r in rows]
    mean = [r["mean"] for r in rows]
    fig, ax = plt.subplots(figsize=(10.4, 5.6))
    ax.fill_between(n, [r["p5"] for r in rows], [r["p95"] for r in rows],
                    color=PURPLE, alpha=0.18, label="5–95% 區間（40 次重複）")
    ax.plot(n, mean, "o-", color=PURPLE, lw=2.6, ms=8, label="平均 R²")
    ax.set_xscale("log")
    plain_log(ax, "x")
    ax.set_xlabel("訓練樣本數（對數軸）")
    ax.set_ylabel("測試 R²")
    ax.set_ylim(0.3, 0.85)
    ax.set_title("圖 6-4　資料少的時候，分數本身就是隨機的")
    first, last = rows[0], rows[-1]
    ax.annotate(f'n={first["n"]}：{first["p5"]}–{first["p95"]}',
                xy=(first["n"], first["mean"]), xytext=(first["n"] * 1.15, 0.37),
                fontsize=12, color=RED, arrowprops=dict(arrowstyle="->", color=RED, lw=1.3))
    ax.annotate(f'n={last["n"]}：{last["p5"]}–{last["p95"]}',
                xy=(last["n"], last["mean"]), xytext=(last["n"] * 0.28, 0.80),
                fontsize=12, color=GREEN, arrowprops=dict(arrowstyle="->", color=GREEN, lw=1.3))
    ax.legend(fontsize=11.5, frameon=False, loc="lower right")
    fig.text(0.01, -0.03, "模擬資料：5 個特徵其中 3 個真的有用，每個樣本數重複 40 次。"
             "同一個模型、同一個任務，只是資料量不同——n=20 時抽到好運氣與壞運氣的差距，"
             "比很多論文宣稱的「模型改進」還大。", fontsize=10.5, color=MUTED)
    save(fig, "fd6-4-samplesize")


FIGS = {"fd6-1-extrapolation": fd6_1_extrapolation, "fd6-2-leakage": fd6_2_leakage,
        "fd6-3-imbalance": fd6_3_imbalance, "fd6-4-samplesize": fd6_4_samplesize}

if __name__ == "__main__":
    for k in (sys.argv[1:] or list(FIGS)):
        if k in FIGS:
            FIGS[k]()
