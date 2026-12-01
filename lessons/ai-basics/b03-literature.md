# 第 3 章　文獻與查核：這門教材自己就是案例

## 3.1 兩個真的發生過的例子

![兩個真的發生過的例子：AI 說的話要怎麼查](figures/figb3-1-verify.png)

## 3.2 案例一：這個 repo 自己把數字掛到錯的文獻上

**發生什麼**

水生植物教材裡有一張表，寫著「粉綠狐尾藻的植物吸收佔進水總氮 **17.9–42.2%**」。表格的排版讓它看起來出自同一張表引用的那篇 2017 年論文 [1]。

**怎麼發現**

後來環境開放了可以抓開放取用全文之後，第一件事就是回頭驗。把那篇論文的全文抓下來（57,360 字）搜尋：

- 沒有「17.9」
- 沒有「42.2」
- 連「uptake」這個字都**沒有出現過一次**

**真相**

那個數字來自同一團隊 2018 年的另一篇論文，而且**數字不一樣**：質量平衡是植物吸收 13.0–55.0%、底泥 4.9–8.0%、微生物 33.0–67.5% [2]。

**根本原因**

當時讀不到全文，只能用搜尋結果的轉述——也就是標成 `secondary` 的那一級。轉述把兩篇論文的內容混在一起了。

**代價**

不只是一個數字錯。原本的章節根據那個數字寫了一句「三個系統都是兩到四成，很一致」，那個「一致」的結論也跟著垮了——因為正確的範圍是 13–55%，而且同一篇還說收割佔總去除量在不同單元之間是 0.85–100%。

## 3.3 案例二：Nature 上的自動化實驗室

這個案例的規模大得多，但型態一模一樣。

| 時間 | 發生什麼 |
|---|---|
| 2023 | Nature 論文：一間自動化實驗室 17 天內合成了 41 種「新」材料 [3] |
| 2024 | 外部化學家重新分析繞射資料，認為多數是已知物質或已知相的有序版本 [4] |
| 2026 | Nature 刊出作者更正：改成「對預測平台而言是新的」，重新分析確認 36 項 [5] |

**學到什麼**：自動化沒有讓結論自動正確。會動的機器仍然需要外部同行重新看一次原始資料。

這個案例值得你記住的理由是：它不是一個小實驗室的疏忽，是**最高規格的期刊、最被關注的題目**。流程裡缺的不是算力，是「有人去看原始資料」這一步。

## 3.4 所以流程裡要有四件事

1. **可查證的宣稱要給得出來源**，而且來源要能打開。**DOI 比網址可靠**（網址會死，DOI 不會）。
2. **數字要回到原文確認**，不要停在摘要或轉述。案例一就是停在轉述。
3. **查核要自動化**。這個 repo 的 CI 會逐筆到 Crossref 核對標題與年份——378 筆 DOI，任何一筆對不上就讓 build 失敗。
4. **查不到就標記等級**，不要假裝查過。

## 3.5 這個 repo 目前的三層防線

| 層 | 工具 | 抓得到 | 抓不到 |
|---|---|---|---|
| DOI 存在與一致 | `check_refs.py`（CI） | 編造的文獻、打錯的 DOI、年份錯 | 數字對不對 |
| 數字對不對 | `check_claims.py` | 數字沒出現在全文裡 | 單位換算、四捨五入、跨段落推導 |
| 誠實標記 | 每筆標 `verified`／`abstract`／`secondary`／`inference` | 讓讀者知道哪些沒查過 | — |

**第二層是在發現案例一之後才加的。** 第一次全面跑的結果：86 個數字在全文裡找到、68 個在摘要裡找到、8 個要人工覆核（覆核後確認都沒錯）、162 個因為付費牆查不到。

最後那個 162 是誠實的限制：**那些數字到現在仍然只有轉述等級。**

## 3.6 給你的實務建議

如果你要用 AI 幫忙整理文獻（`inference`）：

- **要求它給 DOI，不要只給標題。** 然後自己打一次 DOI 看是不是那篇。
- **數字一定要回到原文。** 摘要裡的數字也可能被轉述改過。
- **特別小心「看起來很一致」的結論。** 案例一就是這樣：三個數字湊在一起看起來互相印證，其中一個是錯的。
- **把查不到的標出來**，而不是刪掉。讀者需要知道哪裡是弱的。

## 本章重點

- 這個 repo 自己犯過一次：數字掛到不含那個數字的論文上，根本原因是只用了搜尋結果的轉述。
- Nature 上的自動化實驗室案例是同一型態的放大版：2023 宣稱 41 種新材料、2024 被質疑、2026 更正為 36 項。
- 流程裡要有四件事：來源可打開、數字回原文、查核自動化、查不到就標記。
- 這個 repo 的三層防線裡，第二層是出事之後才加的。
- 仍有 162 個數字因付費牆無法查證——這是要誠實寫出來的限制。

## 參考文獻

1. Sun H, Liu F, Xu S, et al. (2017). Myriophyllum aquaticum Constructed Wetland Effectively Removes Nitrogen in Swine Wastewater. *Frontiers in Microbiology*, 8, 1932. https://doi.org/10.3389/fmicb.2017.01932
2. Luo P, Liu F, Zhang S, et al. (2018). Nitrogen removal and recovery from lagoon-pretreated swine wastewater by constructed wetlands under sustainable plant harvesting management. *Bioresource Technology*. https://doi.org/10.1016/j.biortech.2018.03.017
3. Szymanski NJ, et al. (2023). An autonomous laboratory for the accelerated synthesis of inorganic materials. *Nature*, 624, 86–91. https://doi.org/10.1038/s41586-023-06734-w
4. Leeman J, et al. (2024). Challenges in High-Throughput Inorganic Materials Prediction and Autonomous Synthesis. *PRX Energy*, 3, 011002. https://doi.org/10.1103/prxenergy.3.011002
5. Author Correction: An autonomous laboratory for the accelerated synthesis of inorganic materials (2026). *Nature*. https://doi.org/10.1038/s41586-025-09992-y
