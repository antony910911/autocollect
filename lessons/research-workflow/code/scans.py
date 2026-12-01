"""用 tools/litscan.py 對使用者的三條研究線各跑一次掃描，結果存成 JSON 給章節與圖用。

為什麼不把數字寫死：因為 OpenAlex 的 count 每天都在變。把執行日期一起存下來，
章節就能誠實寫「某年某月查的」，之後重跑也看得出變了多少。

執行：python lessons/research-workflow/code/scans.py
     python lessons/research-workflow/code/scans.py --skip-network   # 只重算衍生數字
"""

from __future__ import annotations

import argparse
import datetime
import json
import sys
import types
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import litscan  # noqa: E402

# 三條研究線各一個題目，外加兩個「掃新技術」的題目
SCANS = [
    dict(key="ad_ml", zh="沼氣廠 × 機器學習", query="anaerobic digestion machine learning"),
    dict(key="cw_nh4", zh="人工濕地 × 氨氮", query="ammonia nitrogen removal constructed wetland"),
    dict(key="rhoto", zh="紅酵母", query="Rhodotorula toruloides"),
    # 兩個大領域當對照：看「讀得完」和「讀不完」差在哪
    dict(key="renewable", zh="再生能源（整個領域）", query="renewable energy"),
    dict(key="ml", zh="機器學習（整個領域）", query="machine learning"),
]
RISING = [
    dict(key="biogas", zh="沼氣", query="biogas"),
    dict(key="green_h2", zh="綠氫", query="green hydrogen production"),
]
SEED = dict(key="ad_ml_seed", doi="10.1016/j.biortech.2021.126433",
            zh="沼氣 × 機器學習的一篇回顧")


def ns(**kw):
    return types.SimpleNamespace(**kw)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-network", action="store_true")
    a = ap.parse_args()
    f = OUT / "scans.json"
    if a.skip_network and f.exists():
        d = json.loads(f.read_text("utf-8"))
    else:
        d = dict(run_date=datetime.date.today().isoformat(), scans={}, rising={}, snowball={})
        for s in SCANS:
            print("掃描：", s["query"], flush=True)
            d["scans"][s["key"]] = dict(zh=s["zh"], **litscan.cmd_scan(ns(
                query=s["query"], years=12, top=12, recent_years=3,
                minutes_per_paper=20, loose=False)))
        for s in RISING:
            print("趨勢：", s["query"], flush=True)
            d["rising"][s["key"]] = dict(zh=s["zh"], **litscan.cmd_rising(ns(
                query=s["query"], window=3, baseline=5, top=8, min_count=10,
                as_of=datetime.date.today().year, loose=False)))
        print("滾雪球：", SEED["doi"], flush=True)
        d["snowball"][SEED["key"]] = dict(zh=SEED["zh"], **litscan.cmd_snowball(ns(
            doi=SEED["doi"], top=10, max_refs=150, max_citers=100, co_sample=60)))

    # 衍生：三個題目的「讀不完」對照
    rows = []
    for k, s in d["scans"].items():
        t = s["triage"]
        rows.append(dict(key=k, zh=s["zh"], total=s["total"],
                         per_year=t["papers_last_full_year"],
                         hours=t["hours_to_read_all"],
                         readable=t["readable"],
                         share=t["share_you_can_read"],
                         oa_share=s["oa_share"]))
    d["compare"] = sorted(rows, key=lambda r: -r["per_year"])
    f.write_text(json.dumps(d, ensure_ascii=False, indent=1), "utf-8")
    print(f"\n寫入 {f}（查詢日期 {d['run_date']}）")
    for r in d["compare"]:
        tag = "讀得完" if r["readable"] else f'只讀得到 {r["share"]:.1%}'
        print(f'  {r["zh"]:<16} 共 {r["total"]:>6} 篇｜最近一年 {r["per_year"]:>4} 篇｜'
              f'全讀要 {r["hours"]:>6} 小時｜{tag}｜OA {r["oa_share"]:.0%}')
    return 0


if __name__ == "__main__":
    sys.exit(main())
