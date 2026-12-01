# 滾雪球與共被引：從一篇走到一片

## 4.1 為什麼比換關鍵字有效

**因為引用關係是人判斷過的，關鍵字不是。**

關鍵字檢索的問題在第 3 章已經提過：同一件事不同領域的講法不同，你搜不到你不知道怎麼稱呼的東西。引用關係沒有這個問題——作者引用一篇論文，是因為他認為相關，不是因為字面相同。

軟體工程領域有一篇方法論文把這件事寫成可操作的流程 [1]：從一組「起始論文」出發，往回追它們的參考文獻（backward snowballing）、往前追引用它們的文章（forward snowballing），反覆迭代到不再有新的相關論文。那篇論文把這套流程套回一份已發表的系統性回顧去驗證，結論寫得很明確：**把滾雪球當成第一線的檢索策略，很可能是資料庫關鍵字檢索的一個好替代方案**（`abstract`，原文：「using snowballing, as a first search strategy, may very well be a good alternative to the use of database searches」）。注意那是**替代**，不只是補充。

> 如果你要做的是**正式的系統性回顧**（要寫成論文的那種），報告方式有國際通用的規範 PRISMA 2020 [2]，它規定你要交代檢索式、篩選流程、排除理由與流程圖。**不打算發表的話不需要全套**，但「交代你怎麼篩的」這個習慣值得留著——半年後的你會需要。

## 4.2 三個方向

![從一篇走到一片：三個方向](figures/fig4-2-snowball.png)

拿這個 repo 實際跑的例子（2026-12-01，`computed`）。種子論文是沼氣 × 機器學習裡被引最多的一篇回顧：

> *Application of machine learning in anaerobic digestion: Perspectives and challenges*（2021, *Bioresource Technology*，被引 340 次，有開放版本）

它引用了 **110 篇**，被 **340 篇**引用。三個方向：

**① 往回：它引用誰** → 找到這個題目的經典。

跑出來的前幾名很有意思：

| 被引 | 論文 | 年 |
|---|---|---|
| 74,258 | Support-Vector Networks | 1995 |
| 2,944 | A comprehensive survey on support vector machine classification | 2020 |
| 1,483 | Illuminating the "black box"（變數重要性的隨機化方法） | 2002 |
| 549 | Anaerobic co-digestion: Current status and perspectives | 2021 |

**前三名都是機器學習方法本身的經典，不是沼氣的。** 這告訴你一件事：這個子領域的底本一半在環境工程、一半在機器學習。你要讀的「經典」橫跨兩個領域。

**② 往前：誰引用它** → 找到最新進展與反駁。

| 被引 | 論文 | 年 |
|---|---|---|
| 236 | 高效微藻培養的 AI／ML 工具 | 2023 |
| 215 | 生物處理程序的 AI／ML 監測與設計 | 2022 |
| 157 | Review of explainable machine learning for anaerobic digestion | 2022 |
| 144 | Microbiome-functionality in anaerobic digesters: A critical review | 2023 |
| 119 | Machine learning for sustainable organic waste treatment | 2024 |

**往前走會自然帶你到鄰居題目**（微藻、堆肥、食品廢棄物），這些是關鍵字檢索不會給你的。

**③ 共被引：交集** → 這是最有用的一個，但最少人做。

## 4.3 共被引：怎麼找出「非讀不可」

**做法**：引用種子論文的那 340 篇文章裡，取一部分（這次取 60 篇），看它們**還一起引用了誰**。被一起引用的次數越多，越可能是這個子領域的共同底本。

![共被引挑出來的「非讀不可」清單](figures/fd4-1-snowball.png)

跑出來的前幾名：

| 一起被引用 | 論文 | 年 | 自己的總被引 |
|---|---|---|---|
| 最多 | Predicting the performance of AD using ML algorithms and genomic data | 2021 | 230 |
| | Prediction of AD performance and identification of critical operational parameters | 2019 | 254 |
| | Interpretable ML for predicting biomethane production in industrial-scale AD | 2019 | 244 |
| | Tree-Based Automated ML to Predict Biogas Production | 2021 | — |
| | Review of explainable machine learning for anaerobic digestion | 2022 | 157 |

**注意左右兩欄的排序不一樣。** 這是這一章最重要的觀察：

> **總被引高 ≠ 這個子領域的核心。** 上面第一名（共被引最高）的總被引是 230，比第二名的 254 低。總被引會被「跨領域的通用方法論文」拉高（SVM 那篇 74,258 次就是極端的例子），共被引才反映**這群人認為必讀的是哪幾篇**。

這 8 到 10 篇就是你的「非讀不可」清單。拿第 3 章的第二層去讀（每篇 15 分鐘），**兩個小時可以讀完一個子領域的底本**。

## 4.4 怎麼不被淹沒

| 原則 | 為什麼 |
|---|---|
| **一次只滾一篇種子** | 滾兩篇，清單會變成幾百篇，然後你就不滾了 |
| **往回只走兩層** | 第三層會走到完全不相干的方法論文 |
| **種子挑「近三年的回顧文章」** | 回顧文章的參考文獻已經幫你篩過一輪 |
| **共被引取 8–10 篇就停** | 再往下的次數分布很平，沒有區分力 |
| **OA 的優先讀** | 付費的先放清單，不要卡在那裡 |

另一個實務細節：**被引次數高不等於重要，要看年份**。2011 年的論文有 15 年的時間累積被引，2024 年的只有兩年。比較的時候要用「每年被引」而不是總被引，或者乾脆分年份看。

## 4.5 什麼時候該用關鍵字，什麼時候該滾雪球

| 情況 | 用哪個 |
|---|---|
| 剛進一個完全陌生的題目 | 關鍵字（先找到一篇回顧當種子） |
| 已經有一篇好的回顧 | **滾雪球** |
| 要確認「有沒有人做過某件事」 | 關鍵字（要窮盡） |
| 覺得自己漏掉了什麼 | **滾雪球**（這正是關鍵字漏掉的東西） |
| 要寫系統性回顧 | 兩個都要，而且要交代流程 [2] |

## 4.6 這一章要帶走的

1. **滾雪球可以當第一線的檢索策略**，是關鍵字檢索的替代方案而不只是補充 [1]。
2. **三個方向**：往回找經典、往前找進展、**共被引找底本**。
3. **共被引是最有用也最少人用的那一個。** 總被引高不等於子領域核心。
4. **一次一篇種子，往回兩層，共被引取 8–10 篇。**
5. **種子挑近三年的回顧文章最有效率。**

## 參考文獻

1. Wohlin C (2014). Guidelines for snowballing in systematic literature studies and a replication in software engineering. In *Proceedings of the 18th International Conference on Evaluation and Assessment in Software Engineering*. https://doi.org/10.1145/2601248.2601268
2. Page MJ, et al. (2021). The PRISMA 2020 statement: an updated guideline for reporting systematic reviews. *BMJ*, 372, n71. https://doi.org/10.1136/bmj.n71

本章的滾雪球結果由 [`code/scans.py`](code/scans.py) 於 2026-12-01 查詢 OpenAlex 取得（`computed`）。4.4、4.5 的原則是經驗整理（`inference`）。
