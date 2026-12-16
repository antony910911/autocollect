# Aspen Plus 入門圖解

這門教材用八章回答一件事：**Aspen Plus 是什麼、怎麼用、什麼時候不能信它。**

| 章 | 講什麼 |
|---|---|
| 1 | 它是什麼：工廠的飛行模擬器，以及它能回答哪些問題 |
| 2 | 五個核心概念，用廚房來想 |
| 3 | 操作五步驟，順序不能跳 |
| 4 | 範例：把木屑變成合成氣 |
| 5 | 敏感度分析：一次只改一個變數 |
| 6 | 它的限制與新手常見坑 |
| 7 | 術語小辭典（中英對照） |
| 8 | 參考來源 |

![生質氣化在 Aspen Plus 裡的樣子](figures/fig1-1-flowsheet.png)

## 給誰看

沒有用過製程模擬軟體、但要看懂別人的模擬結果，或正在考慮要不要自己學的人。**不需要化工背景**——第 2 章用廚房來解釋五個核心概念。

## 這門教材的數字從哪來

這件事要先講清楚，因為它影響你怎麼讀第 5 章：

> **這個環境沒有 Aspen Plus。** 它是付費授權軟體，裝在 Windows 上，這個容器裡沒有，也不可能有。

所以第 5 章的趨勢圖**不是 Aspen Plus 的輸出**。我們改成自己把同一套物理寫出來：一支 200 行的 Python（[`code/equilibrium.py`](code/equilibrium.py)），用化學平衡加元素平衡算合成氣組成——**和 RGibbs 做的是同一件事、同一套假設**。

這樣做有兩個好處：

1. **數字是真的算出來的**，而且你可以重跑、可以改參數。
2. **它自己會驗證熱力學資料有沒有抄錯**：水煤氣轉化反應在 298 K 的 ΔH° 算出 **−41.16 kJ/mol**（教科書值約 −41.2），平衡常數 K ＝ 1 的溫度算出 **1103.6 K**（教科書值約 1100 K）。兩個定錨點都對得上，才表示底下的熱力學資料沒問題。

**而且它和文獻對得上**：基準點（800 °C、當量比 0.25、空氣）算出乾氣低位熱值 **6.755 MJ/Nm³**，落在綜述文獻說的空氣氣化 4–7 MJ/Nm³ 區間內 [1]。

重跑：

```bash
python lessons/aspen-plus/code/equilibrium.py        # 算數字，寫出 equilibrium.json
python lessons/aspen-plus/figures/src/charts.py      # 敏感度趨勢圖
python lessons/aspen-plus/figures/src/diagrams.py    # 流程圖與步驟圖
```

## 查核等級

沿用這個 repo 其他教材的標記：

| 標記 | 意思 |
|---|---|
| `verified` | 用 Crossref 核對過標題與年份，而且**抓到全文逐句核對過** |
| `computed` | 這個 repo 的程式算出來的，可重跑 |
| `inference` | 我們自己推的，**不是任何一篇文獻的結論** |

主要的文獻依據是一篇 2024 年的綜述 [1]，它整理了大量用 Aspen Plus 做生質氣化模擬的研究。**那篇是開放取用，我們抓了全文**，所以第 5、6 章引用它的每一句都是 `verified`，不是看摘要轉述的。

## 一個誠實的提醒

這門教材講的是**觀念與流程**，不是操作手冊。畫面在哪裡按、哪個版本的選單叫什麼，各版本不一樣，而且變得很快。要照著做的時候，請以你手上那個版本的官方說明為準 [2][4]。

## 參考文獻

1. Loweski Feliz M, Abdelouahed L, Taouk B (2024). Comparative and Descriptive Study of Biomass Gasification Simulations Using Aspen Plus. *Energies*, 17, 4443. https://doi.org/10.3390/en17174443
2. AspenTech. Aspen Plus 產品介紹. https://www.aspentech.com/products/engineering/aspen-plus
