# 第 5 章　生物序列與代謝模型

## 5.1 生物上的 AI 分兩大類

![生物上的 AI：分兩大類，能做的事差很多](figures/figb5-1-bio.png)

| 類別 | 代表 | 輸入 → 輸出 | 回答什麼問題 |
|---|---|---|---|
| **結構預測** | AlphaFold 2 [1]、AlphaFold 3 [2] | 序列 → 三維座標 | 這個蛋白長什麼樣、可能和什麼結合 |
| **序列語言模型** | ESM 系列 [3]、Evo 2 [4] | 序列 → 這段有多「意外」，或新序列 | 這個突變正不正常、這段像不像啟動子 |

AlphaFold 3 把範圍從單一蛋白擴到了「蛋白質、核酸、小分子、離子與修飾殘基的聯合結構與交互作用」[2]。Evo 2 是 DNA 層級的模型，訓練資料橫跨所有生命域 [4]。

這兩類都屬於第一分區第 3 章的**自監督**——答案從序列本身造出來（遮住一段讓模型猜），所以才能吃下整個資料庫的量。

## 5.2 對你的題目可能有用的三個地方

這一節是推論（`inference`），不是文獻結論：

### 啟動子身分未知

你的構築上有兩個啟動子，不在宿主基因體裡，也不是 35S／nos／trpC。這件事卡住「限氮階段 AFS 還有沒有在表現」。

**序列模型能幫的**：給出「這段序列像不像某類調控元件」的分數，**縮小候選範圍**。

**它不能取代的**：BLASTn 比對與不同 C/N 下的 RT-qPCR。模型給的是先驗，不是證據。而且記得先切掉前面 216 bp 的 pUC 載體殘跡（見 `genome-compare` 技能）。

### 12 個 AFS 拷貝中斷掉的那一個

拷貝 #3 斷在陣列接合點（CDS 第 1,587 bp ＝ 第 530 個密碼子）。

**結構預測能幫的**：看截斷之後的產物還有沒有可能摺疊成有功能的構型。

**它不能回答的**：那個截斷產物在細胞裡實際上有沒有被轉譯、有沒有被降解。

### 代謝模型

機器學習與基因組尺度代謝模型的結合有專門的回顧 [5, 6]，涵蓋用 ML 改進模型重建、分析通量分布、找關鍵基因標的。

**但要記得第一分區第 2 章那句話**：FBA 本身是最佳化，不是學習。它的強項正是「外推時仍然成立」——這是純資料模型做不到的。所以 ML 在這裡的角色是**補洞與估參數**，不是取代。

## 5.3 它們不能做的事

這一節很重要，因為這類模型的宣傳最響：

- **不能告訴你這個突變在你的培養條件下會不會表現。** 模型不知道你的培養基、溫度、C/N 比。
- **不能取代定序與比對。** 它給的是先驗，不是證據。
- **對非模式生物的可信度要自己驗。** 訓練資料偏向已研究過的物種。紅酵母（*Rhodotorula toruloides*）不是模式生物，而且你的菌株 IFO 8766 是二倍體接合株——這種情況下模型的表現沒有人替你驗過。

第三點怎麼自己驗（`inference`）：拿幾段**你已經知道答案**的序列（例如已確認的 AFS 拷貝、已註解的宿主基因）去問模型，看它答得對不對。這就是第一分區第 7 章說的「自己建一個小測試集」。

## 5.4 一個務實的順序

1. **先用現有的機理工具把能做的做完**（rhto-GEM／iRhto1108 的通量分析已經做了）。
2. **序列模型當假設產生器**，不當結論。
3. **每一個模型給的假設，都要寫出「要怎麼驗」**。驗不了的假設先放著。

## 本章重點

- 生物 AI 分兩類：結構預測（序列→座標）與序列語言模型（序列→意外程度）。兩類都是自監督。
- 對你的題目：啟動子身分、截斷拷貝的功能、代謝模型補洞，三個地方可能有用。
- 它們不能取代定序、比對與 RT-qPCR；給的是先驗不是證據。
- 訓練資料偏向模式生物，紅酵母的可信度要自己用已知答案的序列驗。
- 順序：機理工具做完 → 序列模型產生假設 → 每個假設都要寫出怎麼驗。

## 參考文獻

1. Jumper J, et al. (2021). Highly accurate protein structure prediction with AlphaFold. *Nature*, 596, 583–589. https://doi.org/10.1038/s41586-021-03819-2
2. Abramson J, et al. (2024). Accurate structure prediction of biomolecular interactions with AlphaFold 3. *Nature*, 630, 493–500. https://doi.org/10.1038/s41586-024-07487-w
3. Hayes T, et al. (2025). Simulating 500 million years of evolution with a language model. *Science*. https://doi.org/10.1126/science.ads0018
4. Brixi G, et al. (2026). Genome modelling and design across all domains of life with Evo 2. *Nature*. https://doi.org/10.1038/s41586-026-10176-5
5. Machine learning for the advancement of genome-scale metabolic modeling (2024). *Biotechnology Advances*. https://doi.org/10.1016/j.biotechadv.2024.108400
6. Advances in flux balance analysis by integrating machine learning and mechanism-based models (2021). *Computational and Structural Biotechnology Journal*. https://doi.org/10.1016/j.csbj.2021.08.004
