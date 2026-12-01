"""AI 教材的示意圖。執行：python lessons/ai-basics/figures/src/diagrams.py [圖名 ...]

坑（都在 CLAUDE.md 寫過）：svgkit 不會自動換行、不支援反引號、card() 的換行會切斷粗體、
card() 自己算高度所以畫布要留夠。
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "_tools"))
from svgkit import INK, MUTED, Svg, render, tint, wrap, _text_w  # noqa: E402
from tokens import C  # noqa: E402

OUT = Path(__file__).resolve().parent.parent
CODE = OUT.parent / "code"
L = json.loads((CODE / "landscape.json").read_text("utf-8"))
D = json.loads((CODE / "demos.json").read_text("utf-8"))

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


# ── 導讀 ──────────────────────────────────────────────────────
def fig0_1_roadmap():
    s = Svg(W, 700, "圖 0-1　這門教材怎麼走")
    sub(s, "前半講 AI 本身是什麼、為什麼會錯；後半講接到你的題目上。")
    bands = [
        (112, PURPLE, "分區一", "AI 是什麼", [
            "1　定義", "2　地圖", "3　怎麼學", "4　做什麼",
            "5　語言模型", "6　限制：資料", "7　限制：說不清"]),
        (344, TEAL, "分區二", "拿來做什麼", [
            "1　什麼時候不要用", "2　你的五條線", "3　文獻與查核",
            "4　量測與控制", "5　序列與模型", "6　還沒人做的"]),
    ]
    for y, color, tag, title, chaps in bands:
        s.box(40, y, 206, 168, tag, color=color, size=22, sub=title, sub_size=15)
        x = 272
        for i, ch in enumerate(chaps):
            cx = x + (i % 3) * 232
            cy = y + (i // 3) * 58
            s.box(cx, cy, 216, 48, ch, color=color, size=15, fill="#ffffff", weight=400)
        if y < 300:
            s.arrow([(143, y + 176), (143, y + 224)], color=MUTED, width=2.4)
    note(s, 40, 568, 920,
         "第 6 章的四個示範是真的跑出來的（程式在 code/demos.py，模擬資料），"
         "其餘的事實都附文獻，17 筆裡有 15 筆用 Crossref 核對過標題與年份。",
         color=GREY, icon="circle-alert")
    return s


# ── 1. 定義 ───────────────────────────────────────────────────
def fig1_1_definition():
    s = Svg(W, 760, "圖 1-1　把 OECD 的定義拆開來看")
    sub(s, "國際上最常被引用的定義。拆成五個零件之後，你會發現它刻意不談「智慧」。")
    boxes = [
        (BLUE, "輸入", "人給的資料、\n感測器讀數、\n別的系統的輸出"),
        (PURPLE, "推論", "從輸入推出\n「怎麼產生輸出」\n——這是核心動詞"),
        (TEAL, "輸出", "預測、內容、\n建議、決策"),
        (ORANGE, "影響", "影響實體環境\n或虛擬環境"),
    ]
    x = 40
    for color, title, body in boxes:
        s.box(x, 112, 206, 150, "", color=color, fill=tint(color, 0.96))
        s.text(x + 103, 146, title, size=20, weight=700, color=color, anchor="middle")
        for i, ln in enumerate(body.split("\n")):
            s.text(x + 103, 182 + i * 24, ln, size=14.5, anchor="middle")
        if x < 700:
            s.arrow([(x + 210, 187), (x + 244, 187)], color=MUTED, width=2.6)
        x += 246

    s.box(40, 286, 448, 118, "", color=GREY, fill=tint(GREY, 0.96))
    s.text(70, 318, "外加兩個形容詞", size=18, weight=700)
    s.text(70, 350, "・自主程度：有的要人按，有的自己跑", size=15)
    s.text(70, 378, "・適應性：有的部署後還會繼續變", size=15)

    s.box(512, 286, 448, 118, "", color=RED, fill=tint(RED, 0.96))
    s.icon("circle-x", 542, 308, 22, RED, 2.1)
    s.text(576, 326, "定義裡沒有的東西", size=18, weight=700, color=RED)
    s.text(542, 358, "沒有「理解」、沒有「意識」、沒有「智慧」。", size=15)
    s.text(542, 386, "它描述的是一個系統做什麼，不是它像不像人。", size=15)

    s.text(40, 452, "為什麼定義一直在改：AI 效應", size=20, weight=700, color=INK)
    steps = [("以前叫 AI", "下棋、OCR、語音辨識、推薦系統", GREY),
             ("做到了之後", "就變成「演算法」「自動化」", ORANGE),
             ("現在叫 AI", "生成式、能自己規劃步驟的代理", PURPLE)]
    x = 40
    for title, body, color in steps:
        s.box(x, 482, 278, 104, "", color=color, fill=tint(color, 0.96))
        s.text(x + 139, 516, title, size=17, weight=700, color=color, anchor="middle")
        for i, ln in enumerate(wrap(body, 14.5, 240)):
            s.text(x + 139, 546 + i * 22, ln, size=14.5, color=MUTED, anchor="middle")
        if x < 600:
            s.arrow([(x + 284, 534), (x + 316, 534)], color=MUTED, width=2.4)
        x += 322
    note(s, 40, 610, 920,
         "所以「這算不算 AI」這個問題通常沒有意義。有意義的問法是："
         "它用什麼資料學的？在什麼範圍內有效？錯的時候會怎麼錯？這門教材後面都在講這三件事。",
         color=PURPLE, icon="lightbulb")
    return s


# ── 2. 地圖 ───────────────────────────────────────────────────
def fig2_1_map():
    s = Svg(W, 800, "圖 2-1　AI、機器學習、深度學習、生成式，是包含關係不是並列")
    sub(s, "最常見的誤解是把它們當成四種不同的東西。")
    cx, cy = 400, 360
    for r, color in ((238, GREY), (176, BLUE), (116, TEAL)):
        s.raw(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{tint(color, 0.95)}" '
              f'stroke="{color}" stroke-width="2.5"/>')
    s.raw(f'<circle cx="{cx}" cy="{cy + 22}" r="74" fill="#ffffff" stroke="{PURPLE}" '
          f'stroke-width="2.5" stroke-dasharray="7 5"/>')
    s.text(cx, cy - 206, "人工智慧（AI）", size=18, weight=700, color=GREY, anchor="middle")
    s.text(cx, cy - 144, "機器學習（ML）", size=18, weight=700, color=BLUE, anchor="middle")
    s.text(cx, cy - 84, "深度學習（DL）", size=18, weight=700, color=TEAL, anchor="middle")
    s.text(cx, cy + 12, "生成式", size=20, weight=700, color=PURPLE, anchor="middle")
    s.text(cx, cy + 40, "語言模型、影像", size=13.5, color=PURPLE, anchor="middle")
    s.text(cx, cy + 62, "序列生成", size=13.5, color=PURPLE, anchor="middle")

    s.card(686, 150, 274, [
        "・規則引擎", "・線性規劃（FBA 就是）", "・搜尋與排程"],
        title="不學習也算 AI", color=GREY, icon="settings", size=14.5, lh=25,
        foot="它們不從資料學，但一樣在「從輸入推出輸出」")
    s.card(686, 400, 274, [
        "・資料少時常常贏過深度學習", "・線性迴歸、決策樹", "・看得懂、跑得快"],
        title="ML 裡不是深度的", color=BLUE, icon="chart-line", size=14.5, lh=25,
        foot="第 6 章的四個示範全部用這一類")

    s.text(40, 626, "三個常見的誤解", size=19, weight=700, color=RED)
    wrong = [
        ("「AI ＝ 聊天機器人」", "那只是生成式的一個介面"),
        ("「用了深度學習比較高級」", "資料少的時候，簡單模型常常更穩"),
        ("「FBA 不是 AI」", "它是最佳化，在最寬的定義裡算；重點是它不從資料學"),
    ]
    x = 40
    for t, b in wrong:
        s.box(x, 652, 296, 116, "", color=RED, fill=tint(RED, 0.96))
        for i, ln in enumerate(wrap(t, 15.5, 256)):
            s.text(x + 16, 682 + i * 22, ln, size=15.5, weight=700, color=RED)
        for i, ln in enumerate(wrap(b, 14, 256)):
            s.text(x + 16, 714 + i * 21, ln, size=14)
        x += 312
    return s


# ── 3. 怎麼學 ─────────────────────────────────────────────────
def fig3_1_learning():
    s = Svg(W, 1080, "圖 3-1　四種學法：差別在「有沒有答案可以對」")
    sub(s, "選哪一種不是品味問題，是你手上有什麼資料決定的。")
    colors = {"supervised": BLUE, "unsupervised": ORANGE,
              "self-supervised": PURPLE, "reinforcement": GREEN}
    icons = {"supervised": "check", "unsupervised": "layers",
             "self-supervised": "refresh-cw", "reinforcement": "target"}
    y = 104
    for e in L["by_learning"]:
        color = colors[e["en"]]
        items = [f'・**需要什麼**：{e["need"]}',
                 f'・**例子**：{e["example"]}',
                 f'・**限制**：{e["limit"]}']
        h = s.card(40, y, 920, items, title=f'{e["zh"]}（{e["en"]}）',
                   color=color, icon=icons[e["en"]], size=15, lh=26,
                   foot=f'你的題目：{e["yours"]}')
        y += h + 16
    note(s, 40, y + 4, 920,
         "順序不是難度，是「要多少標註」。監督式最直接但最貴（每一筆都要人給答案）；"
         "自監督把答案從資料本身造出來，所以才撐得起大型模型。",
         color=PURPLE, icon="lightbulb")
    return s


# ── 4. 做什麼 ─────────────────────────────────────────────────
def fig4_1_tasks():
    s = Svg(W, 720, "圖 4-1　六種任務，兩種性格")
    sub(s, "同一個模型家族可以做不同任務；但「判別」和「生成」錯起來的樣子完全不同。")
    x = 40
    for i, t in enumerate(L["by_task"]):
        cx = 40 + (i % 3) * 312
        cy = 112 + (i // 3) * 132
        color = [BLUE, TEAL, ORANGE, GREY, PURPLE, GREEN][i]
        s.box(cx, cy, 296, 116, "", color=color, fill=tint(color, 0.96))
        s.text(cx + 20, cy + 36, t["zh"], size=19, weight=700, color=color)
        s.text(cx + 20, cy + 64, f'輸出：{t["output"]}', size=14, color=MUTED)
        for j, ln in enumerate(wrap(t["example"], 14.5, 256)):
            s.text(cx + 20, cy + 92 + j * 21, ln, size=14.5)
    s.card(40, 396, 448, [
        "・錯了就是「猜錯類別」或「數字不準」",
        "・可以用測試集量出錯多少",
        "・錯誤通常看得出來（指標會掉）"],
        title="判別式：回答既有的問題", color=BLUE, icon="target", size=15, lh=26,
        foot="分類、迴歸、分群、降維")
    s.card(512, 396, 448, [
        "・錯了會產生一段**看起來完全合理**的內容",
        "・沒有標準答案可以自動比對",
        "・錯誤要靠外部查核才抓得到（第 7 章）"],
        title="生成式：產生新的內容", color=PURPLE, icon="sparkles", size=15, lh=26,
        foot="文字、程式、影像、序列")
    note(s, 40, 612, 920,
         "這個差別決定了驗收方式。判別式模型你問「測試集分數多少」；"
         "生成式模型你要問「誰來查、怎麼查、查不過會怎樣」。",
         color=RED, icon="triangle-alert")
    return s


# ── 5. 語言模型 ───────────────────────────────────────────────
def fig5_1_llm():
    s = Svg(W, 760, "圖 5-1　大型語言模型在做的事，比想像中單純")
    sub(s, "它不是查資料庫，也不是推理引擎。它在算「下一個字最可能是什麼」。")
    steps = [
        (BLUE, "type", "① 切成 token", "文字被切成數千到數萬種\n符號中的一串"),
        (TEAL, "network", "② 算出機率分布", "對每一個可能的下一個\ntoken 給一個機率"),
        (ORANGE, "zap", "③ 抽一個出來", "不是取最高分，\n通常帶一點隨機"),
        (PURPLE, "refresh-cw", "④ 接回去再算", "把剛抽到的接在後面，\n重複整個過程"),
    ]
    x = 40
    for color, ic, title, body in steps:
        s.box(x, 112, 218, 166, "", color=color, fill=tint(color, 0.96))
        s.icon(ic, x + 22, 132, 24, color, 2.1)
        s.text(x + 56, 150, title, size=17, weight=700, color=color)
        for i, ln in enumerate(body.split("\n")):
            s.text(x + 22, 192 + i * 24, ln, size=14.5)
        if x < 700:
            s.arrow([(x + 222, 146), (x + 252, 146)], color=MUTED, width=2.4)
        x += 246

    s.text(40, 324, "這個機制直接導致三件事", size=20, weight=700, color=INK)
    outs = [
        (RED, "circle-x", "會編造", "沒有一個步驟在查「這是不是真的」。"
                                   "編造出來的句子和正確的句子，在模型內部長得一樣。"),
        (ORANGE, "circle-help", "不知道自己不知道", "它給的是機率，不是信心。"
                                                    "語氣肯定和內容正確沒有關係。"),
        (BLUE, "refresh-cw", "同一個問題答案會變", "第 ③ 步帶隨機。"
                                                   "所以同一題問兩次可能不一樣，這是設計，不是壞掉。"),
    ]
    y = 356
    for color, ic, title, body in outs:
        lines = wrap(body, 15, 700)
        h = 42 + len(lines) * 26
        s.box(40, y, 920, h, "", color=color, fill=tint(color, 0.96))
        s.icon(ic, 68, y + 18, 22, color, 2.1)
        s.text(102, y + 34, title, size=17.5, weight=700, color=color)
        for i, ln in enumerate(lines):
            s.text(102, y + 62 + i * 26, ln, size=15)
        y += h + 14
    note(s, 40, y + 4, 920,
         "Nature 2024 有一套方法（語意熵）可以偵測其中一類編造——問很多次、看答案的「意思」"
         "散不散。作者自己也說：這只是錯誤的一種。所以查核機制不能省。",
         color=PURPLE, icon="book-open")
    return s


# ── 7. 限制全景 ───────────────────────────────────────────────
def fig7_1_limits():
    s = Svg(W, 952, "圖 7-1　限制有三層，混在一起談就會吵架")
    sub(s, "有些限制換個做法就能解，有些是這類方法本身的性質。")
    layers = [
        (BLUE, "可以靠做法解決", ["data", "leak", "metric"],
         "這三個是工程問題：多收資料、驗證方法改對、指標換掉。"),
        (ORANGE, "可以緩解，不能消除", ["explain", "halluc"],
         "可以加查核、加不確定度估計，但不會變成零。"),
        (RED, "這類方法的性質", ["eval", "drift"],
         "只要還是「從資料學統計關係」，這兩件事就一直在。"),
    ]
    limits = {x["key"]: x for x in L["limits"]}
    y = 104
    for color, title, keys, tail in layers:
        s.text(40, y + 22, title, size=19, weight=700, color=color)
        yy = y + 36
        for k in keys:
            e = limits[k]
            body = wrap(e["what"], 15, 590)
            h = 40 + len(body) * 25
            s.box(40, yy, 920, h, "", color=color, fill=tint(color, 0.96))
            s.text(70, yy + 30, e["zh"], size=16.5, weight=700, color=color)
            tag = {"computed": "本課算的", "verified": "文獻（已核對）",
                   "secondary": "轉述", "inference": "推論"}[e["conf"]]
            s.chip(70 + _text_w(e["zh"], 16.5) + 14, yy + 16, tag, color, size=12)
            for i, ln in enumerate(body):
                s.text(330, yy + 30 + i * 25, ln, size=15)
            yy += h + 10
        s.text(70, yy + 10, tail, size=14.5, color=MUTED)
        y = yy + 32
    note(s, 40, y, 920,
         "吵架通常發生在把第三層當成第一層：有人說「再多一點資料就好了」，"
         "但評估不可靠與會過時，不是資料量的問題。",
         color=PURPLE, icon="lightbulb")
    return s


# ── 分區二 1. 什麼時候不要用 ──────────────────────────────────
def figb1_1_whennot():
    s = Svg(W, 820, "圖 1-1　先問這四題，再決定要不要用 AI")
    sub(s, "最常見的浪費不是模型選錯，是問題一開始就不該用模型解。")
    qs = [
        (BLUE, "① 這件事有「正確答案」可以對嗎？",
         [("有，而且資料裡有", "可以做監督式", GREEN),
          ("有，但要人一筆筆標", "先算標註成本", ORANGE),
          ("沒有共識的答案", "不要用模型決定", RED)]),
        (TEAL, "② 你有多少筆資料？",
         [("幾千筆以上", "照一般流程做", GREEN),
          ("幾十到幾百", "用簡單模型，報告不確定度", ORANGE),
          ("十幾筆", "做實驗設計，不要做模型", RED)]),
        (PURPLE, "③ 用的時候會不會超出訓練範圍？",
         [("不會", "可以用", GREEN),
          ("偶爾會", "加範圍檢查，超出就拒答", ORANGE),
          ("本來就是要外推", "改用機理模型", RED)]),
        (ORANGE, "④ 錯了的代價是什麼？",
         [("重做一次實驗", "可以接受", GREEN),
          ("浪費一季", "要有人覆核", ORANGE),
          ("安全或法規", "AI 只能當輔助，不能當決定", RED)]),
    ]
    y = 104
    for color, title, opts in qs:
        s.text(40, y + 22, title, size=18, weight=700, color=color)
        x = 40
        for lab, action, c in opts:
            s.box(x, y + 38, 296, 96, "", color=c, fill="#ffffff")
            for i, ln in enumerate(wrap(lab, 15.5, 256)):
                s.text(x + 148, y + 66 + i * 21, ln, size=15.5, weight=700,
                       color=c, anchor="middle")
            for i, ln in enumerate(wrap(action, 14, 256)):
                s.text(x + 148, y + 110 + i * 20, ln, size=14, color=MUTED, anchor="middle")
            x += 312
        y += 160
    note(s, 40, y + 4, 920,
         "這張表是我們依前面七章整理出來的判斷順序，不是哪一篇文獻的建議。"
         "四題裡只要有一題落在紅色，先處理那一題，不要先挑模型。",
         color=PURPLE, icon="circle-alert")
    return s


# ── 分區二 2. 你的研究線 ─────────────────────────────────────
def figb2_1_yourlines():
    s = Svg(W, 1300, "圖 2-1　你的五條研究線，各自配哪一種 AI")
    sub(s, "左邊是你已經在做的，右邊是下一步，底下那一行是會踩到的坑。")
    colors = [TEAL, BLUE, GREEN, PURPLE, ORANGE]
    icons = ["file-text", "gauge", "leaf", "dna", "book-open"]
    y = 104
    for e, color, ic in zip(L["your_lines"], colors, icons):
        items = [f'・**用哪一種**：{e["ai"]}',
                 f'・**已經在做**：{e["doing"]}',
                 f'・**下一步**：{e["next"]}']
        h = s.card(40, y, 920, items, title=e["line"], color=color, icon=ic,
                   size=15, lh=26, foot=f'要小心：{e["caution"]}')
        y += h + 16
    note(s, 40, y + 4, 920,
         "五條線用到的 AI 其實只有三種：監督式（沼氣、氨氮）、自監督（序列模型）、"
         "生成式（文獻與教材）。不用每一種都學，先學會你用得到的那一種。",
         color=PURPLE, icon="lightbulb")
    return s


# ── 分區二 3. 查證的兩個案例 ─────────────────────────────────
def figb3_1_verify():
    s = Svg(W, 896, "圖 3-1　兩個真的發生過的例子：AI 說的話要怎麼查")
    sub(s, "一個是這個 repo 自己犯的，一個是發表在 Nature 上的。")
    s.box(40, 108, 920, 268, "", color=RED, fill=tint(RED, 0.96))
    s.icon("circle-x", 70, 130, 24, RED, 2.1)
    s.text(110, 148, "案例一：這份教材自己把數字掛到錯的文獻上", size=19, weight=700, color=RED)
    rows = [
        ("發生什麼", "水生植物教材寫「粉綠狐尾藻的植物吸收佔 17.9–42.2%」，排版上看起來出自 2017 年那篇"),
        ("怎麼發現", "拿到該篇全文（57,360 字）之後搜尋：沒有 17.9、沒有 42.2，連 uptake 都沒出現過"),
        ("真相", "數字其實來自同團隊 2018 年另一篇，而且是 13.0–55.0%，不是 17.9–42.2%"),
        ("根本原因", "當時讀不到全文，只用搜尋結果的轉述——也就是標成 secondary 的那一級"),
    ]
    yy = 184
    for k, v in rows:
        s.text(70, yy, k, size=15, weight=700, color=RED)
        for i, ln in enumerate(wrap(v, 14.5, 740)):
            s.text(176, yy + i * 22, ln, size=14.5)
        yy += 22 * max(1, len(wrap(v, 14.5, 740))) + 14

    s.box(40, 396, 920, 268, "", color=ORANGE, fill=tint(ORANGE, 0.96))
    s.icon("triangle-alert", 70, 418, 24, ORANGE, 2.1)
    s.text(110, 436, "案例二：自動化實驗室宣稱合成了 41 種新材料", size=19, weight=700, color=ORANGE)
    rows2 = [
        ("2023", "Nature 論文：自動化實驗室 17 天內合成 41 種「新」材料"),
        ("2024", "外部化學家重新分析繞射資料，認為多數是已知物質或已知相的有序版本"),
        ("2026", "Nature 刊出作者更正：改成「對預測平台而言是新的」，重新分析確認 36 項"),
        ("學到什麼", "自動化沒有讓結論自動正確。會動的機器仍然需要外部同行重新看一次資料"),
    ]
    yy = 472
    for k, v in rows2:
        s.text(70, yy, k, size=15, weight=700, color=ORANGE)
        for i, ln in enumerate(wrap(v, 14.5, 740)):
            s.text(176, yy + i * 22, ln, size=14.5)
        yy += 22 * max(1, len(wrap(v, 14.5, 740))) + 14

    s.card(40, 684, 920, [
        "・**可查證的宣稱要給得出來源**，而且來源要能打開（DOI 比網址可靠）",
        "・**數字要回到原文確認**，不要停在摘要或轉述",
        "・**查核要自動化**：這個 repo 的 CI 會逐筆到 Crossref 核對標題與年份",
        "・**查不到就標記等級**，不要假裝查過"],
        title="所以流程裡要有這四件事", color=GREEN, icon="list-checks", size=15, lh=26)
    return s


# ── 分區二 5. 生物序列模型 ───────────────────────────────────
def figb5_1_bio():
    s = Svg(W, 820, "圖 5-1　生物上的 AI：分兩大類，能做的事差很多")
    sub(s, "一類預測「長什麼樣」，一類預測「這段序列合不合理」。")
    s.card(40, 108, 448, [
        "・AlphaFold 2（2021）：從序列預測蛋白質結構",
        "・AlphaFold 3（2024）：連交互作用一起預測",
        "・輸入是序列，輸出是座標"],
        title="結構預測", color=BLUE, icon="atom", size=15, lh=26,
        foot="能回答：這個蛋白長什麼樣、可能和什麼結合")
    s.card(512, 108, 448, [
        "・ESM 系列：蛋白質序列的語言模型",
        "・Evo 2（2026）：DNA 的語言模型，跨所有生命域",
        "・輸入是序列，輸出是「這段有多意外」或新序列"],
        title="序列語言模型", color=PURPLE, icon="dna", size=15, lh=26,
        foot="能回答：這個突變正不正常、這段像不像啟動子")

    s.text(40, 340, "對你的題目可能有用的地方", size=19, weight=700, color=TEAL)
    uses = [
        ("啟動子身分未知", "序列模型可以給「像不像啟動子」的分數，縮小候選範圍"),
        ("12 個 AFS 拷貝", "結構預測可以看截斷的那一個拷貝還有沒有功能"),
        ("代謝模型補洞", "機器學習可以協助補反應、估參數（有 2024 年的回顧）"),
    ]
    y = 370
    for t, b in uses:
        s.box(40, y, 920, 64, "", color=TEAL, fill=tint(TEAL, 0.96))
        s.text(70, y + 38, t, size=16, weight=700, color=TEAL)
        s.text(330, y + 38, b, size=15)
        y += 74

    s.box(40, y + 8, 920, 152, "", color=RED, fill=tint(RED, 0.96))
    s.icon("circle-x", 70, y + 30, 24, RED, 2.1)
    s.text(110, y + 48, "它們不能做的事", size=19, weight=700, color=RED)
    for i, ln in enumerate([
            "・不能告訴你這個突變在你的培養條件下會不會表現——那要做實驗",
            "・不能取代定序與比對；它給的是先驗，不是證據",
            "・訓練資料偏向已研究過的物種；紅酵母這類非模式生物的可信度要自己驗"]):
        s.text(110, y + 82 + i * 26, ln, size=15)
    return s


# ── 分區二 6. 還沒人做的 ─────────────────────────────────────
def figb6_1_undeveloped():
    s = Svg(W, 1250, "圖 6-1　可行但還沒看到有人做的六件事")
    sub(s, "整張圖都是推論：沒有任何一篇文獻說這些做得起來，是我們從前面各章推出來的。")
    colors = [TEAL, BLUE, PURPLE, GREEN, ORANGE, BROWN]
    icons = ["scan-search", "list-checks", "shield", "users", "database", "message-square"]
    y = 104
    for e, color, ic in zip(L["undeveloped"], colors, icons):
        items = [f'・**做什麼**：{e["what"]}',
                 f'・**為什麼值得**：{e["why"]}',
                 f'・**卡在哪**：{e["blocker"]}']
        h = s.card(40, y, 920, items, title=e["zh"], color=color, icon=ic, size=15, lh=26)
        y += h + 14
    note(s, 40, y + 4, 920,
         "六個裡面有四個的瓶頸不是 AI 技術，是資料治理、記錄習慣與介面設計。"
         "這是個反覆出現的型態：擋住你的通常不是模型不夠強。",
         color=PURPLE, icon="lightbulb")
    return s


FIGS = {
    "fig0-1-roadmap": fig0_1_roadmap,
    "fig1-1-definition": fig1_1_definition,
    "fig2-1-map": fig2_1_map,
    "fig3-1-learning": fig3_1_learning,
    "fig4-1-tasks": fig4_1_tasks,
    "fig5-1-llm": fig5_1_llm,
    "fig7-1-limits": fig7_1_limits,
    "figb1-1-whennot": figb1_1_whennot,
    "figb2-1-yourlines": figb2_1_yourlines,
    "figb3-1-verify": figb3_1_verify,
    "figb5-1-bio": figb5_1_bio,
    "figb6-1-undeveloped": figb6_1_undeveloped,
}

if __name__ == "__main__":
    want = sys.argv[1:] or list(FIGS)
    render({k: FIGS[k]() for k in want if k in FIGS}, OUT)
