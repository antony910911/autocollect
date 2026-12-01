"""AI 的分類表、各類型的限制表、以及「使用者的研究線 × 哪種 AI」對照表。

這支程式不做運算，它的工作是**把每一個說法綁上來源與可信度**，章節的表格從這裡長出來。

conf 的意思（和水生植物教材同一套）：
    verified   這個 repo 用 Crossref／Europe PMC 核對過標題與年份
    abstract   摘要或官方文件裡明確寫的
    secondary  回顧文章、新聞或搜尋摘要的轉述
    inference  我們自己推的，不是任何一篇文獻的結論

執行：python lessons/ai-basics/code/landscape.py
"""

from __future__ import annotations

import json
from pathlib import Path

OUT = Path(__file__).resolve().parent

# ── 按「怎麼學」分類 ──────────────────────────────────────────
BY_LEARNING = [
    dict(zh="監督式學習", en="supervised",
         need="成對的輸入與答案（標註資料）",
         example="用進料組成與操作條件預測產氣量",
         limit="答案要人工標；模型只學得到標註裡有的東西",
         yours="沼氣廠的產氣預測、VFA 軟測器（見「沼氣 AIoT 進階」第 4、5 章）"),
    dict(zh="非監督式學習", en="unsupervised",
         need="只有輸入，沒有答案",
         example="把歷史運轉資料分群，看有幾種穩定狀態",
         limit="分出來的群沒有名字，要人去解釋；沒有客觀的對錯",
         yours="菌相資料的分群、運轉模式辨識"),
    dict(zh="自監督學習", en="self-supervised",
         need="大量未標註資料，答案從資料本身造出來",
         example="遮住句子中的字讓模型猜；遮住蛋白質序列的一段讓模型猜",
         limit="要非常大量的資料與算力；學到的表徵不保證和你的任務有關",
         yours="蛋白質與基因體語言模型（ESM、Evo）、大型語言模型"),
    dict(zh="強化學習", en="reinforcement",
         need="一個可以反覆試誤的環境與回饋訊號",
         example="調整投料策略讓長期產氣最大",
         limit="真實廠不能拿來試誤；要先有夠準的模擬環境",
         yours="投料策略最佳化（要先有數位孿生，見進階課第 6 章）"),
]

# ── 按「做什麼」分類 ──────────────────────────────────────────
BY_TASK = [
    dict(zh="分類", example="這批水質異常還是正常", output="類別"),
    dict(zh="迴歸", example="明天產氣量是多少", output="數值"),
    dict(zh="分群", example="運轉資料可以分成幾種狀態", output="群"),
    dict(zh="降維與視覺化", example="把幾十個感測器壓成兩張圖看趨勢", output="低維座標"),
    dict(zh="生成", example="寫一段程式、畫一張圖、補一段序列", output="新的內容"),
    dict(zh="控制與決策", example="現在要加多少鹼", output="動作"),
]

# ── 各類型的限制 ──────────────────────────────────────────────
LIMITS = [
    dict(key="data", zh="資料決定上限",
         what="模型學到的是資料裡的統計關係，不是因果。資料沒有涵蓋的狀況，模型沒有意見。",
         evidence="外推示範：同一個模型在訓練範圍內 RMSE 0.112，範圍外變成 5.128",
         conf="computed", ref=None),
    dict(key="leak", zh="驗證做錯會自我欺騙",
         what="時序資料用隨機切分驗證，模型可以偷看到未來，分數被高估。",
         evidence="洩漏示範：隨機 K 折 R² 0.867，依時間切分 0.733；文獻調查 17 個學科至少 294 篇論文受影響",
         conf="verified", ref="r_leakage"),
    dict(key="metric", zh="指標選錯會看不到失敗",
         what="不平衡資料用準確率，全部猜「正常」就有 98.5%，但一個異常都沒抓到。",
         evidence="不平衡示範：trivial 98.50% 準確率、召回率 0",
         conf="computed", ref=None),
    dict(key="explain", zh="說不清楚為什麼",
         what="複雜模型的事後解釋（如 SHAP）是近似，不等於模型真的那樣想。高風險決策建議直接用可解釋模型。",
         evidence="Rudin 的主張：高風險決策不要用事後解釋黑箱，改用本來就可解釋的模型",
         conf="verified", ref="r_rudin"),
    dict(key="halluc", zh="生成式會編造",
         what="語言模型輸出的是「看起來最可能的下一段文字」，不是查核過的事實。編造的內容和正確的內容長得一樣。",
         evidence="Nature 2024 用語意熵偵測其中一類（confabulation），作者也說這只是錯誤的一種",
         conf="verified", ref="r_semantic_entropy"),
    dict(key="eval", zh="評估本身就不可靠",
         what="基準測試會飽和、會被訓練資料污染，分數和真實能力不是同一件事。",
         evidence="2026 年的回顧指出基準的構念效度普遍偏低、污染情況嚴重；數字來自預印本，未經同行評審",
         conf="secondary", ref="r_bench"),
    dict(key="drift", zh="會過時",
         what="模型凍結在訓練資料的時間點；世界變了它不知道。",
         evidence="這門教材本身：寫的時候用的工具與模型名稱，半年後就可能不對",
         conf="inference", ref=None),
]

# ── 使用者的研究線 × AI ───────────────────────────────────────
YOUR_LINES = [
    dict(line="生質能週報（自動收集與分析）", ai="大型語言模型＋程式執行",
         doing="每週收資料、產出每個事實都附來源的報告",
         next="把「查核」也自動化（DOI 核對已經是 CI 的一關）",
         caution="模型會把數字掛到錯的文獻上——這份 repo 就抓到過一次（見第二分區第 3 章）"),
    dict(line="沼氣廠 AIoT", ai="監督式學習（迴歸、分類）＋機理模型",
         doing="產氣預測、VFA 軟測器、異常預警（見「沼氣 AIoT 進階」）",
         next="把機理模型與資料模型接起來（混合模型）",
         caution="時序資料不能隨機切分驗證（本課第 6 章的示範）"),
    dict(line="氨氮與水生植物", ai="監督式學習＋實驗設計",
         doing="耐受度曲線、面積估算（見水生植物教材）",
         next="用模型挑下一批要測的條件（主動學習）",
         caution="樣本數少的時候，模型分數本身就是隨機的（第 6 章示範 4）"),
    dict(line="紅酵母基因體與代謝模型", ai="自監督（序列模型）＋機理模型",
         doing="基因體比對、rhto-GEM／iRhto1108 的通量分析",
         next="序列模型預測啟動子、ML 輔助補洞與參數估計",
         caution="模型給的是假設，不是結論；啟動子身分還是要靠 BLASTn 或 RT-qPCR"),
    dict(line="教材與知識整理", ai="大型語言模型＋檢索",
         doing="這一整套圖解教材",
         next="把全文核對納入流程（check_claims.py 已經在做）",
         caution="沒核對過全文的數字要標 secondary，而且已經證實會錯"),
]

# ── 還沒看到有人做、但按道理可行（整段都是推論）────────────────
UNDEVELOPED = [
    dict(zh="實驗排程的主動學習", what="模型挑「下一個最值得做的實驗條件」，而不是挑「預測值最高的條件」",
         why="批次試驗一次只能做幾組，挑錯條件就浪費一輪",
         blocker="要先有一個會給不確定度的模型（高斯過程或集成），不是只給點估計",
         conf="inference"),
    dict(zh="文獻數字的自動查核", what="把論文全文抓下來，逐一確認教材／報告裡的數字真的出現在原文",
         why="這個 repo 已經做出雛形（check_claims.py），但只做到「數字有沒有出現」",
         blocker="單位換算、四捨五入、跨段落推導都還是要人看",
         conf="inference"),
    dict(zh="機理模型當 AI 的護欄", what="讓語言模型產生的操作建議，先丟進質量平衡與熱力學檢查，過不了就退回",
         why="語言模型不會自己檢查質量守恆",
         blocker="要把檢查寫成程式（這其實是工程問題，不是 AI 問題）",
         conf="inference"),
    dict(zh="小廠共用模型", what="多個沼氣廠各自資料太少，用聯邦式或階層式模型共用統計強度",
         why="第 6 章示範 4：n=20 的分數散布是 0.443–0.73，單廠資料根本撐不起來",
         blocker="資料治理與商業顧慮，技術反而不是瓶頸",
         conf="inference"),
    dict(zh="負結果的結構化累積", what="把「試過但沒用」的條件也記成結構化資料餵給模型",
         why="模型只看得到被發表的成功案例，所以會系統性高估可行性",
         blocker="沒有人有動機記錄負結果；要從自己的實驗室開始",
         conf="inference"),
    dict(zh="把教材變成可問答的資料", what="把這幾門教材的 JSON 與章節做成可檢索的知識庫，問它「我的 pH 8.2 能種浮萍嗎」",
         why="數字已經是結構化的（每門課的 code/*.json），只差一層介面",
         blocker="要先決定「答不出來時要說不知道」怎麼實作",
         conf="inference"),
]

REFS = {
    "r_leakage": dict(cite="Kapoor S, Narayanan A (2023). Leakage and the reproducibility crisis in "
                           "machine-learning-based science. *Patterns*, 4, 100804.",
                      doi="10.1016/j.patter.2023.100804", conf="verified"),
    "r_semantic_entropy": dict(cite="Farquhar S, Kossen J, Kuhn L, Gal Y (2024). Detecting hallucinations in "
                                    "large language models using semantic entropy. *Nature*, 630, 625–630.",
                               doi="10.1038/s41586-024-07421-0", conf="verified"),
    "r_rudin": dict(cite="Rudin C (2019). Stop explaining black box machine learning models for high stakes "
                         "decisions and use interpretable models instead. *Nature Machine Intelligence*, 1, 206–215.",
                    doi="10.1038/s42256-019-0048-x", conf="verified"),
    "r_deeplearning": dict(cite="LeCun Y, Bengio Y, Hinton G (2015). Deep learning. *Nature*, 521, 436–444.",
                           doi="10.1038/nature14539", conf="verified"),
    "r_alphafold2": dict(cite="Jumper J, et al. (2021). Highly accurate protein structure prediction with "
                              "AlphaFold. *Nature*, 596, 583–589.",
                         doi="10.1038/s41586-021-03819-2", conf="verified"),
    "r_alphafold3": dict(cite="Abramson J, et al. (2024). Accurate structure prediction of biomolecular "
                              "interactions with AlphaFold 3. *Nature*, 630, 493–500.",
                         doi="10.1038/s41586-024-07487-w", conf="verified"),
    "r_esm3": dict(cite="Hayes T, et al. (2025). Simulating 500 million years of evolution with a language "
                        "model. *Science*.",
                   doi="10.1126/science.ads0018", conf="verified"),
    "r_evo2": dict(cite="Brixi G, et al. (2026). Genome modelling and design across all domains of life with "
                        "Evo 2. *Nature*.",
                   doi="10.1038/s41586-026-10176-5", conf="verified"),
    "r_coscientist": dict(cite="Boiko DA, MacKnight R, Kline B, Gomes G (2023). Autonomous chemical research "
                               "with large language models. *Nature*, 624, 570–578.",
                          doi="10.1038/s41586-023-06792-0", conf="verified"),
    "r_alab": dict(cite="Szymanski NJ, et al. (2023). An autonomous laboratory for the accelerated synthesis "
                        "of inorganic materials. *Nature*, 624, 86–91.",
                   doi="10.1038/s41586-023-06734-w", conf="verified"),
    "r_alab_correction": dict(cite="Author Correction: An autonomous laboratory for the accelerated synthesis "
                                   "of inorganic materials (2026). *Nature*.",
                              doi="10.1038/s41586-025-09992-y", conf="verified"),
    "r_alab_critique": dict(cite="Leeman J, et al. (2024). Challenges in High-Throughput Inorganic Materials "
                                 "Prediction and Autonomous Synthesis. *PRX Energy*, 3, 011002.",
                            doi="10.1103/prxenergy.3.011002", conf="verified"),
    "r_sdl_review": dict(cite="Autonomous 'self-driving' laboratories: a review of technology and policy "
                              "implications (2025). *Royal Society Open Science*, 12, 250646.",
                         doi="10.1098/rsos.250646", conf="verified"),
    "r_ml_gem": dict(cite="Machine learning for the advancement of genome-scale metabolic modeling (2024). "
                          "*Biotechnology Advances*.",
                     doi="10.1016/j.biotechadv.2024.108400", conf="verified"),
    "r_fba_ml": dict(cite="Advances in flux balance analysis by integrating machine learning and "
                          "mechanism-based models (2021). *Computational and Structural Biotechnology Journal*.",
                     doi="10.1016/j.csbj.2021.08.004", conf="verified"),
    "r_oecd": dict(cite="OECD (2024). Explanatory memorandum on the updated OECD definition of an AI system.",
                   url="https://www.oecd.org/en/publications/explanatory-memorandum-on-the-updated-oecd-definition-of-an-ai-system_623da898-en.html",
                   conf="abstract"),
    "r_bench": dict(cite="LLM 基準測試的構念效度、飽和與污染（2025–2026 年的多篇預印本綜整）。",
                    url="https://arxiv.org/abs/2508.18076", conf="secondary",
                    note="預印本，未經同行評審；數字只能當數量級參考"),
}


def build() -> dict:
    used = {l["ref"] for l in LIMITS if l.get("ref")}
    missing = sorted(used - set(REFS))
    assert not missing, f"這些 ref key 沒有對應文獻：{missing}"
    return dict(by_learning=BY_LEARNING, by_task=BY_TASK, limits=LIMITS,
                your_lines=YOUR_LINES, undeveloped=UNDEVELOPED, refs=REFS,
                counts=dict(learning=len(BY_LEARNING), tasks=len(BY_TASK), limits=len(LIMITS),
                            lines=len(YOUR_LINES), undeveloped=len(UNDEVELOPED),
                            refs=len(REFS), verified=sum(1 for r in REFS.values() if r.get("conf") == "verified")))


if __name__ == "__main__":
    d = build()
    (OUT / "landscape.json").write_text(json.dumps(d, ensure_ascii=False, indent=1), "utf-8")
    print(d["counts"])
