# 第 7 章　術語小辭典

## 7.1 怎麼用這一章

**看文獻或看別人的模擬報告時當查表用。** 中英對照是刻意的——這些詞在中文文獻裡的譯法不一致，但英文是統一的，用英文去搜比較找得到東西。

## 7.2 整體概念

| 中文 | 英文 | 一句話 |
|---|---|---|
| 製程模擬 | Process simulation | 用電腦模型算出整個製程的物料和能量 |
| 流程圖 | Flowsheet | 方塊（設備）和線（物流）組成的製程圖 |
| 質能平衡 | Mass and energy balance | 進去的物質和能量，等於出來的加上累積的 |
| 穩態 | Steady state | 每個數字都不再隨時間變化的運轉狀態 |
| 動態模擬 | Dynamic simulation | 算隨時間變化的情況（開機、波動），要用 Aspen Plus Dynamics |

## 7.3 物性與成分

| 中文 | 英文 | 一句話 |
|---|---|---|
| 物性方法 | Property method | 算物理性質和相平衡的一套公式 |
| 狀態方程式 | Equation of state | 描述壓力、體積、溫度關係的公式，如 Peng–Robinson |
| PR-BM | Peng–Robinson with Boston–Mathias | 高溫氣化常用的物性方法 [1] |
| 非常規成分 | Nonconventional component | 沒有分子式的固體，如生質、煤、灰分 |
| 工業分析 | Proximate analysis（`PROXANAL`） | 水分、揮發分、固定碳、灰分的比例 |
| 元素分析 | Ultimate analysis（`ULTANAL`） | C、H、O、N、S 等元素的比例 |

## 7.4 反應器模組

| 中文 | 英文 | 一句話 |
|---|---|---|
| 吉布斯平衡反應器 | RGibbs | 以最小化吉布斯自由能求平衡組成，**不用寫反應式** |
| 產率反應器 | RYield | 直接指定產物比例的反應器 |
| 化學計量反應器 | RStoic | 依反應式和轉化率計算的反應器 |
| 平衡反應器 | REquil | 給定反應式，算那些反應各自的平衡 |
| 溫度近似 | Temperature approximation | 讓平衡在一個「等效溫度」算，用來模擬沒走到平衡的真實情況（第 6 章） |

> **RGibbs 和 REquil 的差別**：RGibbs 自己決定會有哪些產物，REquil 只算你寫出來的那幾個反應。前者方便，後者可控。

## 7.5 算法與分析

| 中文 | 英文 | 一句話 |
|---|---|---|
| 收斂 | Convergence | 反覆試算到結果前後一致 |
| 撕裂流 | Tear stream | 有循環時軟體先猜值、再修正的那條物流 |
| 敏感度分析 | Sensitivity analysis | 自動改一個變數，觀察結果怎麼變（第 5 章） |
| 設計規格 | Design specification | 指定目標值，讓軟體反推要調多少 |

## 7.6 氣化專用

| 中文 | 英文 | 一句話 |
|---|---|---|
| 合成氣 | Syngas | 以 H₂ 和 CO 為主的可燃氣體 |
| 當量比 | Equivalence ratio（ER） | 實際供氧量除以完全燃燒所需的氧量 |
| 蒸汽／生質比 | Steam-to-biomass ratio（S/B、SBR） | 送入的蒸汽量與生質量的比 |
| 水煤氣轉化 | Water–gas shift（WGS） | CO ＋ H₂O ⇌ CO₂ ＋ H₂，決定 H₂ 和 CO 的分配 |
| 布杜瓦反應 | Boudouard reaction | C ＋ CO₂ ⇌ 2CO，高溫時把 CO₂ 變成 CO |
| 焦油 | Tar | 可凝結的較重碳氫化合物，會堵管線 [1] |
| 焦炭 | Char | 氣化後剩下的固體碳 |
| 冷氣效率 | Cold gas efficiency（CGE） | 產氣的化學能除以進料的化學能 |
| 低位熱值 | Lower heating value（LHV） | 不計水蒸氣凝結熱的熱值 |
| 高位熱值 | Higher heating value（HHV） | 計入水蒸氣凝結熱的熱值 |

> **熱值的單位要看清楚**：氣體常用 **MJ/Nm³**（每標準立方公尺），固體和液體常用 **MJ/kg**。兩者不能直接比（第 6 章）。

## 本章重點

1. **用英文去搜文獻**，中文譯法不統一。
2. **RGibbs 自己決定產物，REquil 只算你寫的反應。**
3. **溫度近似是平衡模型最常用的校正手段。**
4. **WGS 和布杜瓦是氣化裡最關鍵的兩個反應**：前者決定 H₂／CO 的分配，後者決定高溫時 CO₂ 怎麼變成 CO。
5. **LHV 和 HHV、MJ/Nm³ 和 MJ/kg，看到數字先確認是哪一個。**

## 參考文獻

1. Loweski Feliz M, Abdelouahed L, Taouk B (2024). Comparative and Descriptive Study of Biomass Gasification Simulations Using Aspen Plus. *Energies*, 17, 4443. https://doi.org/10.3390/en17174443
