"""litscan——文獻掃描工具。用 OpenAlex 的公開 API，不需要金鑰。

為什麼要有這支：人讀文獻的瓶頸不是閱讀速度，是**挑**。一個領域一年幾千篇，
你能讀的是幾十篇。這支工具做的是「挑」那一段：把一個題目的規模、成長、
主要期刊、核心論文、以及最近兩年冒出來的子題目，一次拉出來。

四個子命令
    scan      一個題目的全景：年度成長、主要期刊、主題分布、OA 比例、高被引清單
    snowball  從一篇種子論文滾雪球：它引用誰、誰引用它，取交集找「非讀不可」的核心
    rising    最近 N 年 vs 之前，哪些子主題的佔比在上升（找新興技術用）
    corrections 給一串 DOI，查有沒有更正或撤稿（讓知識不倒退用）

用法
    python -I tools/litscan.py scan "anaerobic digestion machine learning"
    python -I tools/litscan.py scan "ammonia nitrogen constructed wetland" --years 10 --top 20
    python -I tools/litscan.py snowball 10.1016/j.biortech.2021.126433
    python -I tools/litscan.py rising "biogas upgrading" --window 2
    python -I tools/litscan.py corrections 10.1038/s41586-023-06734-w 10.1038/nature14539
    （任何一個都可以加 --json 檔名 把結果存起來）

注意
  - 預設用「標題與摘要」檢索（精準），加 --loose 改成全文檢索（召回高、雜訊多）。
  - OpenAlex 的 count 會隨著資料庫更新而變，同一個查詢不同天跑出來的數字會不一樣。
    要重現就把 --json 的輸出存檔。
"""

from __future__ import annotations

import argparse
import datetime
import json
import sys
import time
from collections import Counter

import re
import unicodedata

import requests

PREFIX = re.compile(r"^\s*(author |publisher |editorial )?(correction|corrigendum|erratum|"
                    r"retraction|retracted article|expression of concern)\s*[:：]?\s*",
                    re.I)


def _words(s: str) -> set[str]:
    s = unicodedata.normalize("NFKD", s or "")
    s = "".join(c for c in s if not unicodedata.combining(c))
    return set(re.findall(r"[a-z0-9]+", s.lower())) - {
        "a", "an", "the", "of", "and", "in", "for", "to", "on", "with", "by"}


def same_paper(orig_title: str, cand_title: str) -> float:
    """候選的更正啟事，標題去掉前綴之後和原文有多像（Jaccard）。

    用 Jaccard 而不是「包含率」，因為短標題（例如「Deep learning」）會被任何
    含那兩個字的標題包含，單向比對會冒出一堆假陽性。
    """
    o = _words(orig_title)
    c = _words(PREFIX.sub("", cand_title or ""))
    if not o or not c:
        return 0.0
    return len(o & c) / len(o | c)


API = "https://api.openalex.org"
MAILTO = "noreply@example.com"
H = {"User-Agent": f"autocollect-litscan/1.0 (mailto:{MAILTO})"}


def get(path: str, **params) -> dict:
    params.setdefault("mailto", MAILTO)
    for attempt in range(4):
        r = requests.get(f"{API}/{path}", headers=H, params=params, timeout=90)
        if r.status_code == 200:
            return r.json()
        if r.status_code == 404:
            return {}
        time.sleep(2 ** attempt)
    r.raise_for_status()
    return {}


def q_filter(query: str, loose: bool, extra: str = "") -> str:
    field = "default.search" if loose else "title_and_abstract.search"
    f = f"{field}:{query}"
    return f + ("," + extra if extra else "")


def fmt_work(w: dict) -> dict:
    loc = (w.get("primary_location") or {}).get("source") or {}
    return dict(
        title=(w.get("title") or "")[:160],
        year=w.get("publication_year"),
        cited=w.get("cited_by_count", 0),
        doi=(w.get("doi") or "").replace("https://doi.org/", "") or None,
        venue=(loc.get("display_name") or "")[:60],
        is_oa=bool((w.get("open_access") or {}).get("is_oa")),
        oa_url=(w.get("open_access") or {}).get("oa_url"),
        type=w.get("type"),
    )


SELECT = ("id,doi,title,publication_year,cited_by_count,open_access,primary_location,"
          "type,referenced_works,cited_by_api_url")


# ── scan ──────────────────────────────────────────────────────
def cmd_scan(a) -> dict:
    f = q_filter(a.query, a.loose)
    total = get("works", filter=f, per_page=1).get("meta", {}).get("count", 0)

    years = {x["key"]: x["count"]
             for x in get("works", filter=f, group_by="publication_year").get("group_by", [])}
    years = {int(k): v for k, v in years.items() if k.isdigit()}
    recent = sorted(years)[-a.years:] if years else []

    venues = [(x["key_display_name"], x["count"])
              for x in get("works", filter=f, group_by="primary_location.source.id")
              .get("group_by", [])[:10]]
    topics = [(x["key_display_name"], x["count"])
              for x in get("works", filter=f, group_by="primary_topic.id")
              .get("group_by", [])[:10]]
    oa = {x["key"]: x["count"]
          for x in get("works", filter=f, group_by="is_oa").get("group_by", [])}

    # 高被引（全期間）與近期高被引（最近 window 年）
    top = [fmt_work(w) for w in get("works", filter=f, sort="cited_by_count:desc",
                                    per_page=a.top, select=SELECT).get("results", [])]
    this_year = max(years) if years else 0
    f_recent = f + f",from_publication_date:{this_year - a.recent_years + 1}-01-01"
    top_recent = [fmt_work(w) for w in get("works", filter=f_recent, sort="cited_by_count:desc",
                                           per_page=a.top, select=SELECT).get("results", [])]

    # 讀不完的算術
    per_year = years.get(this_year - 1, 0) or (sorted(years.values())[-1] if years else 0)
    minutes = a.minutes_per_paper
    out = dict(
        query=a.query, loose=a.loose, total=total,
        years={k: years[k] for k in recent},
        venues=venues, topics=topics,
        oa_true=oa.get("true", 0), oa_false=oa.get("false", 0),
        oa_share=round(oa.get("true", 0) / max(total, 1), 3),
        top_cited=top, top_recent=top_recent,
        triage=dict(
            papers_last_full_year=per_year,
            minutes_per_paper=minutes,
            hours_to_read_all=round(per_year * minutes / 60, 1),
            workdays_to_read_all=round(per_year * minutes / 60 / 8, 1),
            readable_per_year_at_3h_per_week=round(3 * 52 * 60 / minutes),
            share_you_can_read=round(3 * 52 * 60 / minutes / max(per_year, 1), 3),
            readable=bool(3 * 52 * 60 / minutes >= per_year),
        ),
    )
    return out


# ── snowball ──────────────────────────────────────────────────
def cmd_snowball(a) -> dict:
    seed = get(f"works/https://doi.org/{a.doi}", select=SELECT)
    if not seed:
        return dict(error=f"OpenAlex 查不到 {a.doi}")
    refs = seed.get("referenced_works", [])[: a.max_refs]

    # 往回：這篇引用的文獻
    back = []
    for i in range(0, len(refs), 50):
        chunk = "|".join(refs[i:i + 50])
        back += get("works", filter=f"openalex_id:{chunk}", per_page=50,
                    select=SELECT).get("results", [])
    back_sorted = sorted(back, key=lambda w: -w.get("cited_by_count", 0))

    # 往前：引用這篇的文獻
    fwd = get("works", filter=f"cites:{seed['id'].rsplit('/', 1)[-1]}",
              sort="cited_by_count:desc", per_page=a.max_citers,
              select=SELECT).get("results", [])

    # 共被引：引用這篇的那些論文，還一起引用了誰？出現越多次，越可能是這個子領域的核心
    co = Counter()
    for w in fwd[: a.co_sample]:
        for r in (w.get("referenced_works") or []):
            if r != seed["id"]:
                co[r] += 1
    core_ids = [i for i, _ in co.most_common(a.top)]
    core = []
    if core_ids:
        core = get("works", filter="openalex_id:" + "|".join(core_ids), per_page=len(core_ids),
                   select=SELECT).get("results", [])
        cnt = {w["id"]: co[w["id"]] for w in core}
        core = sorted(core, key=lambda w: -cnt.get(w["id"], 0))
    return dict(
        seed=fmt_work(seed), n_references=len(seed.get("referenced_works", [])),
        n_citers=seed.get("cited_by_count", 0),
        backward=[fmt_work(w) for w in back_sorted[: a.top]],
        forward=[fmt_work(w) for w in fwd[: a.top]],
        co_cited_core=[dict(**fmt_work(w), co_count=co[w["id"]]) for w in core],
        note=("共被引核心＝引用種子論文的那些文章，還一起引用了哪些文獻。"
              "出現次數越多，越可能是這個子領域的必讀。"),
    )


# ── rising ────────────────────────────────────────────────────
def cmd_rising(a) -> dict:
    f = q_filter(a.query, a.loose)
    yrs = {int(x["key"]): x["count"]
           for x in get("works", filter=f, group_by="publication_year").get("group_by", [])
           if x["key"].isdigit()}
    if not yrs:
        return dict(error="查不到資料")
    # OpenAlex 會有「出版年標成明年」的紀錄，不要讓它們把窗口拉歪
    this_year = a.as_of or datetime.date.today().year
    newest = min(max(yrs), this_year)
    lo_recent = newest - a.window + 1
    f_recent = f + f",from_publication_date:{lo_recent}-01-01"
    f_before = f + (f",from_publication_date:{lo_recent - a.baseline}-01-01"
                    f",to_publication_date:{lo_recent - 1}-12-31")

    def topics(flt):
        g = get("works", filter=flt, group_by="primary_topic.id").get("group_by", [])
        tot = sum(x["count"] for x in g) or 1
        return {x["key_display_name"]: (x["count"], x["count"] / tot) for x in g}

    rec, bef = topics(f_recent), topics(f_before)
    rows = []
    for name, (c, share) in rec.items():
        c0, share0 = bef.get(name, (0, 0.0))
        if c < a.min_count:
            continue
        rpy, bpy = c / a.window, c0 / a.baseline        # 每年平均，窗長不同才比得了
        rows.append(dict(topic=name, recent_count=c, recent_share=round(share, 4),
                         before_count=c0, before_share=round(share0, 4),
                         share_change=round(share - share0, 4),
                         recent_per_year=round(rpy, 1), before_per_year=round(bpy, 1),
                         rate_ratio=round(rpy / bpy, 2) if bpy else None))
    rows.sort(key=lambda r: -r["share_change"])
    return dict(query=a.query, newest_year=newest,
                recent_window=[lo_recent, newest],
                baseline_window=[lo_recent - a.baseline, lo_recent - 1],
                rising=rows[: a.top], falling=rows[-a.top:][::-1],
                caveat=("佔比上升不等於重要。新主題的基數小，成長率容易很大；"
                        "而且 OpenAlex 的主題分類本身是模型做的，會有錯。"
                        "兩個窗長度不同，所以要看 recent_per_year 與 before_per_year，"
                        "不要直接比 count。最後一年的資料通常還沒收完整。"))


# ── corrections ───────────────────────────────────────────────
def cmd_corrections(a) -> dict:
    out = []
    for doi in a.dois:
        w = get(f"works/https://doi.org/{doi}", select="id,doi,title,publication_year,type")
        rec = dict(doi=doi, found=bool(w), title=(w.get("title") or "")[:110] if w else None,
                   year=w.get("publication_year") if w else None,
                   type=w.get("type") if w else None)
        # 用標題去找「Correction/Retraction + 原標題」的條目
        if w and w.get("title") and len(_words(w["title"])) < 3:
            rec["flags"] = []
            rec["note"] = "標題太短，沒辦法可靠比對更正啟事——請自己到出版社頁面看"
        elif w and w.get("title"):
            t = w["title"][:120]
            hits = get("works", search=f"Correction {t}", per_page=5,
                       select="doi,title,publication_year,type").get("results", [])
            flags = []
            for h in hits:
                ht = h.get("title") or ""
                if not PREFIX.match(ht):
                    continue
                ov = same_paper(w["title"], ht)
                if ov >= 0.7:            # 標題要真的對得上，不然「Deep learning」會命中一堆
                    flags.append(dict(doi=(h.get("doi") or "").replace("https://doi.org/", ""),
                                      title=ht[:110], year=h.get("publication_year"),
                                      title_overlap=round(ov, 2)))
            rec["flags"] = flags
        out.append(rec)
        time.sleep(0.2)
    return dict(results=out,
                note="只查 OpenAlex 標題裡帶 correction／retraction／erratum 的條目，"
                     "會漏掉沒有被這樣命名的更正。要確定請到出版社頁面看。")


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="用 OpenAlex 掃文獻")
    p.add_argument("--json", help="把結果存成 JSON 檔")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("scan", help="一個題目的全景")
    s.add_argument("query")
    s.add_argument("--years", type=int, default=12, help="年度成長看幾年")
    s.add_argument("--top", type=int, default=15)
    s.add_argument("--recent-years", type=int, default=3)
    s.add_argument("--minutes-per-paper", type=int, default=20)
    s.add_argument("--loose", action="store_true", help="改用全文檢索（雜訊多）")
    s.set_defaults(fn=cmd_scan)

    s = sub.add_parser("snowball", help="從一篇種子論文滾雪球")
    s.add_argument("doi")
    s.add_argument("--top", type=int, default=12)
    s.add_argument("--max-refs", type=int, default=150)
    s.add_argument("--max-citers", type=int, default=100)
    s.add_argument("--co-sample", type=int, default=60)
    s.set_defaults(fn=cmd_snowball)

    s = sub.add_parser("rising", help="哪些子主題的佔比在上升")
    s.add_argument("query")
    s.add_argument("--window", type=int, default=3, help="最近幾年算「近期」")
    s.add_argument("--baseline", type=int, default=5, help="往前幾年當基準")
    s.add_argument("--top", type=int, default=10)
    s.add_argument("--min-count", type=int, default=10)
    s.add_argument("--as-of", type=int, default=None, help="把哪一年當「今年」（預設系統年份）")
    s.add_argument("--loose", action="store_true")
    s.set_defaults(fn=cmd_rising)

    s = sub.add_parser("corrections", help="查一串 DOI 有沒有更正或撤稿")
    s.add_argument("dois", nargs="+")
    s.set_defaults(fn=cmd_corrections)

    a = p.parse_args(argv)
    res = a.fn(a)
    if a.json:
        with open(a.json, "w", encoding="utf-8") as fh:
            json.dump(res, fh, ensure_ascii=False, indent=1)
        print(f"完整結果寫入 {a.json}")
    summarise(a.cmd, res)
    return 0


def summarise(cmd: str, d: dict) -> None:
    """印出人看得懂的摘要。完整資料請用 --json。"""
    if d.get("error"):
        print("錯誤：", d["error"])
        return
    if cmd == "scan":
        t = d["triage"]
        print(f'\n題目「{d["query"]}」：共 {d["total"]} 篇，開放取用 {d["oa_share"]:.0%}')
        ys = d["years"]
        print("年度：", "  ".join(f"{k}:{v}" for k, v in sorted(ys.items())[-8:]))
        print(f'\n讀不完的算術：最近一個完整年度 {t["papers_last_full_year"]} 篇，'
              f'每篇 {t["minutes_per_paper"]} 分鐘全部讀完要 {t["hours_to_read_all"]} 小時'
              f'（{t["workdays_to_read_all"]} 個工作天）。')
        if t["readable"]:
            print(f'  每週讀 3 小時一年讀得完 {t["readable_per_year_at_3h_per_week"]} 篇——'
                  f'**這個題目小到你讀得完**，可以考慮做系統性回顧。')
        else:
            print(f'  每週讀 3 小時，一年讀得完 {t["readable_per_year_at_3h_per_week"]} 篇，'
                  f'佔 {t["share_you_can_read"]:.1%}。所以重點是挑，不是讀快。')
        print("\n主要期刊：", "、".join(f"{n}({c})" for n, c in d["venues"][:5]))
        print("主要主題：", "、".join(f"{n}({c})" for n, c in d["topics"][:4]))
        print("\n歷來高被引：")
        for w in d["top_cited"][:6]:
            print(f'  {w["cited"]:>6} 次 | {w["year"]} | {"OA" if w["is_oa"] else "付費"} | {w["title"][:72]}')
        print("近 3 年高被引：")
        for w in d["top_recent"][:6]:
            print(f'  {w["cited"]:>6} 次 | {w["year"]} | {"OA" if w["is_oa"] else "付費"} | {w["title"][:72]}')
    elif cmd == "snowball":
        s0 = d["seed"]
        print(f'\n種子：{s0["title"][:80]}（{s0["year"]}，被引 {s0["cited"]}）')
        print(f'  它引用 {d["n_references"]} 篇，被 {d["n_citers"]} 篇引用')
        print("\n往回（它引用的，按被引排序）：")
        for w in d["backward"][:6]:
            print(f'  {w["cited"]:>6} 次 | {w["year"]} | {w["title"][:72]}')
        print("往前（引用它的，按被引排序）：")
        for w in d["forward"][:6]:
            print(f'  {w["cited"]:>6} 次 | {w["year"]} | {w["title"][:72]}')
        print("\n共被引核心（引用它的那些文章，還一起引用了誰）：")
        for w in d["co_cited_core"][:8]:
            print(f'  {w["co_count"]:>3} 次共同引用 | {w["year"]} | {w["title"][:66]}')
    elif cmd == "rising":
        print(f'\n題目「{d["query"]}」：近期 {d["recent_window"]} vs 基準 {d["baseline_window"]}')
        print("\n佔比上升：")
        for r in d["rising"]:
            print(f'  +{r["share_change"]*100:5.2f}pp | 每年 {r["before_per_year"]:>6.1f} → '
                  f'{r["recent_per_year"]:>6.1f} 篇（×{r["rate_ratio"]}） | {r["topic"][:52]}')
        print("佔比下降：")
        for r in d["falling"][:5]:
            print(f'  {r["share_change"]*100:6.2f}pp | 每年 {r["before_per_year"]:>6.1f} → '
                  f'{r["recent_per_year"]:>6.1f} 篇 | {r["topic"][:52]}')
        print("\n注意：", d["caveat"])
    elif cmd == "corrections":
        for r in d["results"]:
            flags = r.get("flags") or []
            mark = "⚠ 有更正／撤稿疑慮" if flags else ("✓ 沒查到更正" if r["found"] else "? 查不到這個 DOI")
            print(f'{mark} | {r["doi"]} | {(r.get("title") or "")[:70]}')
            for f in flags:
                print(f'    → {f["year"]} {f["title"][:80]}  ({f["doi"]})')
        print("\n注意：", d["note"])


if __name__ == "__main__":
    sys.exit(main())
