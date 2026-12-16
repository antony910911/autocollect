# 專案說明（Claude Code 每次開啟自動載入）

這個 repo 有兩條主線：

1. **生質能週報**（`autocollect/`、`reports/`）：每週自動收集資料，產生每個事實都附來源的分析報告，上傳到 Folio。細節見 `README.md` 與 `ROUTINE.md`。
2. **圖解教材**（`lessons/`）：主題式教材，推送到 Folio 筆記本「Claude圖解教材」，一門教材一個分區、一章一頁。

使用者是中文使用者，**所有教材內容、圖表文字、commit 訊息都用繁體中文（臺灣用語）**。

## 教材的做法（最常用到的部分）

### 目錄與設定

```
lessons/<課程名>/
  course.yaml          # 放進哪本筆記本、哪個分區、頁面 id 前綴
  README.md            # 導讀（會成為分區的第一頁）
  01-xxx.md … NN-xxx.md
  figures/             # 圖（PNG）
    src/diagrams.py    # SVG 示意圖 → Chromium 轉 PNG
    src/charts.py      # matplotlib 圖
  code/                # 可執行的計算程式（圖和數字的來源）
```

`course.yaml` 用 `find_by_name: true` 依名稱找使用者自己建的筆記本，不要另外建新的。

**一門教材可以拆成多個 Folio 分區**，用 `sections:` 列出來，每個分區有自己的
`page_prefix`、`intro`（導讀檔名）與 `glob`（哪些章屬於它），章號各自從 1 開始。
`dna-to-culture` 就是這樣：`[0-9][0-9]-*.md` 是通用流程那 14 章，
`r0[1-9]-*.md` 是紅酵母案例那 7 章（1 換成酵母菌、2 基改菌株、3 定序案例、
4 完整流程、5 跑模型、6 核對模型、7 文獻精讀）。**章號＝檔名的數字，也＝ Folio 上的順序**——
`lessons.py` 會把 title 與 order 一起送上去，所以重排順序就是改檔名。**兩個分區共用同一份 `figures/` 與 `code/`**，
因為數字和圖是同一套程式產生的。酵母案例的圖檔名用 `figr`／`fdr` 開頭（`figr3-1-overview.png`）。

搬動章節之後，舊分區會留下孤兒頁；`lessons.py` 的 `prune_pages()` 會送刪除紀錄清掉。

每一頁的最上面會自動多一行「第幾章」標注（`chapter_label()`），寫成
「**第 3 章**（共 7 章）　<分區名稱>」，導讀頁寫「**導讀**」。**不要在 md 裡自己寫這一行**，
章號由分區內的順序算出來，分區名稱取自 `course.yaml`。

### 現有教材

| 資料夾 | 主題 | 分區 |
|---|---|---|
| `lessons/ammonia/` | 氨氮降解 | 氨氮降解基礎教材 |
| `lessons/aiot/` | 沼氣與廢水處理 AIoT 入門 | 沼氣與廢水處理 AIoT |
| `lessons/aiot-advanced/` | 沼氣 AIoT 進階建模 | 沼氣 AIoT 進階：建模實作 |
| `lessons/dna-to-culture/` | 從 DNA 到最適培養（14 章，通用流程） | 從 DNA 到最適培養：建模與視覺化 |
| 同上（`r0*.md`） | 紅酵母 α-farnesene（7 章，實際案例） | 紅酵母 α-farnesene：定序、模型與實驗 |
| `lessons/using-claude/` | 把 Claude 用好（11 章，觀念篇） | 把 Claude 用好：給研究者的實戰手冊 |
| 同上（`c*.md`） | Claude Code 操作手冊（11 章，操作篇） | Claude Code 操作手冊：從不會用到很順手 |
| `lessons/bmb171-phb/` | *B. thuringiensis* BMB171 的 PHB 代謝模型（8 章） | BMB171 PHB：從基因體到代謝模型 |
| `lessons/aquatic-plants/` | 水生植物與氨氮（6 章，原理與物種） | 水生植物與氨氮：原理與物種篩選 |
| 同上（`b0*.md`） | 濕地、浮島與實場案例（5 章） | 水生植物處理廢水：濕地、浮島與實場案例 |
| 同上（`c0*.md`） | 硝化槽＋植體槽與延伸應用（5 章） | 硝化槽＋植體槽：耦合設計與延伸應用 |
| `lessons/ai-basics/` | AI 是什麼：定義、類型、限制（7 章） | AI 是什麼：定義、類型與限制 |
| 同上（`b0*.md`） | 拿來做什麼：使用者的題目 × AI（6 章） | AI 拿來做什麼：你的題目 × 哪一種 AI |
| `lessons/research-workflow/` | 怎麼讀文獻（6 章，方法論） | 怎麼讀文獻：把資訊變成可以用的東西 |
| 同上（`b0*.md`） | 怎麼找題目與掃描新技術（6 章） | 怎麼找題目：從明確題目到掃描新技術 |
| `lessons/aspen-plus/` | Aspen Plus 製程模擬入門（8 章） | Aspen Plus 入門圖解 |

`lessons/using-claude/` 也是兩個分區共用一個資料夾：`[0-9][0-9]-*.md` 是觀念篇，
`c[0-9][0-9]-[a-z]*.md` 是 Claude Code 操作篇（圖檔名用 `fc` 開頭，程式在
`figures/src/cc_diagrams.py`）。操作篇的內容 2026-10 逐項查過 `code.claude.com/docs`，
**指令與功能變動很快，改之前要重查，不要憑印象**。第 10 章（和 Codex 接力）的 Codex 那一側
只查到第三方整理，章首已標明沒核對過 OpenAI 官方文件。

`lessons/aquatic-plants/` 是**一個資料夾三個分區**（`course.yaml` 的 `sections:` 列了三個，
glob 分別是 `0[1-9]-*.md`、`b0[1-9]-*.md`、`c0[1-9]-*.md`，導讀各自是 `README.md`、`b00-README.md`、`c00-README.md`）。
數字由 `code/` 的三支程式產生：`tolerance.py`（把各篇文獻的耐受門檻換算成游離氨、算安全曲線）、
`sizing.py`（單位面積去除速率、面積需求、收割佔比、硝化的氧氣與鹼度）、`literature.py`（物種表、案例表、文獻清單）。
**這門教材沒有一筆文獻核對過全文**（環境連不到期刊），所以每一筆都標了 `abstract`／`secondary`／`inference`，
章節裡也寫明了。最有教學價值的兩個結果：**同一份沼液酸化到 pH 6.5 後，總氨氮高 4 倍的那一組反而長得好，
因為游離氨低了 11.8 倍**；以及**魚菜共生的投餵率經驗法則換算成氮負荷（1.8–2.9 g N/m²/d），
和人工濕地實測的去除速率落在同一個區間**（這是推論，兩套文獻互相獨立）。

`lessons/ai-basics/` 是**一個資料夾兩個分區**（glob `0[1-9]-*.md` 與 `b0[1-9]-*.md`）。
它刻意不重複既有的三門課：AIoT 那兩門講「怎麼在沼氣廠做」，using-claude 講「怎麼操作工具」，
**這門講 AI 這個東西本身**——定義、分類、限制，以及接到使用者五條研究線上。

兩件這門課特有的事：
- **第一分區第 6 章的四個示範是真的跑出來的**（`code/demos.py`，模擬資料、固定種子）：
  外推（範圍內最準的 3 次多項式，外推誤差差 46 倍）、資料洩漏（隨機 K 折 R² 0.867 vs 依時間切
  0.733）、不平衡（全部猜正常 98.5% 準確率但召回率 0）、樣本數（n=20 時 R² 的 5–95% 區間
  0.443–0.730）。這四個是拿來擋「驗證做錯卻不會報錯」的。
- **第二分區第 3 章把水生植物那個掛錯文獻的錯寫成教材**，和 Nature 自動化實驗室 2023 宣稱
  41 種新材料、2024 被質疑、2026 更正為 36 項並列。兩個案例的型態一樣：缺的不是算力，
  是「有人回去看原始資料」。

**這門教材會過時**（寫於 2026-12），所以刻意選了定義、分類與限制這些變動慢的角度，
模型名稱與工具只在必要時提。改之前要重查。

`lessons/research-workflow/` 是**一個資料夾兩個分區**（glob `0[1-9]-*.md` 與 `b0[1-9]-*.md`），
主題是**方法論**：怎麼讀文獻、怎麼找題目。它刻意不講速讀技巧，講流程與判準，
而且**每一章的例子都從這個 repo 做前面那幾門教材的真實過程裡拿，包括失敗的部分**
（ERG9 那一輪、水生植物掛錯文獻那一筆、843 個基因都沒用）。

這門課特有的三件事：
- **數字是真的查出來的**（`code/scans.py`，2026-12-01 查 OpenAlex，結果存 `code/scans.json`）。
  最重要的一組：**使用者的三個題目一年各 138／61／58 篇（20–46 小時讀得完），
  而「機器學習」與「再生能源」整個領域是 311,604／71,116 篇（讀不完）——差四到五個數量級**。
  這是第一分區第 1 章的骨幹。
- **它產出了一支工具** `tools/litscan.py`（見後面同名的一節），章節裡直接教怎麼用。
- **大部分內容標 `inference`**，因為工作流不是文獻結論。只有三筆有 DOI 的方法論文
  （Keshav 2007 三次掠過、Wohlin 2014 滾雪球、PRISMA 2020）。

`lessons/aspen-plus/` 是**單一分區**（8 章），素材來自使用者提供的一份 Artifact 教材頁。
主題是製程模擬入門，用生質氣化當範例。

**這個環境沒有 Aspen Plus**（付費、Windows），所以第 5 章的敏感度趨勢**不是軟體輸出**——
`code/equilibrium.py` 自己把 RGibbs 的同一套物理寫出來（化學計量平衡：水煤氣轉化 ＋ 甲烷化，
加 C/H/O 元素平衡），純 numpy ＋ scipy。**它每次跑都會先驗自己的熱力學資料**：
水煤氣轉化的 ΔH°₂₉₈ 要算出 −41.16 kJ/mol（教科書 −41.2）、K＝1 的溫度要算出 1103.6 K
（教科書約 1100 K），對不上就 assert 失敗。基準點（800 °C、ER 0.25、空氣）算出乾氣熱值
**6.755 MJ/Nm³，落在綜述文獻說的空氣氣化 4–7 MJ/Nm³ 區間內**——模型和文獻對得上。

這門課有兩個值得留著的教學點：
- **溫度升高，我們的模型算出 H₂ 幾乎不動**（25.7→25.9%，每莫耳碳 0.683→0.691 mol），
  CO 卻從 26.5% 升到 32.0%。和一般說法「溫度升高 H₂ 增加」不一樣。
  原因寫在第 5 章：平衡模型看不到碳轉化率提升與焦油裂解，那兩個才是文獻那句話的來源。
  **章節裡標明這是推論，沒有做實驗驗證。**
- **原始素材把兩段文獻合併成「平衡模型高估 H₂、低估 CH₄」，抓全文後發現不對**：
  綜述講的通病是「低溫時 CH₄ 和 H₂ 都被高估」，高估 H₂ 低估 CH₄ 是某一個未校正模型的個案。
  第 6 章兩段都列出來並說明方向為什麼不同。

文獻只有一篇主要來源（Loweski Feliz et al. 2024，*Energies*，MDPI 開放取用）。
**它抓了全文**，所以引用它的每一句都是 `verified`。其餘三筆是官方產品頁、大學講義與教學頁，
不在 Crossref，只放網址不放 DOI。

`lessons/bmb171-phb/` 的素材是使用者上傳的 ChatGPT 對話整理（原檔留在該課的 `SOURCE.md`）。
**模型在這個環境重跑不了**（沒有 BMB171 基因體、沒有 CarveMe、沒有網路），所以 `code/checks.py`
做的是內部一致性查核：通量、產率、佔上限百分比、氮需求、代謝 C/N 互相綁死，抄錯就會對不起來。
查核結果全部一致，另外算出兩件原文沒算的事——**0.5973 g/g 比課本路徑的 0.4779 g/g 高 1.25 倍**
（模型走了不丟 CO₂ 的路，和紅酵母那邊的磷酸酮醇酶是同一回事），以及**真正的轉折點是 60% μmax，
不是原文寫的 55–60%**。

### 寫教材的規矩（重要）

- **數字要是真的算出來的**。圖和表裡的數值由 `code/` 的程式產生，結果存成 JSON，章節引用那份 JSON。不要憑印象寫數字。
- **誠實**。模擬資料要標明是模擬；推論要標明是推論（例如各課的「創新思路」章整章標示為推論）；模型失準、參數無法辨識、外推不可信這類負面結果要照實寫出來，那通常是最有價值的教學點。
- **參考文獻放每章最後**，格式 `1. 作者 (年). 標題. *期刊*, 卷, 頁. https://doi.org/...`。CI 會逐筆到 Crossref 核對標題與年份，**寫錯會讓 build 失敗**，所以不確定的文獻寧可不放 DOI（只放網址），也不要猜 DOI 或猜標題。
  - **找 DOI 的方法**：`api.crossref.org/works?query.bibliographic=<標題>` 做標題檢索。
    2026-11 用這招把原本沒有 DOI 的 82 筆相異文獻撈回 16 篇的 DOI。
    **注意 Crossref 會命中「supporting information」的 DOI（結尾 `.s001`）、期刊本身的 DOI、
    CABI 條目**——拿到之後要再打一次 `api.crossref.org/works/<DOI>` 確認標題與年份才能用。
  - **政府文件、研討會論文、技術報告、機構典藏、新聞本來就不在 Crossref**，查不到是正常的，
    不要硬塞一個 DOI 上去。
- **圖要檢查**。畫完一定要用 Read 看一次 PNG。常見問題：
  - 標籤重疊、文字超出方塊或畫布
  - 對數軸負號變成亂碼（用 `FuncFormatter` 自己格式化）
  - **`svgkit` 不會自動換行**。長句要自己按「實際寬度」斷行（用 `_w()` 量），
    不要按字數切——按字數會把 `R. toruloides` 切成 `R. t` ＋ `oruloides`。
  - `svgkit` 的 `_rich()` 支援行內 `**粗體**`、`*斜體*` 與 `\_` `\^` 轉義；
    要印出字面的星號或底線就用轉義。
  - **`svgkit` 不支援反引號**，`` `/clear` `` 會把反引號原樣印在圖上。圖裡不要用。
  - **`card()` 的自動換行會從 `**粗體**` 中間切斷**，切斷之後粗體失效，而且會多出一個空行
    （落單的 `**` 變成一個空的斜體 tspan）。每一項盡量一行講得完，或把粗體擺在句首。
  - **`card()` 會自己算高度**，所以畫布開太矮時卡片下半截會直接被切掉——
    文字可能還在畫布內，所以「文字出界」那條規則抓不到。
  - `s.icon()` 的名稱打錯會丟 `KeyError`，不會靜靜少畫一個圖示。
    要新圖示就把 Lucide 的 path 加進 `lessons/_tools/icons.py`。
  - 新章節用到字型子集沒有的字，圖上會變成 fallback 字體。
    重跑 `python lessons/_tools/make_font.py <node_modules 路徑>`
    （先 `npm install @fontsource/noto-sans-tc@5.2.5`，裝在 scratchpad 就好）。
- **版面要檢查**，兩支互補的檢查器推送前都要跑：
  - `python lessons/_tools/check_geometry.py`——一張圖**裡面**的幾何：
    A 文字跑出畫布、B 兩段文字重疊、C 文字被後畫的方塊蓋住、D 文字壓在線上沒有遮罩、
    **F 方塊或線條跑出畫布**、**G 版面標記沒生效**（字面的反引號、`**` 被換行切斷）。
    它會載入 `figures/src/` 底下**所有** `*diagrams*.py`，所以一門課有不只一支也查得到。
    **但它抓不到「兩個方塊互相壓到」**（卡片之間本來就會巢狀），那個還是要用 Read 看圖。
  - `python lessons/_tools/check_layout.py`——Folio **頁面上**文字區塊與圖片會不會疊。
  - `python lessons/_tools/check_claims.py`——**章節裡的數字是不是真的出現在它所引的那篇文獻裡**。
    這一支不是 CI 關卡（單位換算、四捨五入、自己算的數字都會被標成找不到），
    它的工作是把要人工覆核的句子挑出來。用法與第一次全面核實的結果寫在該檔開頭。
  連線的六條規則與反模式清單寫在 `.claude/skills/lesson-chapter/SKILL.md`，畫圖前先看一遍。
- **顏色、字級、間距都在 `lessons/_tools/tokens.py`**，不要在個別的 `diagrams.py` 裡寫色碼。
  改了 token 要重跑各課的 `figures/src/diagrams.py` 與 `charts.py`。
  同一份規則也發佈成 Artifact 設計系統：
  <https://claude.ai/artifact/XSqiVzSvp9eWRLLTvsDU9a>（私人，要分享才給得出去）。
  對白底的對比：`ink` `muted` `purple` `red` `blue` `brown` `grey` ≥4.5:1 可以當內文；
  `teal` `green` `orange` 只有 3:1 出頭，**只能當 19px 以上的粗體標題、線條與圖形**。

### 常用指令

```bash
# 預覽要上傳的頁面（不會真的上傳）
python -m autocollect lessons --dir lessons/<課程> --dry-run

# 跑測試
python -m pytest -q tests

# 產生圖
python lessons/<課程>/figures/src/diagrams.py [圖名 ...]
python lessons/<課程>/figures/src/charts.py
python lessons/<課程>/code/make_figures.py

# 版面檢查（推送前一定要跑）
python lessons/_tools/check_geometry.py            # 圖裡面的幾何
python lessons/_tools/check_layout.py              # Folio 頁面上會不會疊
python lessons/_tools/check_geometry.py lessons/<課程>
```

Folio 的上傳由 GitHub Actions（`.github/workflows/lessons.yml`）做，**本機沒有 `FOLIO_SYNC_TOKEN`**，所以推送到分支後要去確認 Actions 的兩個 job（核對 DOI、上傳到 Folio）都成功。

### 2026-11 的一次全面核實

用新開的 Crossref 與 Europe PMC 權限，把所有教材核實了一次。做法與結果：

| 層級 | 做法 | 結果 |
|---|---|---|
| DOI ↔ 標題／年份 | `check_refs.py`（CI 本來就在做） | **378 筆全過** |
| 沒有 DOI 的文獻 | Crossref 標題檢索（82 筆相異） | 撈回 **16 篇的 DOI**，其餘確認是非期刊來源 |
| 數字 ↔ 全文 | 抓 57 篇 OA 全文逐一比對 | 86 個數字全文確認、68 個摘要確認、**8 個覆核後確認無誤**、162 個因付費牆查不到 |

**抓到的唯一一個真錯**在水生植物教材（已修）：「植物吸收佔 17.9–42.2%」掛在 Sun et al. 2017 底下，
但那篇全文裡根本沒有這兩個數字，正確的是 Luo et al. 2018 的 13.0–55.0%。

**教訓**：`secondary` 等級（只看搜尋摘要轉述）的數字真的會錯。**能抓全文就抓**。

### 環境限制

- **對外網路是白名單制**（Default 環境，limited）。2026-11 已加入這些主機，所以現在可以：
  - **本機核對 DOI**：`api.crossref.org` → `python lessons/_tools/check_refs.py lessons/<課程>`
    推送前就能驗，不用等 CI。
  - **讀開放取用全文**：`www.ebi.ac.uk`（Europe PMC REST，`/{PMCID}/fullTextXML` 直接給全文）、
    `pmc.ncbi.nlm.nih.gov`、`eutils.ncbi.nlm.nih.gov`、`journals.plos.org`、`www.mdpi.com`、
    `www.frontiersin.org`、`www.biorxiv.org`。
  - **找論文與開放版本**：`api.openalex.org`、`api.unpaywall.org`、`doi.org`。
  - **仍然讀不到付費全文**（Elsevier、Wiley、Springer 的付費牆）。要讀的話三條路：
    使用者自己下載 PDF 丟進來、用出版社的 TDM API 金鑰（`request_credential`）、
    或接上使用者自己的電腦（Remote Control）走機構權限。
  - 還是不能下載 BiGG、Yeast8、rhto-GEM 等模型檔（那些主機沒開），也不能跑 BLAST。
  - **教材規矩不變**：沒核對過全文的數字要標 `secondary`。
    **而且已經證實會錯**——水生植物教材原本寫「粉綠狐尾藻的植物吸收佔 17.9–42.2%」，
    抓到全文之後發現那篇根本沒有這個數字，正確的是另一篇的 13.0–55.0%。
    **能抓全文的時候就抓**，不要停在搜尋摘要。
- **背景指令不要接 `| tail`**。`tail` 會把輸出整個緩衝住，工作跑了十分鐘你也看不到進度。
  用 `python -u` 直接輸出，或重導到檔案再讀。
- Chromium 在 `/opt/pw-browsers/chromium`，`svgkit.render()` 已處理。
- 中文字型用 `WenQuanYi Zen Hei`，matplotlib 要加 `DejaVu Sans` 當 fallback，否則上下標與負號會變方框。

## 使用者的實際研究題目

寫 `lessons/dna-to-culture/` 相關內容時，這些背景要納入考量：

- **菌株**：*Rhodotorula toruloides*（紅酵母，舊名 *Rhodosporidium toruloides*）**IFO 8766**。
  - 它是 **IFO 0559（交配型 A）× IFO 0880（交配型 a）的二倍體接合株**，也是這個種的模式菌株；其他編號：NBRC 8766、CBS 6016、DSM 4444。
  - 使用者用的參考基因體是 JGI MycoCosm 的 `Rhoto_IFO0880_4`。**兩個親本的基因體 JGI 都有**（IFO 0880 與 IFO 0559），可以分開兩套單倍型。
- **基改**：把**蘋果的 α-farnesene 合成酶（AFS）**以農桿菌隨機嵌入（ATMT）放進這株菌。

### 定序比對已經確定的事（紅酵母分區第 3 章，不用重跑）

- 兩份組裝 99.836% 的 31-mer 共有，是同一株菌。
- **標示為 `Rt_WT` 的那一份帶有轉殖陣列，標示為 `A13_4` 的完全沒有**（AFS 的 31-mer 存在比例 0.00%）。
  **已釐清：送定序時兩株標反了**（使用者確認，2026-10）。所以
  **檔名 `Rt_WT` ＝ 真正的基改株 A13_4，檔名 `A13_4` ＝ 真正的野生株**。
  構築沒有丟失，也沒有第二種可能。寫教材時可以直接說「基改株」，
  但**要同時提醒檔名是反的**，不然讀者對不起來。
- 構築 11,647 bp 環狀：T-DNA 5,447 bp（LB 125 → RB 5,597），骨架 6,050 bp。
- 染色體上是 Contig3 943,094–1,019,311 的 **76,217 bp 串聯陣列**：
  T-DNA 進去 11–12 份、骨架 2–3 份；**12 個 AFS 拷貝中 11 個與設計逐鹼基零差異**，
  拷貝 #3 斷在陣列接合點（CDS 第 1,587 bp ＝ 第 530 個密碼子）。
- 插入點在無插入株的 Contig4 942,770–942,830（兩側側翼只隔 60 bp，單一位點、無重排）。
- **調降 ERG9 不建議做**（紅酵母分區第 6 章，2026-10）。在加了 AFS 的 rhto-GEM 上，
  把生長速率固定住之後調降 ERG9，產物**一點都沒多**——它的實際通量只有 0.016 mmol/gDW/h，
  上限卻是 1000，本身就不是瓶頸。看起來有效的版本是沒有固定生長速率造成的假象。
  **任何「改 A 之後 B 變多」的比較，都要先把生長速率固定住。**
  範圍不只 ERG9：**843 個基因全部剔除一次，沒有一個能讓產物變多**（160 個是必需基因）。
  產物上限是被「碳總量」和「要長多少菌」決定的，不是被某條支線搶走的。
  使用者的菌裡鯊烯合成酶是 `g_00498`、法呢基轉移酶是 `g_00412`（基因 ID 對照做完了）。
- **兩個啟動子的身分未知**——不在宿主基因體裡，也不是 35S／nos／trpC。
  這件事卡住「限氮階段 AFS 還有沒有在表現」，進而卡住分階段培養的設計。
  要用 BLASTn（序列要先切掉前面 216 bp 的 pUC 載體殘跡）或不同 C/N 下的 RT-qPCR 解決。
- **這代表什麼**（已寫進第 15、16 章）：
  - 是**真核生物**，細菌的工具鏈（Prokka／Bakta、CheckM2、GTDB-Tk、CarveMe、gapseq）都不適用。
  - 是**產油酵母，不是釀酒酵母**：Crabtree 陰性、氮限制（高 C/N）觸發油脂累積、菌體紅色會干擾 OD600、可直接用木糖與乙酸。不要套用 *S. cerevisiae* 的經驗。
  - 代謝模型要用 **rhto-GEM**（Tiukova et al. 2019）或 **iRhto1108**（Dinh et al. 2019），不是 Yeast8。
    **注意：rhto-GEM 建在 NP11 上，不是 IFO 0880**（2026-10 查證，我先前寫錯過）。
    建在 IFO 0880 上的是 iRhto1108。所以用 rhto-GEM 一定要做基因 ID 對照，
    它的基因是 `RHTO_#####`（NP11 的 locus tag），不是使用者註解的 `g_#####`。
  - α-farnesene 是倍半萜，從 FPP 做；競爭者是油脂（搶乙醯輔酶 A）、ERG9／麥角固醇與類胡蘿蔔素（搶 FPP）。
  - 產物揮發，要用十二烷等有機相覆蓋收集，否則量到的產量嚴重低估。

## `tools/litscan.py`（研究工作流教材產出的工具）

用 OpenAlex 的公開介面掃文獻，只用標準庫，**不需要金鑰**。四個子指令：

```bash
python tools/litscan.py scan "anaerobic digestion machine learning"   # 一個題目的全景
python tools/litscan.py snowball 10.1016/j.biortech.2021.126433        # 滾雪球（輸入 DOI）
python tools/litscan.py rising "biogas" --as-of 2026                   # 哪些子主題在變熱
python tools/litscan.py corrections <DOI> [<DOI> ...]                  # 查更正／撤稿
```

`--json <檔名>` 可以存檔（**一定要存**，OpenAlex 的數字每天在變，不存就沒辦法比較）。

寫這支工具時踩過、已經修掉的三個坑，改它之前要知道：

- **`corrections` 不能用「標題包含」比對**。〈Deep learning〉的每個字都包含在
  〈Deep-learning-based ghost imaging〉裡面，所以會誤判。現在用 **Jaccard ≥ 0.7**，
  而且**標題少於 3 個實詞就直接回報「沒辦法可靠比對」**，不給不可信的答案。
- **`rising` 不能比總數**。「最近 3 年」和「之前 5 年」窗長不同，要比**每年平均**。
  而且 **OpenAlex 裡已經有標為 2027 年的紀錄**，會把視窗推歪——所以有 `--as-of`。
- **`scan` 的 triage 要處理小題目**。題目小到讀得完的時候，「佔你上限的百分比」會
  大於 100%（例如 767%），話要換個講法，不能照印。

`corrections` 的限制要記得講：**它只查 OpenAlex 標題裡帶 correction／retraction／erratum
的條目，查不到不代表沒有更正。** 程式每次都會把這句印出來，不要拿掉。

## 這個 repo 的技能（`.claude/skills/`）

| 技能 | 什麼時候會用到 |
|---|---|
| `lesson-chapter` | 新增或修改一章教材、加一張圖 |
| `cite-check` | 加參考文獻、查證數字出處（CI 會核對 DOI） |
| `genome-compare` | 比對兩份基因體組裝、把構築對回定序結果 |

技能的完整內容在各自的 `SKILL.md`。下面「序列分析的規矩」是 `genome-compare` 的摘要，
放在這裡是因為它值得每次都看到。

## 序列分析的規矩（都是實際踩過的坑）

- **取序列一定要記錄股向**。探針命中負股時要取反向互補再轉譯。忘記這件事會產生
  一整份「看起來很合理」的假突變清單（我們第一輪就這樣，每個拷貝都「有 313–383 bp 突變」）。
- **GC 不能當外來 DNA 的唯一判準**。密碼子最佳化過的基因 GC 會和宿主一樣高
  （這個案子：宿主 61.3%、插入的 AFS 63.3%）。要用「連續新增區段 ＋ 完整 ORF ＋ 保守模體」三者並用。
- **模體掃描一定要和背景比**。模體只有 5–6 bp，隨機序列本來就會出現。
  沒有背景分布就沒有意義（`code/promoter_scan.py` 會自動抽 2,000 段宿主序列當背景）。
- **送資料庫比對前先切掉載體殘跡**。帶著 pUC／M13 去 BLAST 只會命中一堆選殖載體。
- **串聯重複用一般比對軟體會在單元之間跳動**。要用「構築上唯一的 k-mer」當錨點逐鹼基追蹤
  （`genome_tools.py construct`），接合點才定得準。

## Git

- 開發分支：`claude/ammonia-nitrogen-degradation-a0nidi`（不要推到其他分支）。
- commit 訊息用繁體中文，第一行簡述、空行後列重點。
- 除非使用者明確要求，**不要開 pull request**。
