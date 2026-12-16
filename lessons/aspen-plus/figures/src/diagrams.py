"""Aspen Plus 教材的示意圖。執行：python lessons/aspen-plus/figures/src/diagrams.py [圖名 ...]"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "_tools"))
from svgkit import INK, MUTED, Svg, render, tint, wrap, _text_w  # noqa: E402
from tokens import C  # noqa: E402

OUT = Path(__file__).resolve().parent.parent
CODE = OUT.parent / "code"
D = json.loads((CODE / "equilibrium.json").read_text("utf-8"))
W = 1000
BLUE, ORANGE, TEAL, PURPLE, GREEN, RED, BROWN, GREY = (
    C["blue"], C["orange"], C["teal"], C["purple"], C["green"], C["red"], C["brown"], C["grey"])


def sub(s: Svg, text: str, y: int = 72):
    s.text(26, y, text, size=16, color=MUTED)


def note(s: Svg, x: int, y: int, w: int, text: str, color=GREY, icon=None, size=14.5):
    lines = wrap(text, size, w - (76 if icon else 48))
    h = 26 + len(lines) * 22
    s.box(x, y, w, h, "", color=color, fill=tint(color, 0.95))
    if icon:
        s.icon(icon, x + 20, y + 15, 22, color, 2.0)
    for i, ln in enumerate(lines):
        s.text(x + (56 if icon else 24), y + 32 + i * 22, ln, size=size, color=INK)
    return h


def mask(s: Svg, x, y, w, h):
    """白底遮罩：畫在線之後、字之前。"""
    s.raw(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="#ffffff"/>')


def side_label(s: Svg, cx, y, text, color=MUTED, size=13.5):
    """把標籤置中放在白底遮罩上。"""
    w = _text_w(text, size) + 12
    mask(s, cx - w / 2, y - size, w, size + 8)
    s.text(cx, y, text, size=size, color=color, anchor="middle")


# ── 1-1 生質氣化流程圖（第 1、4 章共用）────────────────────────
def fig1_1_flowsheet():
    s = Svg(W, 760, "圖 1-1　生質氣化在 Aspen Plus 裡的樣子")
    sub(s, "五個方塊是設備（各對應一個模組），實線是物流，虛線是熱流。")

    units = [
        (40, BLUE, "乾燥", "RStoic ＋ Flash2"),
        (226, BLUE, "熱裂解", "RYield"),
        (412, TEAL, "氣化", "RGibbs"),
        (598, ORANGE, "氣固分離", "SSplit／Cyclone"),
        (784, ORANGE, "冷卻清淨", "Heater ＋ Sep"),
    ]
    bw, bh, by = 176, 104, 196

    # 主線：先畫線，之後才畫方塊與字
    s.arrow([(14, by + bh // 2), (36, by + bh // 2)], color=INK, width=2.6)
    for x, *_ in units[:-1]:
        s.arrow([(x + bw + 2, by + bh // 2), (x + bw + 8, by + bh // 2)], color=INK, width=2.6)
    s.arrow([(784 + bw + 2, by + bh // 2), (966, by + bh // 2)], color=INK, width=2.6)

    # 進料與產品
    side_label(s, 72, by - 18, "木屑", INK, 15)
    side_label(s, 900, by - 18, "產品合成氣", INK, 15)

    # 向下的支流（灰分、水氣）與向上的進料（氣化劑）
    downs = [(128, "蒸出的水"), (686, "灰分、焦炭"), (872, "焦油、冷凝水")]
    for x, lab in downs:
        s.arrow([(x, by + bh + 2), (x, by + bh + 58)], color=MUTED, width=2.2)
        side_label(s, x, by + bh + 84, lab)
    s.arrow([(500, by - 76), (500, by - 6)], color=MUTED, width=2.2)
    side_label(s, 500, by - 86, "氣化劑：空氣或蒸汽")

    # 熱流：熱裂解吸的熱送到氣化器（走直角，繞在方塊下方）
    s.arrow([(314, by + bh + 2), (314, by + bh + 108), (500, by + bh + 108), (500, by + bh + 4)],
            color=RED, width=2.2, dash=True)
    side_label(s, 407, by + bh + 132, "熱流 Q：熱裂解吸的熱帶到氣化器", RED, 14)

    for x, color, name, mod in units:
        s.box(x, by, bw, bh, name, color=color, size=19, fill=tint(color, 0.95),
              sub=mod, sub_size=13.5)

    y = 470
    s.text(40, y, "三件事值得先知道", size=19, weight=700, color=INK)
    s.card(40, y + 20, 448, [
        "・真實的爐子裡這五件事**同時發生**，拆成五個方塊只是為了好算、好調",
        "・每個方塊只是一組方程式，不是某台特定廠牌的設備",
        "・虛線的熱流是 Aspen Plus 的機制之一：能量也能當成一條「流」接線"],
        title="為什麼要拆開", color=BLUE, icon="workflow", size=14.5, lh=25)
    s.card(512, y + 20, 448, [
        "・氣化那一格用 **RGibbs**：不用寫反應式，它自己找平衡組成",
        "・熱裂解那一格用 **RYield**：把木屑拆成元素，是算術技巧不是真反應",
        "・所以模型算得出組成與熱量，**算不出焦油**"],
        title="這張圖的靈魂在中間兩格", color=TEAL, icon="flask-conical", size=14.5, lh=25)
    return s


# ── 3-1 操作五步驟 ────────────────────────────────────────────
def fig3_1_steps():
    s = Svg(W, 900, "圖 3-1　操作五步驟，順序不能跳")
    sub(s, "Aspen Plus 左邊的導覽大致就是這個順序。前一步沒填好，後面會一直跳紅字。")

    steps = [
        (BLUE, "layers", "1　選成分", "列出會出現的物質。木屑這種沒有分子式的固體，"
                                      "要定義成非常規成分"),
        (PURPLE, "ruler", "2　選物性方法", "挑一套熱力學方法。高溫氣化常用 PR-BM "
                                           "（Peng–Robinson ＋ Boston–Mathias）"),
        (TEAL, "workflow", "3　畫流程圖", "從模組庫拖出方塊，用物流線連起來"),
        (ORANGE, "settings", "4　填條件", "進料流量與組成，每個設備的溫度、壓力、反應設定"),
        (GREEN, "play", "5　執行與分析", "按 Run 讓它收斂，看結果表，再做敏感度分析"),
    ]
    y = 108
    for color, ic, title, body in steps:
        lines = wrap(body, 15, 560)
        h = 40 + len(lines) * 25
        s.box(40, y, 920, h, "", color=color, fill=tint(color, 0.96))
        s.icon(ic, 68, y + 16, 22, color, 2.1)
        s.text(104, y + 34, title, size=17.5, weight=700, color=color)
        for i, ln in enumerate(lines):
            s.text(330, y + 34 + i * 25, ln, size=15)
        if color is not GREEN:
            s.arrow([(500, y + h + 2), (500, y + h + 20)], color=MUTED, width=2.2)
        y += h + 24

    note(s, 40, y + 6, 920,
         "第 1、2 步是最容易被跳過、代價也最大的兩步：成分少填一個、物性方法選錯，"
         "後面每一個數字都跟著錯，而且**不會報錯**——它會算出一個看起來很合理的答案。",
         color=RED, icon="triangle-alert")

    s.card(40, y + 116, 920, [
        "・**不收斂的時候先回到能跑的版本**，一次只加一個設備或一條循環",
        "・**有循環就會有撕裂流**：軟體先猜一個值，再一圈圈修正到前後一致",
        "・**單位和基準先講清楚**：乾基還是濕基、質量還是莫耳，這是數字對不上的頭號原因"],
        title="第 5 步卡住時", color=GREY, icon="list-checks", size=15, lh=27)
    return s


FIGS = {
    "fig1-1-flowsheet": fig1_1_flowsheet,
    "fig3-1-steps": fig3_1_steps,
}

if __name__ == "__main__":
    want = sys.argv[1:] or list(FIGS)
    render({k: FIGS[k]() for k in want}, OUT)
