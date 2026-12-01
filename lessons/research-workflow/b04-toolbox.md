# 輔助工具：已經幫你寫好四個指令

## 4.1 這一章不是建議，是已經做好的東西

你問「有沒有建議開發的輔助工具」。答案是：**有四個值得做，而且已經寫好了。**

程式在 [`tools/litscan.py`](../../tools/litscan.py)，大約 400 行，只用 Python 標準庫 ＋ OpenAlex 的公開介面，**不需要申請金鑰、不需要付費**。

![已經幫你建好的四個指令](figures/figb4-1-toolbox.png)

## 4.2 `scan`：一個題目的全景

```bash
python tools/litscan.py scan "ammonia nitrogen removal constructed wetland"
```

實際輸出（2026-12-01）：

```
題目「ammonia nitrogen removal constructed wetland」：共 1092 篇，開放取用 31%
年度： 2019:56  2020:62  2021:70  2022:58  2023:49  2024:59  2025:61  2026:56

讀不完的算術：最近一個完整年度 61 篇，每篇 20 分鐘全部讀完要 20.3 小時（2.5 個工作天）。
  每週讀 3 小時一年讀得完 468 篇——這個題目小到你讀得完，可以考慮做系統性回顧。

主要期刊： Ecological Engineering(88)、Bioresource Technology(50)、
          Water Science & Technology(40)、...
主要主題： Constructed Wetlands for Wastewater Treatment(995)、
          Microbial Fuel Cells and Bioremediation(26)、...

歷來高被引：
    3316 次 | 2006 | 付費 | Removal of nutrients in various types of constructed wetlands
    1501 次 | 2010 | 付費 | Constructed Wetlands for Wastewater Treatment: Five Decades...
近 3 年高被引：
      77 次 | 2024 | 付費 | New insights into substrates shaped nutrients removal...
      34 次 | 2024 | OA   | Enhancing total nitrogen removal in constructed wetlands...
```

**三個設計決定值得說明：**

**① 它會幫你算「讀不完的算術」。** 這是第一分區第 1 章的核心——不算這個數字，你永遠不知道該全讀還是該挑。

**② 歷來高被引和近三年高被引分開列。** 因為老論文自然被引多（上面第一名是 2006 年、3,316 次）。**要知道「現在在做什麼」只能看近三年那一欄。**

**③ 每一筆都標了 OA 還是付費。** 上面那個題目的高被引幾乎全部是付費——**這直接告訴你這個題目的查核等級上限**（第一分區第 5 章）。

預設用標題與摘要檢索（精確）。`--loose` 改用全文檢索，雜訊會多很多。

## 4.3 `snowball`：從一篇種子滾雪球

```bash
python tools/litscan.py snowball 10.1016/j.biortech.2021.126433
```

輸入是 **DOI**（不是標題）。輸出三塊：往回（它引用誰）、往前（誰引用它）、**共被引**（引用它的文章還一起引用了誰）。

第一分區第 4 章整章在講怎麼用這個輸出，這裡不重複。重點複習一句：**共被引的排序和總被引的排序不一樣，而共被引才是這個子領域的必讀清單。**

## 4.4 `rising`：哪些子主題在變熱

```bash
python tools/litscan.py rising "green hydrogen production"
python tools/litscan.py rising "biogas" --window 3 --baseline 5 --as-of 2026
```

**一個實作上的坑值得講**，因為它是這支程式改過兩次的地方：

> **不能直接比總數。** 「最近 3 年」和「之前 5 年」的窗長不同，比總數會系統性地偏向長的那一邊。所以程式比的是**每年平均**（`recent_per_year` vs `before_per_year`）。
>
> **還有一個更隱性的問題**：OpenAlex 裡已經有標為 2027 年的紀錄（出版商提前登錄），這會讓「最近 3 年」的視窗變成 2025–2027，而 2027 幾乎沒有資料，整個比較就歪了。所以加了 `--as-of` 可以手動把哪一年當「今年」釘死。

**這個坑有一般性**：任何「最近 vs 之前」的比較，都要先確認兩邊的分母是什麼，以及資料的最後一段有沒有收完整。這和第一分區第 5 章的陷阱②（基準）是同一件事。

## 4.5 `corrections`：查有沒有被更正或撤稿

```bash
python tools/litscan.py corrections 10.1038/s41586-023-06734-w 10.1016/j.biortech.2018.03.017
```

實際輸出：

```
⚠ 有更正／撤稿疑慮 | 10.1038/s41586-023-06734-w | An autonomous laboratory for...
    → 2026 Author Correction: An autonomous laboratory for...  (10.1038/s41586-025-09992-y)
✓ 沒查到更正 | 10.1016/j.biortech.2018.03.017 | Nitrogen removal and recovery...

注意： 只查 OpenAlex 標題裡帶 correction／retraction／erratum 的條目，
      會漏掉沒有被這樣命名的更正。要確定請到出版社頁面看。
```

**一個比對上的坑**（也是改過的地方）：

> 第一版用「標題包含」來判斷是不是同一篇，結果把〈Deep-learning-based ghost imaging...〉比對成了〈Deep learning〉——因為後者的每個字都包含在前者裡。改成 **Jaccard 相似度 ≥ 0.7**（交集／聯集）就好了。
>
> 另外加了一個防護：**標題少於 3 個實詞的，直接回報「標題太短，沒辦法可靠比對」**，不要給一個不可信的答案。

這個習慣值得學：**工具不確定的時候要說不確定，不要給一個看起來像答案的東西。**

## 4.6 三個限制，用之前要知道

| 限制 | 意思 |
|---|---|
| **數字每天在變** | 同一個查詢不同天跑出來不一樣。要重現就**把結果存檔**（`--json` 就是為這個做的） |
| **主題分類是模型做的** | 會分錯。而且「佔比上升」不等於重要 |
| **`corrections` 會漏** | 只查標題帶 correction／retraction 的條目。沒這樣命名的更正查不到 |

第三個限制特別值得注意：**這支工具查到「沒有更正」，不代表真的沒有。** 要確定只能到出版社頁面看。所以程式每次都會把這句話印出來。

## 4.7 還值得做但還沒做的

以下是建議（`inference`），按性價比排序：

| 工具 | 做什麼 | 難度 |
|---|---|---|
| **目錄追蹤** | 訂閱 `scan` 給的那幾本主要期刊，每週抓新文章標題，只在命中你的關鍵字時通知 | 低 |
| **單位換算表** | 把第 1 章第 4 步的換算寫成程式（這個 repo 的 `tolerance.py` 就是一個例子） | 低，但要一個題目一個 |
| **數字 ↔ 全文比對** | 把章節裡的數字拿去原文搜，標出找不到的（這個 repo 的 `check_claims.py` 已經做了） | 中 |
| **OA 全文抓取** | 用 Unpaywall ／ Europe PMC 自動找合法的開放版本 | 中 |
| **引用網路圖** | 把滾雪球的結果畫成圖，看群落 | 中，但效益不確定 |

**前兩個最值得做**，因為它們是你每週都會用到的。最後一個看起來最酷，但實際用途有限——共被引的排序清單已經給了你一樣的資訊，而且更好讀。

## 4.8 這一章要帶走的

1. **四個指令已經可以用了**，不需要金鑰。
2. **`scan` 的「讀不完的算術」是整套流程的起點。**
3. **高被引要分「歷來」和「近三年」**，老論文自然被引多。
4. **任何「最近 vs 之前」的比較都要先看分母**，而且資料最後一段通常沒收完整。
5. **工具不確定的時候要說不確定。**
6. **三個限制**：數字每天變（要存檔）、分類會錯、更正查得不完整。

## 參考文獻

本章描述的工具是這個 repo 自己寫的（`computed`／`inference`），程式在 [`tools/litscan.py`](../../tools/litscan.py)。輸出範例是 2026-12-01 實際跑出來的。4.7 的建議清單是經驗判斷，不是文獻結論。

1. OpenAlex（本工具使用的公開介面）. https://openalex.org
2. Unpaywall（找論文的合法開放版本）. https://unpaywall.org
3. Europe PMC（開放取用全文，`/{PMCID}/fullTextXML` 直接給全文）. https://europepmc.org
