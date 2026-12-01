"""研究工作流教材的示意圖。執行：python lessons/research-workflow/figures/src/diagrams.py [圖名 ...]"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "_tools"))
from svgkit import INK, MUTED, Svg, render, tint, wrap, _text_w  # noqa: E402
from tokens import C  # noqa: E402

OUT = Path(__file__).resolve().parent.parent
CODE = OUT.parent / "code"
D = json.loads((CODE / "scans.json").read_text("utf-8"))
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


def steps_row(s, y, items, h=150, gap=28, arrow_y=None):
    """等寬的步驟列，箭頭畫在間隙中間。"""
    n = len(items)
    w = (920 - gap * (n - 1)) // n
    x = 40
    for i, (color, ic, title, body) in enumerate(items):
        s.box(x, y, w, h, "", color=color, fill=tint(color, 0.96))
        s.icon(ic, x + 18, y + 18, 22, color, 2.1)
        s.text(x + 48, y + 36, title, size=16.5, weight=700, color=color)
        for j, ln in enumerate(wrap(body, 14, w - 36)):
            s.text(x + 18, y + 72 + j * 22, ln, size=14)
        if i < n - 1:
            ay = arrow_y or (y + h // 2)
            s.arrow([(x + w + 4, ay), (x + w + gap - 4, ay)], color=MUTED, width=2.4)
        x += w + gap
    return y + h


# ── 導讀 ──────────────────────────────────────────────────────
def fig0_1_roadmap():
    s = Svg(W, 700, "圖 0-1　這門教材怎麼走")
    sub(s, "前半是「怎麼把文獻變成自己的」，後半是「怎麼找下一個題目」。")
    bands = [
        (112, BLUE, "分區一", "怎麼讀", [
            "1　先承認讀不完", "2　四種閱讀目的", "3　三層閱讀法",
            "4　滾雪球與共被引", "5　怎麼讀數字", "6　記錄系統"]),
        (320, ORANGE, "分區二", "怎麼找題目", [
            "1　明確題目的流程", "2　缺口從哪來", "3　掃描新技術",
            "4　工具箱", "5　值不值得追", "6　知識不倒退"]),
    ]
    for y, color, tag, title, chaps in bands:
        s.box(40, y, 206, 144, tag, color=color, size=22, sub=title, sub_size=15)
        x = 272
        for i, ch in enumerate(chaps):
            cx = x + (i % 3) * 232
            cy = y + (i // 3) * 62
            s.box(cx, cy, 216, 52, ch, color=color, size=15, fill="#ffffff", weight=400)
        if y < 300:
            s.arrow([(143, y + 152), (143, y + 200)], color=MUTED, width=2.4)
    note(s, 40, 544, 920,
         f'這門教材的數字是 {D["run_date"]} 用 OpenAlex 真的查出來的（程式在 code/scans.py，'
         "工具在 tools/litscan.py）。你重跑會得到不一樣的數字——文獻庫每天在長，這本身就是重點之一。",
         color=GREY, icon="circle-alert")
    return s


# ── 1 先承認讀不完 ────────────────────────────────────────────
def fig1_1_funnel():
    s = Svg(W, 760, "圖 1-3　把題目收斂到「讀得完」的粒度")
    sub(s, "同一個主題，問法不同，要讀的量差四到五個數量級。")
    sc = D["scans"]
    rows = [
        (RED, "整個領域", "machine learning", sc["ml"]["triage"]["papers_last_full_year"],
         "讀不完，也不該讀"),
        (ORANGE, "大主題", "renewable energy", sc["renewable"]["triage"]["papers_last_full_year"],
         "只能靠回顧文章"),
        (GREEN, "你的題目", "anaerobic digestion machine learning",
         sc["ad_ml"]["triage"]["papers_last_full_year"], "一年讀得完"),
        (TEAL, "更窄", "ammonia nitrogen removal constructed wetland",
         sc["cw_nh4"]["triage"]["papers_last_full_year"], "可以做系統性回顧"),
    ]
    y = 110
    width = [900, 620, 380, 300]
    for (color, tag, q, n, verdict), w in zip(rows, width):
        x = 40 + (920 - w) // 2
        s.box(x, y, w, 96, "", color=color, fill=tint(color, 0.95))
        s.text(x + 20, y + 34, tag, size=18, weight=700, color=color)
        avail = w - 40 - max(_text_w(f"{n:,} 篇／年", 19), _text_w(verdict, 14)) - 24
        qq = q
        while _text_w(qq, 14) > avail and len(qq) > 6:
            qq = qq[:-1]
        if qq != q:
            qq = qq.rstrip() + "…"
        s.text(x + 20, y + 62, qq, size=14, color=MUTED)
        s.text(x + w - 20, y + 40, f"{n:,} 篇／年", size=19, weight=700,
               color=color, anchor="end")
        s.text(x + w - 20, y + 66, verdict, size=14, color=INK, anchor="end")
        y += 112
    note(s, 40, y + 10, 920,
         "收斂的方法不是「少打幾個字」，是加上限制條件：加對象（哪種廢水）、加方法（哪種模型）、"
         "加尺度（實驗室還是實場）、加年份。每加一個，數量級就掉一階。",
         color=PURPLE, icon="lightbulb")
    s.box(40, y + 102, 920, 92, "", color=RED, fill=tint(RED, 0.96))
    s.icon("circle-x", 70, y + 128, 22, RED, 2.1)
    s.text(104, y + 146, "反過來也要小心：收斂過頭會漏掉旁邊的答案", size=17, weight=700, color=RED)
    s.text(104, y + 174, "所以第 4 章的滾雪球要做——從一篇往外走，比換關鍵字更容易找到鄰居。", size=15)
    return s


# ── 2 四種閱讀目的 ────────────────────────────────────────────
def fig2_1_purposes():
    s = Svg(W, 912, "圖 2-1　先決定你在讀什麼，再決定怎麼讀")
    sub(s, "同一篇論文，四種目的的讀法完全不同。混在一起就會又慢又沒收穫。")
    rows = [
        (BLUE, "scan-search", "建立地圖", "我剛進這個題目，要知道有哪些路線",
         "讀回顧文章與高被引；只看摘要與圖", "一週", "能畫出這個題目的分支圖"),
        (TEAL, "target", "找方法", "我要做某件事，想知道別人怎麼做的",
         "直接跳到方法與材料；看他們量什麼、怎麼驗證", "半天", "能照著做一次"),
        (ORANGE, "ruler", "找數字", "我要一個可以拿來算的參數",
         "搜圖表與表格；一定要回到原文確認單位與條件", "一小時", "數字 ＋ 條件 ＋ 出處都寫下來"),
        (PURPLE, "lightbulb", "找缺口", "我要想新題目",
         "專看討論與限制那一段；看他們說「未來工作」是什麼", "持續", "一張問題清單"),
    ]
    y = 104
    for color, ic, title, when, how, time, done in rows:
        s.box(40, y, 920, 164, "", color=color, fill=tint(color, 0.96))
        s.icon(ic, 70, y + 24, 24, color, 2.1)
        s.text(112, y + 42, title, size=19, weight=700, color=color)
        s.text(112, y + 72, f"什麼時候：{when}", size=15)
        s.text(112, y + 100, f"怎麼讀：{how}", size=15)
        s.text(112, y + 128, f"做完的標準：{done}", size=15, weight=700, color=color)
        s.pill(860, y + 40, f"大約 {time}", color, size=13)
        y += 176
    note(s, 40, y + 4, 920,
         "最常見的錯誤是用「找數字」的方式讀，卻期待「找缺口」的收穫——"
         "從頭讀到尾、每篇都仔細，結果讀了三個月還是說不出這個題目缺什麼。",
         color=RED, icon="triangle-alert")
    return s


# ── 3 三層閱讀法 ──────────────────────────────────────────────
def fig3_1_threelayer():
    s = Svg(W, 820, "圖 3-1　三層閱讀法：大部分論文停在第一層就夠了")
    sub(s, "把時間花在「決定要不要往下讀」，而不是平均分配給每一篇。")
    end = steps_row(s, 108, [
        (GREY, "scan-search", "第一層　3 分鐘", "標題、摘要、結論最後一段。問：這篇和我的問題有沒有關係"),
        (BLUE, "chart-line", "第二層　15 分鐘", "只看圖表。圖說通常就是結論。看得懂圖就知道值不值得讀方法"),
        (TEAL, "flask-conical", "第三層　1–3 小時", "方法與材料逐段讀，必要時重算他們的數字"),
    ], h=170)
    s.text(40, end + 46, "一百篇進來，大概長這樣", size=19, weight=700, color=INK)
    bars = [(GREY, "第一層就刷掉", 70), (BLUE, "看了圖表", 25), (TEAL, "真的讀方法", 5)]
    x = 40
    for color, lab, n in bars:
        w = int(920 * n / 100)
        s.box(x, end + 66, w, 72, "", color=color, fill=tint(color, 0.9))
        s.text(x + w // 2, end + 100, f"{n} 篇", size=19, weight=700, color=color, anchor="middle")
        s.text(x + w // 2, end + 126, lab, size=14, color=INK, anchor="middle")
        x += w
    note(s, 40, end + 158, 920,
         "這個比例是經驗法則（推論，不是文獻數字）。重點不在 70/25/5 這三個數字，"
         "而在「刷掉」是正常且必要的動作——不刷掉就沒有時間讀該讀的那五篇。",
         color=PURPLE, icon="lightbulb")
    s.box(40, end + 254, 920, 112, "", color=GREEN, fill=tint(GREEN, 0.96))
    s.icon("circle-check", 70, end + 278, 22, GREEN, 2.1)
    s.text(104, end + 296, "第二層的技巧：先看圖，再看圖說，最後才回頭看內文", size=17.5,
           weight=700, color=GREEN)
    s.text(104, end + 326, "圖表是作者花最多力氣壓縮資訊的地方。看不懂圖，通常代表不是你的題目；", size=15)
    s.text(104, end + 352, "看得懂但覺得怪，那個怪點往往就是你的切入點。", size=15)
    return s


# ── 4 滾雪球 ──────────────────────────────────────────────────
def fig4_2_snowball():
    s = Svg(W, 800, "圖 4-2　從一篇走到一片：三個方向")
    sub(s, "比換關鍵字有效，因為引用關係是人判斷過的，關鍵字不是。")
    sb = D["snowball"]["ad_ml_seed"]
    cx, cy = 500, 300
    s.box(cx - 150, cy - 46, 300, 92, "種子論文", color=INK, size=19,
          sub=f'引用 {sb["n_references"]} 篇｜被引 {sb["n_citers"]} 篇', sub_size=14)
    s.box(40, cy - 46, 300, 92, "往回：它引用誰", color=BLUE, size=17,
          sub="找到這個題目的經典", sub_size=13.5)
    s.box(660, cy - 46, 300, 92, "往前：誰引用它", color=TEAL, size=17,
          sub="找到最新進展與反駁", sub_size=13.5)
    s.arrow([(cx - 154, cy), (344, cy)], color=BLUE, width=2.6)
    s.arrow([(cx + 154, cy), (656, cy)], color=TEAL, width=2.6)
    s.box(330, cy + 150, 340, 104, "共被引：交集", color=ORANGE, size=18,
          sub="引用它的那些文章，還一起引用了誰", sub_size=13.5)
    s.arrow([(cx, cy + 50), (cx, cy + 146)], color=ORANGE, width=2.6)
    top = sb["co_cited_core"][0]
    s.text(500, cy + 290, f'這個子領域最常被一起引用的那一篇：{top["year"]} 年、被 {top["co_count"]} 篇共同引用',
           size=15, color=ORANGE, anchor="middle", weight=700)

    s.card(40, 636, 448, [
        "・往回走兩層就夠，再深會離題",
        "・被引次數高不等於重要，要看年份：老論文自然被引多",
        "・OA 的優先讀，付費的先放清單"],
        title="實務建議", color=GREEN, icon="circle-check", size=14.5, lh=25)
    s.card(512, 636, 448, [
        "・一次只滾一篇種子，不然清單會爆炸",
        "・種子要挑「近三年的回顧文章」最有效率",
        "・共被引清單通常 8–10 篇就足以覆蓋底本"],
        title="怎麼不被淹沒", color=ORANGE, icon="circle-alert", size=14.5, lh=25)
    return s


# ── 5 讀數字 ──────────────────────────────────────────────────
def fig5_1_numbers():
    s = Svg(W, 880, "圖 5-1　讀數字的五個陷阱（都是這個 repo 踩過的）")
    sub(s, "數字抄回來之前，先問這五題。每一題都有真實的教訓。")
    traps = [
        (RED, "circle-x", "① 這個數字真的在那篇裡嗎",
         "水生植物教材寫「植物吸收佔 17.9–42.2%」掛在某篇底下，抓到全文一搜：那篇完全沒有這兩個數字。"),
        (ORANGE, "ruler", "② 單位和基準是什麼",
         "氨氮的門檻寫 TAN 還是游離氨？佔比是佔「進流負荷」還是「總去除量」？差很多。"),
        (BLUE, "gauge", "③ 在什麼條件下量的",
         "布袋蓮最適條件下吸氮 2.161 g N/m²/d，換成沼液當氮源只剩 0.602——同一篇裡的兩個數字。"),
        (PURPLE, "chart-line", "④ 這是平均還是範圍",
         "人工濕地總氮去除 1.13 ± 2.01：標準差比平均還大，拿平均去設計會出事。"),
        (TEAL, "refresh-cw", "⑤ 有沒有被更正過",
         "自動化實驗室 2023 年宣稱 41 種新材料，2026 年的更正改成 36 項。"),
    ]
    y = 104
    for color, ic, title, body in traps:
        lines = wrap(body, 15, 700)
        h = 44 + len(lines) * 26
        s.box(40, y, 920, h, "", color=color, fill=tint(color, 0.96))
        s.icon(ic, 68, y + 18, 22, color, 2.1)
        s.text(104, y + 36, title, size=17, weight=700, color=color)
        for i, ln in enumerate(lines):
            s.text(104, y + 64 + i * 26, ln, size=15)
        y += h + 14
    note(s, 40, y + 4, 920,
         "把這五題變成抄數字時的固定欄位：數值、單位、基準、條件、出處、查核等級。"
         "少一欄，三個月後的你就得重查一次。",
         color=GREEN, icon="list-checks")
    return s


# ── 6 記錄系統 ────────────────────────────────────────────────
def fig6_1_notes():
    s = Svg(W, 880, "圖 6-1　筆記要能被三個月後的你找到")
    sub(s, "記錄的目的不是「記下來」，是「未來找得到而且信得過」。")
    s.text(40, 108, "一筆數字的最小欄位", size=19, weight=700, color=BLUE)
    cols = [("數值", "4.4"), ("單位", "g N/m²/d"), ("基準", "TKN 去除，不是總氮"),
            ("條件", "實場浮萍塘、豬糞廢水"), ("出處", "DOI"), ("等級", "全文核對過")]
    x = 40
    for i, (k, v) in enumerate(cols):
        cx = 40 + (i % 3) * 312
        cy = 134 + (i // 3) * 92
        s.box(cx, cy, 296, 76, "", color=BLUE, fill=tint(BLUE, 0.96))
        s.text(cx + 18, cy + 30, k, size=16, weight=700, color=BLUE)
        s.text(cx + 18, cy + 56, v, size=14.5, color=INK)
        x += 312
    s.text(40, 338, "三種一定要記、但大家都不記的東西", size=19, weight=700, color=ORANGE)
    musts = [
        (RED, "試過但沒用的", "「ERG9 調降沒有用」這種結論不會出現在任何文獻庫，"
                              "但它讓你不用再浪費一輪"),
        (ORANGE, "為什麼放棄", "當時的判斷理由。半年後條件變了，你要知道是不是該重做"),
        (PURPLE, "查到一半的線索", "沒查完的也要記，不然下次從零開始"),
    ]
    y = 368
    for color, title, body in musts:
        lines = wrap(body, 15, 680)
        h = 42 + len(lines) * 25
        s.box(40, y, 920, h, "", color=color, fill=tint(color, 0.96))
        s.text(70, y + 34, title, size=16.5, weight=700, color=color)
        for i, ln in enumerate(lines):
            s.text(250, y + 34 + i * 25, ln, size=15)
        y += h + 12
    s.card(40, y + 8, 920, [
        "・**檔案要能被 grep**：純文字、Markdown，不要只存在 PDF 註記或某個 app 裡",
        "・**一個題目一個檔**，不要一天一個檔——你是按題目找，不是按日期找",
        "・**數字和程式放在一起**：這個 repo 的做法是 code/ 算出 JSON，章節引用那份 JSON",
        "・**每一筆都標查核等級**，沒查過的要看得出來"],
        title="格式的四個原則", color=GREEN, icon="folder-open", size=15, lh=27)
    return s


# ── b1 明確題目的流程 ─────────────────────────────────────────
def figb1_1_defined():
    s = Svg(W, 900, "圖 1-1　已經有明確題目：七步")
    sub(s, "重點在第 1、2 步——那兩步省掉的話，後面全部要重做。")
    steps = [
        (BLUE, "target", "1　把題目寫成一句可以否證的話",
         "不是「研究水生植物處理氨氮」，是「在 pH 7.5、25 °C 下，青萍對總氨氮的半抑制濃度是多少」"),
        (BLUE, "scan-search", "2　掃一次文獻規模",
         "用 litscan scan。如果一年只有幾十篇，你讀得完——那就該全讀，並且考慮做系統性回顧"),
        (TEAL, "git-branch", "3　滾雪球找底本",
         "挑一篇近三年的回顧當種子，用 litscan snowball 拿到共被引核心 8–10 篇"),
        (TEAL, "ruler", "4　把別人的數字整理成同一個單位",
         "這一步最花時間，也最值得。水生植物教材就是這樣發現各篇的門檻其實不能比"),
        (ORANGE, "circle-help", "5　找出「沒有人回答過」的那一格",
         "通常是表格裡的空格：某個物種 × 某個條件 × 某個量測"),
        (ORANGE, "flask-conical", "6　設計最小的實驗去填那一格",
         "先問「要幾組才看得出差異」，而不是「我能做幾組」"),
        (GREEN, "list-checks", "7　把查核寫進流程",
         "數字從哪來、誰核對過、等級是什麼。寫報告時才不用回頭追"),
    ]
    y = 104
    for color, ic, title, body in steps:
        lines = wrap(body, 14.5, 530)
        h = 38 + len(lines) * 24
        s.box(40, y, 920, h, "", color=color, fill=tint(color, 0.96))
        s.icon(ic, 68, y + 14, 21, color, 2.1)
        s.text(102, y + 30, title, size=16.5, weight=700, color=color)
        for i, ln in enumerate(lines):
            s.text(410, y + 30 + i * 24, ln, size=14.5)
        y += h + 10
    note(s, 40, y + 4, 920,
         "第 4 步是分水嶺。整理單位的過程中，你會發現哪些文獻其實不能互相比較——"
         "那些「不能比」的地方，往往就是第 5 步要找的空格。",
         color=PURPLE, icon="lightbulb")
    return s


# ── b2 缺口從哪來 ─────────────────────────────────────────────
def figb2_1_gaps():
    s = Svg(W, 1000, "圖 2-1　題目的缺口來自六個地方")
    sub(s, "「想不出題目」通常不是創意問題，是沒有系統地去找這六個地方。")
    gaps = [
        (RED, "circle-alert", "矛盾", "兩篇講同一件事但結論相反。先確認是不是條件不同造成的——"
                                      "如果不是，那就是題目"),
        (ORANGE, "circle-x", "負結果", "你自己試過沒用的東西。它不會出現在文獻裡，所以沒有人幫你排除"),
        (BLUE, "table-2", "表格的空格", "把文獻整理成「物種 × 條件 × 量測」的表，空格就是題目"),
        (TEAL, "layers", "尺度跳躍", "實驗室做得通、實場沒人做；或反過來實場有經驗、沒人量機制"),
        (PURPLE, "git-merge", "跨域搬運", "A 領域的成熟方法搬到 B 領域。例如時序驗證方法搬到批次試驗"),
        (GREEN, "refresh-cw", "老結論的新條件", "十年前的結論在新材料／新法規／新價格下還成立嗎"),
    ]
    y = 104
    for i, (color, ic, title, body) in enumerate(gaps):
        cx = 40 + (i % 2) * 472
        cy = y + (i // 2) * 200
        lines = wrap(body, 14.5, 390)
        s.box(cx, cy, 448, 184, "", color=color, fill=tint(color, 0.96))
        s.icon(ic, cx + 20, cy + 20, 22, color, 2.1)
        s.text(cx + 54, cy + 38, title, size=18, weight=700, color=color)
        for j, ln in enumerate(lines):
            s.text(cx + 20, cy + 78 + j * 24, ln, size=14.5)
    s.card(40, y + 610, 920, [
        "・**矛盾**：rhto-GEM 建在 NP11、iRhto1108 建在 IFO 0880——同一個種、不同底盤，結論能不能互換？",
        "・**負結果**：843 個基因全部剔除過，沒有一個能讓產物變多。為什麼？那本身是題目",
        "・**空格**：台灣原生水生植物的氨氮耐受度曲線，目前是一整排空格",
        "・**跨域**：AI 教材第 6 章的四個驗證示範，可以整套搬到批次實驗的統計設計上"],
        title="從你現有的材料裡，馬上就有四個", color=PURPLE, icon="lightbulb", size=15, lh=27)
    return s


# ── b3 掃描新技術 ─────────────────────────────────────────────
def figb3_2_scan():
    s = Svg(W, 820, "圖 3-2　掃描新綠能技術：從訊號到可行")
    sub(s, "訊號很多，可行的很少。中間那三個過濾器決定你會不會浪費半年。")
    end = steps_row(s, 108, [
        (BLUE, "scan-search", "① 找訊號", "文獻佔比上升、專利、試驗場、政策與補貼、創投投向"),
        (ORANGE, "filter", "② 過濾", "成熟度、你的資源能不能碰、和你現有題目的距離"),
        (GREEN, "flask-conical", "③ 小規模驗證", "先做一個最小的試驗或計算，再決定要不要投入"),
    ], h=160)
    s.text(40, end + 46, "三個過濾器", size=19, weight=700, color=INK)
    filters = [
        (ORANGE, "成熟度", "還在實驗室 ／ 有中試 ／ 有商轉",
         "太早：你會變成在做基礎研究。太晚：空間已經被佔滿"),
        (TEAL, "你碰得到嗎", "需要的設備、菌株、資料、法規許可",
         "需要你沒有而且短期拿不到的東西，就先放進觀察清單"),
        (PURPLE, "距離", "和你現有的題目隔幾步",
         "隔一步最好：可以共用設備與資料。隔三步以上通常做不完"),
    ]
    y = end + 76
    for color, title, what, why in filters:
        s.box(40, y, 920, 92, "", color=color, fill=tint(color, 0.96))
        s.text(70, y + 36, title, size=17, weight=700, color=color)
        s.text(240, y + 36, what, size=15)
        s.text(240, y + 66, why, size=14, color=MUTED)
        y += 102
    note(s, 40, y + 6, 920,
         "文獻佔比上升是最容易取得的訊號（litscan rising 就在做），但它落後於真實進展——"
         "論文要寫、要審、要出版。專利與試驗場的訊號更早，但更難查。兩個都看。",
         color=GREY, icon="circle-alert")
    return s


# ── b4 工具箱 ─────────────────────────────────────────────────
def figb4_1_toolbox():
    s = Svg(W, 640, "圖 4-1　已經幫你建好的四個指令")
    sub(s, "都在 tools/litscan.py，用的是 OpenAlex 的公開介面，不需要金鑰。")
    cmds = [
        (BLUE, "scan-search", "scan", "一個題目的全景",
         "總量、年度成長、主要期刊、主題分布、OA 比例、高被引清單，"
         "外加「全部讀完要幾小時」的算術"),
        (TEAL, "git-branch", "snowball", "從一篇種子滾雪球",
         "往回（它引用誰）、往前（誰引用它）、共被引（引用它的文章還一起引用了誰）"),
        (ORANGE, "chart-line", "rising", "哪些子主題在變熱",
         "最近 N 年 vs 之前，比的是每年平均而不是總數（窗長不同不能直接比）"),
        (PURPLE, "shield", "corrections", "查有沒有被更正或撤稿",
         "拿你引用的 DOI 清單跑一次。標題太短的會明講「沒辦法可靠比對」"),
    ]
    y = 104
    for color, ic, cmd, what, detail in cmds:
        lines = wrap(detail, 14.5, 620)
        h = 48 + len(lines) * 24
        s.box(40, y, 920, h, "", color=color, fill=tint(color, 0.96))
        s.icon(ic, 68, y + 18, 22, color, 2.1)
        s.text(104, y + 36, cmd, size=19, weight=700, color=color)
        s.text(104 + _text_w(cmd, 19) + 16, y + 36, what, size=15.5, color=INK)
        for i, ln in enumerate(lines):
            s.text(320, y + 64 + i * 24, ln, size=14.5)
        y += h + 14
    s.box(40, y + 4, 920, 128, "", color=RED, fill=tint(RED, 0.96))
    s.icon("triangle-alert", 70, y + 28, 22, RED, 2.1)
    s.text(104, y + 46, "三個限制，用之前要知道", size=17.5, weight=700, color=RED)
    for i, ln in enumerate([
            "・OpenAlex 的數字每天在變，同一個查詢不同天跑出來不一樣——要重現就把結果存檔",
            "・主題分類是模型做的，會分錯；佔比上升也不等於重要",
            "・corrections 只查標題帶 correction／retraction 的條目，會漏掉沒這樣命名的"]):
        s.text(104, y + 76 + i * 24, ln, size=14.5)
    return s


# ── b5 值不值得追 ─────────────────────────────────────────────
def figb5_1_worthit():
    s = Svg(W, 880, "圖 5-1　一個新技術值不值得你追：六題")
    sub(s, "六題裡有兩題是紅的就先放進觀察清單，不要投入。")
    qs = [
        (BLUE, "物理上限在哪", "先算一次理論上限（質量平衡、熱力學、化學計量）。"
                               "如果宣稱的數字接近或超過上限，先確認是不是定義不同"),
        (TEAL, "誰在付錢", "有沒有補貼？補貼拿掉之後還活得下去嗎？綠能特別要問這題"),
        (ORANGE, "規模化會卡在哪", "實驗室到實場通常卡在：傳質、雜質、連續運轉的穩定度、"
                                   "以及人力"),
        (PURPLE, "你有什麼別人沒有的", "設備、菌株、場域、資料、法規關係。"
                                       "沒有任何一項的話，你是在和全世界比速度"),
        (GREEN, "最小驗證是什麼", "能不能用一週、一組實驗或一次計算，把最大的不確定性砍掉一半"),
        (RED, "失敗了你學到什麼", "如果做不出來，過程中累積的東西還有沒有用。"
                                  "沒有的話風險太集中"),
    ]
    y = 104
    for i, (color, title, body) in enumerate(qs):
        cx = 40 + (i % 2) * 472
        cy = y + (i // 2) * 196
        lines = wrap(body, 14.5, 392)
        s.box(cx, cy, 448, 180, "", color=color, fill=tint(color, 0.96))
        s.text(cx + 20, cy + 36, f"{i + 1}　{title}", size=17, weight=700, color=color)
        for j, ln in enumerate(lines):
            s.text(cx + 20, cy + 74 + j * 24, ln, size=14.5)
    note(s, 40, y + 598, 920,
         "第 1 題和第 5 題是最便宜的——兩個都只要紙筆或一個下午。"
         "先做這兩題，可以擋掉大部分不值得追的東西。",
         color=GREEN, icon="circle-check")
    return s


# ── b6 知識不倒退 ─────────────────────────────────────────────
def figb6_1_upkeep():
    s = Svg(W, 900, "圖 6-1　讓知識增加而不是倒退：四個機制")
    sub(s, "知識會倒退有三個原因：忘記、過時、以及記了錯的。三個都要有對策。")
    mech = [
        (BLUE, "refresh-cw", "① 固定的重查", "每季跑一次 litscan scan，看你的題目多了什麼；"
                                             "每半年跑一次 corrections"),
        (TEAL, "pencil", "② 輸出倒逼輸入", "每個月寫一份「我現在相信什麼、憑什麼」。"
                                           "寫不出憑什麼的，就是沒真的懂"),
        (ORANGE, "users", "③ 外部檢查", "找一個人（或一個會查核的流程）定期挑你的數字。"
                                        "這個 repo 的 CI 就是這個角色"),
        (PURPLE, "database", "④ 可搜尋的累積", "純文字、一題一檔、數字和程式放一起。"
                                               "三個月後找得到才算累積"),
    ]
    y = 104
    for color, ic, title, body in mech:
        lines = wrap(body, 15, 640)
        h = 44 + len(lines) * 25
        s.box(40, y, 920, h, "", color=color, fill=tint(color, 0.96))
        s.icon(ic, 68, y + 18, 22, color, 2.1)
        s.text(104, y + 36, title, size=17, weight=700, color=color)
        for i, ln in enumerate(lines):
            s.text(300, y + 36 + i * 25, ln, size=15)
        y += h + 14

    s.text(40, y + 30, "三個月的最小起步", size=19, weight=700, color=INK)
    plan = [("第 1 週", "跑一次 scan，把你三個題目的規模摸清楚"),
            ("第 2–3 週", "挑一篇種子滾雪球，把共被引核心 8–10 篇讀完（第一層就好）"),
            ("第 4 週", "把那些論文的數字整理成同一個單位的表——空格就是題目"),
            ("第 2 個月", "挑一個空格，設計最小的實驗或計算"),
            ("第 3 個月", "寫一份「我現在相信什麼」，拿去給人挑")]
    yy = y + 56
    for k, v in plan:
        s.box(40, yy, 920, 54, "", color=GREY, fill=tint(GREY, 0.97))
        s.text(70, yy + 34, k, size=15.5, weight=700, color=INK)
        s.text(210, yy + 34, v, size=15)
        yy += 62
    return s


FIGS = {
    "fig0-1-roadmap": fig0_1_roadmap,
    "fig1-3-funnel": fig1_1_funnel,
    "fig2-1-purposes": fig2_1_purposes,
    "fig3-1-threelayer": fig3_1_threelayer,
    "fig4-2-snowball": fig4_2_snowball,
    "fig5-1-numbers": fig5_1_numbers,
    "fig6-1-notes": fig6_1_notes,
    "figb1-1-defined": figb1_1_defined,
    "figb2-1-gaps": figb2_1_gaps,
    "figb3-2-scan": figb3_2_scan,
    "figb4-1-toolbox": figb4_1_toolbox,
    "figb5-1-worthit": figb5_1_worthit,
    "figb6-1-upkeep": figb6_1_upkeep,
}

if __name__ == "__main__":
    want = sys.argv[1:] or list(FIGS)
    render({k: FIGS[k]() for k in want if k in FIGS}, OUT)
