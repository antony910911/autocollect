"""用平衡模型算生質氣化的合成氣組成——也就是 Aspen Plus 的 RGibbs 在做的事。

**這不是 Aspen Plus 的輸出。** 這個環境沒有 Aspen Plus（付費、Windows），
所以這支程式自己把同一套物理寫出來：化學平衡 ＋ 元素平衡，純 Python。
它的用途是讓教材第 5 章的趨勢圖有真的算出來的數字，而不是憑印象畫箭頭。

做法（Zainal 式的化學計量平衡模型）：

    CH_x O_y ＋ w H2O ＋ m (O2 ＋ 3.76 N2)
        → n1 H2 ＋ n2 CO ＋ n3 CO2 ＋ n4 CH4 ＋ n5 H2O ＋ 3.76m N2

三個元素平衡（C、H、O）加兩個平衡常數（水煤氣轉化、甲烷化）共五條式子，
解五個未知數。平衡常數由 ΔG°(T) 算，ΔG°(T) 由 ΔH°f,298、S°298 與
Cp(T) ＝ R(A ＋ BT ＋ CT² ＋ DT⁻²) 積分得到（Smith–Van Ness–Abbott 的係數表）。

自我驗證（`--check`，每次跑都會做）：
  * 水煤氣轉化在 298 K 的 ΔH° 應該是 −41 kJ/mol 左右
  * 它的 K 在約 1100 K 會等於 1（這是教科書上的定錨點）
  兩個都對得上，才表示熱力學資料沒有抄錯。

重跑：
    python lessons/aspen-plus/code/equilibrium.py        # 寫出 equilibrium.json
"""

import json
from pathlib import Path

import numpy as np
from scipy.optimize import brentq, fsolve

OUT = Path(__file__).resolve().parent
R = 8.314462618  # J/mol/K

# ── 熱力學資料 ────────────────────────────────────────────────
# dHf298 kJ/mol、S298 J/mol/K、Cp/R = A + B T + C T² + D T⁻²
SP = {
    "H2":   dict(dHf=0.0,     S=130.680, A=3.249, B=0.422e-3, C=0.0,       D=0.083e5),
    "CO":   dict(dHf=-110.53, S=197.660, A=3.376, B=0.557e-3, C=0.0,       D=-0.031e5),
    "CO2":  dict(dHf=-393.51, S=213.790, A=5.457, B=1.045e-3, C=0.0,       D=-1.157e5),
    "H2O":  dict(dHf=-241.82, S=188.840, A=3.470, B=1.450e-3, C=0.0,       D=0.121e5),
    "CH4":  dict(dHf=-74.87,  S=186.250, A=1.702, B=9.081e-3, C=-2.164e-6, D=0.0),
    "C":    dict(dHf=0.0,     S=5.740,   A=1.771, B=0.771e-3, C=0.0,       D=-0.867e5),
}
T0 = 298.15


def _H(sp, T):
    """H(T) − H(298) ，J/mol。"""
    p = SP[sp]
    return R * (p["A"] * (T - T0)
                + p["B"] / 2 * (T**2 - T0**2)
                + p["C"] / 3 * (T**3 - T0**3)
                - p["D"] * (1 / T - 1 / T0))


def _S(sp, T):
    """S(T) − S(298)，J/mol/K。"""
    p = SP[sp]
    return R * (p["A"] * np.log(T / T0)
                + p["B"] * (T - T0)
                + p["C"] / 2 * (T**2 - T0**2)
                - p["D"] / 2 * (1 / T**2 - 1 / T0**2))


def dG(rxn, T):
    """反應的 ΔG°(T)，J/mol。rxn 是 {物種: 計量數}，產物為正。"""
    dH = sum(v * (SP[s]["dHf"] * 1000 + _H(s, T)) for s, v in rxn.items())
    dS = sum(v * (SP[s]["S"] + _S(s, T)) for s, v in rxn.items())
    return dH - T * dS


WGS = {"CO": -1, "H2O": -1, "CO2": 1, "H2": 1}        # CO + H2O ⇌ CO2 + H2
MET = {"C": -1, "H2": -2, "CH4": 1}                   # C(s) + 2H2 ⇌ CH4


def K(rxn, T):
    return float(np.exp(-dG(rxn, T) / (R * T)))


# ── 生質 ──────────────────────────────────────────────────────
# 木屑的典型元素分析（乾basis、無灰），質量百分比
WOOD = dict(C=49.5, H=6.1, O=44.0)
MW = dict(C=12.011, H=1.008, O=15.999)


def formula(ult=WOOD):
    """把元素分析換成 CH_x O_y 的 x、y。"""
    nC = ult["C"] / MW["C"]
    return ult["H"] / MW["H"] / nC, ult["O"] / MW["O"] / nC


def solve(T_C, ER=0.25, SB=0.0, moisture=0.10, P=1.0, ult=WOOD):
    """算一個操作點。回傳乾基莫耳分率（含 N2）與熱值。

    ER   當量比＝實際供氧 ÷ 完全燃燒所需的氧
    SB   蒸汽／生質質量比（額外送進去的蒸汽，不含原料自帶的水分）
    moisture 原料含水率（濕基質量分率）
    """
    T = T_C + 273.15
    x, y = formula(ult)
    MW_daf = MW["C"] + x * MW["H"] + y * MW["O"]      # 每莫耳 CH_xO_y 的克數

    # 完全燃燒需要的 O2：C → CO2，H → H2O
    m_stoich = 1 + x / 4 - y / 2
    m = ER * m_stoich

    # 進去的水：原料水分 ＋ 外加蒸汽
    w_moist = (moisture / (1 - moisture)) * MW_daf / 18.015
    w_steam = SB * MW_daf / 18.015
    w = w_moist + w_steam

    k1, k2 = K(WGS, T), K(MET, T)

    def eqs(v):
        n1, n4 = v                                     # H2, CH4
        n1 = abs(n1); n4 = min(abs(n4), 0.999)
        # C: 1 = n2 + n3 + n4 ； H: 2w + x = 2n1 + 4n4 + 2n5
        n5 = (2 * w + x - 2 * n1 - 4 * n4) / 2
        # O: w + y + 2m = n2 + 2n3 + n5 ，配合 C 平衡解出 n2、n3
        n3 = (w + y + 2 * m - n5 - (1 - n4))
        n2 = 1 - n4 - n3
        tot = n1 + n2 + n3 + n4 + n5 + 3.76 * m
        e1 = n3 * n1 - k1 * n2 * n5                    # 水煤氣轉化
        e2 = n4 * tot - k2 * n1**2 * P                 # 甲烷化
        return [e1, e2]

    best = None
    for guess in ([0.5, 0.02], [0.8, 0.05], [0.3, 0.001], [1.2, 0.1]):
        sol, info, ok, _ = fsolve(eqs, guess, full_output=True)
        if ok != 1:
            continue
        n1, n4 = abs(sol[0]), min(abs(sol[1]), 0.999)
        n5 = (2 * w + x - 2 * n1 - 4 * n4) / 2
        n3 = (w + y + 2 * m - n5 - (1 - n4))
        n2 = 1 - n4 - n3
        n = dict(H2=n1, CO=n2, CO2=n3, CH4=n4, H2O=n5, N2=3.76 * m)
        if all(v > -1e-9 for v in n.values()):
            best = n
            break
    if best is None:
        return None

    dry = {k: v for k, v in best.items() if k != "H2O"}
    tot = sum(dry.values())
    frac = {k: v / tot for k, v in dry.items()}
    # 乾氣低位熱值，MJ/Nm³（各成分的體積熱值 × 體積分率）
    lhv = (frac["H2"] * 10.79 + frac["CO"] * 12.63 + frac["CH4"] * 35.88)
    return dict(frac={k: round(v, 5) for k, v in frac.items()},
                lhv_MJ_Nm3=round(lhv, 3),
                mol_per_mol_C={k: round(v, 5) for k, v in best.items()})


def selfcheck():
    """熱力學資料有沒有抄錯：兩個教科書定錨點。"""
    dH298 = sum(v * SP[s]["dHf"] for s, v in WGS.items())
    T_K1 = brentq(lambda T: dG(WGS, T), 600, 1600)
    return dict(wgs_dH298_kJ_per_mol=round(dH298, 2),
                wgs_K_equals_1_at_K=round(T_K1, 1),
                wgs_K_at_1000K=round(K(WGS, 1000), 3),
                methanation_K_at_1000K=round(K(MET, 1000), 4))


def main():
    chk = selfcheck()
    print("自我驗證：", chk)
    assert -45 < chk["wgs_dH298_kJ_per_mol"] < -37, "WGS 的 ΔH°298 應該在 −41 kJ/mol 附近"
    assert 1050 < chk["wgs_K_equals_1_at_K"] < 1150, "WGS 的 K＝1 應該落在約 1100 K"

    x, y = formula()
    base = dict(T_C=800, ER=0.25, SB=0.0, moisture=0.10)

    sweeps = {}
    sweeps["T"] = dict(
        zh="氣化溫度", unit="°C", fixed="ER 0.25、S/B 0、含水率 10%",
        xs=[float(v) for v in np.arange(650, 1001, 25)],
        points=[solve(T_C=v, ER=0.25, SB=0.0) for v in np.arange(650, 1001, 25)])
    sweeps["T_steam"] = dict(
        zh="氣化溫度（有送蒸汽）", unit="°C", fixed="ER 0.25、S/B 1.0、含水率 10%",
        xs=[float(v) for v in np.arange(650, 1001, 25)],
        points=[solve(T_C=v, ER=0.25, SB=1.0) for v in np.arange(650, 1001, 25)])
    sweeps["ER"] = dict(
        zh="當量比 ER", unit="—", fixed="800 °C、S/B 0、含水率 10%",
        xs=[round(float(v), 3) for v in np.arange(0.15, 0.451, 0.025)],
        points=[solve(T_C=800, ER=float(v), SB=0.0) for v in np.arange(0.15, 0.451, 0.025)])
    sweeps["SB"] = dict(
        zh="蒸汽／生質比 S/B", unit="kg/kg", fixed="800 °C、ER 0.25、含水率 10%",
        xs=[round(float(v), 3) for v in np.arange(0.0, 1.501, 0.125)],
        points=[solve(T_C=800, ER=0.25, SB=float(v)) for v in np.arange(0.0, 1.501, 0.125)])

    # 趨勢方向：頭尾比較
    trends = {}
    for k, s in sweeps.items():
        a, b = s["points"][0], s["points"][-1]
        trends[k] = {g: dict(start=round(a["frac"][g] * 100, 1),
                             end=round(b["frac"][g] * 100, 1),
                             direction="↑" if b["frac"][g] > a["frac"][g] else "↓")
                     for g in ("H2", "CO", "CO2", "CH4")}
        trends[k]["LHV"] = dict(start=a["lhv_MJ_Nm3"], end=b["lhv_MJ_Nm3"],
                                direction="↑" if b["lhv_MJ_Nm3"] > a["lhv_MJ_Nm3"] else "↓")

    data = dict(
        note="這是我們自己寫的平衡模型，不是 Aspen Plus 的輸出。假設碳全部氣化、"
             "沒有焦油、CH4 是唯一的碳氫化合物——和 RGibbs 的假設一樣。",
        selfcheck=chk,
        biomass=dict(ultimate=WOOD, formula=f"CH{x:.3f}O{y:.3f}",
                     x=round(x, 4), y=round(y, 4)),
        base=base, base_point=solve(**base), sweeps=sweeps, trends=trends)
    (OUT / "equilibrium.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=1), "utf-8")

    b = data["base_point"]
    print(f"基準點（800 °C、ER 0.25）：" +
          "、".join(f"{k} {v*100:.1f}%" for k, v in b["frac"].items()))
    print(f"乾氣低位熱值 {b['lhv_MJ_Nm3']} MJ/Nm³")
    for k, t in trends.items():
        print(k, {g: f"{d['start']}→{d['end']}{d['direction']}" for g, d in t.items()})
    print("寫入 equilibrium.json")


if __name__ == "__main__":
    main()
