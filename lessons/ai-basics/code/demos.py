"""四個「跑得出來」的示範，用來撐起限制那兩章。

全部用**模擬資料**（章節裡也會標明），但模擬的樣子刻意做得像使用者的沼氣廠時序與
批次試驗資料，這樣結論才搬得過去。四個示範分別回答：

 1. 過擬合與外推：模型在訓練範圍內很準，離開範圍會錯到什麼程度？
 2. 資料洩漏：時序資料用隨機切分驗證，分數會被高估多少？
 3. 不平衡資料：異常只佔 2% 時，「準確率 98%」代表什麼？
 4. 樣本數：資料少的時候，模型分數本身有多不穩？

執行：python lessons/ai-basics/code/demos.py
輸出：demos.json（圖與章節都引用這一份）

隨機種子固定，所以每次跑出來一樣。
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parent
SEED = 20261201


# ── 1. 過擬合與外推 ────────────────────────────────────────────
def demo_extrapolation() -> dict:
    """真實關係是飽和曲線（像基質濃度對產氣速率），用多項式去擬合。

    訓練只給 x ∈ [0, 6]，測試分成兩段：範圍內 [0, 6] 與範圍外 [6, 10]。
    """
    rng = np.random.default_rng(SEED)

    def truth(x):                       # Monod 型飽和：v = vmax·x/(Ks+x)
        return 8.0 * x / (2.0 + x)

    n = 60
    x_tr = rng.uniform(0, 6, n)
    y_tr = truth(x_tr) + rng.normal(0, 0.35, n)
    x_in = np.linspace(0, 6, 200)
    x_out = np.linspace(6, 10, 200)

    rows = []
    for deg in (1, 2, 3, 9, 15):
        c = np.polyfit(x_tr, y_tr, deg)
        p = np.poly1d(c)
        rows.append(dict(
            degree=deg,
            train_rmse=round(float(np.sqrt(np.mean((p(x_tr) - y_tr) ** 2))), 3),
            inrange_rmse=round(float(np.sqrt(np.mean((p(x_in) - truth(x_in)) ** 2))), 3),
            extrap_rmse=round(float(np.sqrt(np.mean((p(x_out) - truth(x_out)) ** 2))), 3),
        ))
    best_in = min(rows, key=lambda r: r["inrange_rmse"])
    worst_out = max(rows, key=lambda r: r["extrap_rmse"])
    b = best_in
    return dict(
        rows=rows, n_train=n, train_range=[0, 6], extrap_range=[6, 10],
        truth="v = 8·x / (2 + x)（飽和曲線）", noise_sd=0.35,
        best_inrange_degree=b["degree"],
        best_inrange_ratio=round(b["extrap_rmse"] / b["inrange_rmse"], 1),
        worst_extrap_degree=worst_out["degree"],
        worst_extrap_rmse=worst_out["extrap_rmse"],
        comment=(f"訓練誤差一路隨次數下降（{rows[0]['train_rmse']} → {rows[-1]['train_rmse']}），"
                 f"但那不代表模型更好。範圍內最準的是 {b['degree']} 次（RMSE {b['inrange_rmse']}），"
                 f"而它一離開訓練範圍，誤差就變成 {b['extrap_rmse']}——同一個模型差 {round(b['extrap_rmse'] / b['inrange_rmse'])} 倍。"
                 f"{worst_out['degree']} 次則整個爆掉（外推 RMSE {worst_out['extrap_rmse']:.3g}）。"),
    )


# ── 2. 資料洩漏：時序資料不能隨機切 ────────────────────────────
def demo_leakage() -> dict:
    """做一段有自相關的時序（像每日產氣量），用前幾天的值預測今天。

    比較兩種驗證：隨機 K 折（錯的）與依時間切分（對的）。
    """
    rng = np.random.default_rng(SEED + 1)
    n = 600
    t = np.arange(n)
    season = 3.0 * np.sin(2 * np.pi * t / 7)            # 每週的投料節奏
    drift = np.cumsum(rng.normal(0, 0.12, n))           # 慢慢漂移的基線
    noise = rng.normal(0, 0.8, n)
    y = 40 + season + drift + noise

    lags = [1, 2, 3, 7]
    X = np.column_stack([np.roll(y, L) for L in lags])[max(lags):]
    yy = y[max(lags):]

    def fit_eval(tr, te):
        A = np.column_stack([X[tr], np.ones(len(tr))])
        coef, *_ = np.linalg.lstsq(A, yy[tr], rcond=None)
        pred = np.column_stack([X[te], np.ones(len(te))]) @ coef
        ss_res = float(np.sum((yy[te] - pred) ** 2))
        ss_tot = float(np.sum((yy[te] - np.mean(yy[te])) ** 2))
        return 1 - ss_res / ss_tot

    idx = np.arange(len(yy))
    # (a) 隨機 5 折：訓練集裡有「未來」的資料點
    rs = np.random.default_rng(SEED + 2)
    perm = rs.permutation(idx)
    folds = np.array_split(perm, 5)
    r2_random = float(np.mean([fit_eval(np.setdiff1d(idx, f), f) for f in folds]))
    # (b) 依時間切：前 80% 訓練、後 20% 測試
    cut = int(len(idx) * 0.8)
    r2_time = fit_eval(idx[:cut], idx[cut:])
    # (c) 對照：打亂時間順序之後再隨機切（證明 (a) 的分數來自自相關）
    ysh = rs.permutation(yy)
    Xsh = np.column_stack([np.roll(ysh, L) for L in lags])
    A = np.column_stack([Xsh[max(lags):], np.ones(len(ysh) - max(lags))])
    coef, *_ = np.linalg.lstsq(A, ysh[max(lags):], rcond=None)
    pred = A @ coef
    ss_res = float(np.sum((ysh[max(lags):] - pred) ** 2))
    ss_tot = float(np.sum((ysh[max(lags):] - np.mean(ysh[max(lags):])) ** 2))
    r2_shuffled = 1 - ss_res / ss_tot

    return dict(
        n=n, lags=lags,
        r2_random_kfold=round(r2_random, 3),
        r2_time_split=round(r2_time, 3),
        r2_shuffled_control=round(r2_shuffled, 3),
        inflation=round(r2_random - r2_time, 3),
        comment=("同一份資料、同一個模型，隨機 K 折的 R² 是 "
                 f"{r2_random:.3f}，依時間切分只有 {r2_time:.3f}——"
                 f"差 {r2_random - r2_time:.3f}。"),
    )


# ── 3. 不平衡資料：準確率的陷阱 ────────────────────────────────
def demo_imbalance() -> dict:
    """異常只佔 2%。比較「全部都猜正常」與一個真的有在學的模型。"""
    rng = np.random.default_rng(SEED + 3)
    n, rate = 2000, 0.02
    y = (rng.random(n) < rate).astype(int)
    # 異常樣本的特徵平均高一點，但分布重疊（現實就是這樣）
    x = rng.normal(0, 1, n) + y * 1.8

    def metrics(pred):
        tp = int(np.sum((pred == 1) & (y == 1)))
        fp = int(np.sum((pred == 1) & (y == 0)))
        fn = int(np.sum((pred == 0) & (y == 1)))
        tn = int(np.sum((pred == 0) & (y == 0)))
        acc = (tp + tn) / n
        prec = tp / (tp + fp) if tp + fp else 0.0
        rec = tp / (tp + fn) if tp + fn else 0.0
        f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0.0
        tnr = tn / (tn + fp) if tn + fp else 0.0
        return dict(accuracy=round(acc, 4), precision=round(prec, 3),
                    recall=round(rec, 3), f1=round(f1, 3),
                    balanced_accuracy=round((rec + tnr) / 2, 3),
                    tp=tp, fp=fp, fn=fn, tn=tn)

    trivial = metrics(np.zeros(n, dtype=int))
    thr = float(np.quantile(x, 1 - rate))          # 門檻訂在 2% 分位
    real = metrics((x > thr).astype(int))
    return dict(
        n=n, anomaly_rate=rate, n_anomaly=int(y.sum()),
        trivial=trivial, threshold_model=real, threshold=round(thr, 3),
        comment=(f"「全部猜正常」的準確率是 {trivial['accuracy']:.2%}，"
                 f"但它抓到的異常是 0 個（召回率 0）。"
                 f"真的有在學的模型準確率 {real['accuracy']:.2%}——看起來更差，"
                 f"卻抓到了 {real['tp']} 個異常。"),
    )


# ── 4. 樣本數與分數的不穩定 ────────────────────────────────────
def demo_sample_size() -> dict:
    """同一個任務，只改訓練樣本數，看測試 R² 的平均與散布。"""
    rng = np.random.default_rng(SEED + 4)

    def make(n, r):
        X = r.normal(0, 1, (n, 5))
        beta = np.array([1.5, -0.8, 0.4, 0.0, 0.0])
        y = X @ beta + r.normal(0, 1.0, n)
        return X, y

    rows = []
    for n in (20, 40, 80, 160, 320, 640, 1280):
        scores = []
        for rep in range(40):
            r = np.random.default_rng(int(rng.integers(1e9)))
            Xtr, ytr = make(n, r)
            Xte, yte = make(2000, r)
            A = np.column_stack([Xtr, np.ones(n)])
            coef, *_ = np.linalg.lstsq(A, ytr, rcond=None)
            pred = np.column_stack([Xte, np.ones(2000)]) @ coef
            ss_res = float(np.sum((yte - pred) ** 2))
            ss_tot = float(np.sum((yte - np.mean(yte)) ** 2))
            scores.append(1 - ss_res / ss_tot)
        rows.append(dict(n=n, mean=round(float(np.mean(scores)), 3),
                         sd=round(float(np.std(scores)), 3),
                         p5=round(float(np.percentile(scores, 5)), 3),
                         p95=round(float(np.percentile(scores, 95)), 3)))
    small, big = rows[0], rows[-1]
    return dict(
        rows=rows, reps=40, n_features=5, n_informative=3,
        comment=(f"n={small['n']} 時，測試 R² 的 5–95% 區間是 "
                 f"{small['p5']}–{small['p95']}；n={big['n']} 時收斂到 "
                 f"{big['p5']}–{big['p95']}。小樣本時，分數本身就是隨機的。"),
    )


def build() -> dict:
    return dict(
        seed=SEED,
        note="全部是模擬資料。模擬的形狀刻意做得像沼氣廠時序與批次試驗，結論才搬得過去。",
        extrapolation=demo_extrapolation(),
        leakage=demo_leakage(),
        imbalance=demo_imbalance(),
        sample_size=demo_sample_size(),
    )


if __name__ == "__main__":
    d = build()
    (OUT / "demos.json").write_text(json.dumps(d, ensure_ascii=False, indent=1), "utf-8")
    print("1 外推：", d["extrapolation"]["comment"])
    for r in d["extrapolation"]["rows"]:
        print("   ", r)
    print("2 洩漏：", d["leakage"]["comment"])
    print("3 不平衡：", d["imbalance"]["comment"])
    print("4 樣本數：", d["sample_size"]["comment"])
