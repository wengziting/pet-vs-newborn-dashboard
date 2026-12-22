#!/usr/bin/env python3
"""Fetch county births 2017-2025 from RIS open API (monthly village data).

2017: ODRP003, 2018-2025: ODRP012. Sums birth_total by county (site_id prefix)
over 12 months. Output: data/county_births_annual.csv
"""
import csv
import json
import urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
COUNTIES = ["新北市", "臺北市", "臺中市", "臺南市", "高雄市", "桃園市", "宜蘭縣",
            "新竹縣", "苗栗縣", "彰化縣", "南投縣", "雲林縣", "嘉義縣", "屏東縣",
            "臺東縣", "花蓮縣", "澎湖縣", "基隆市", "新竹市", "嘉義市", "金門縣", "連江縣"]


def fetch_month(args):
    year, month = args
    roc = year - 1911
    cache = BASE / "data" / ".births_cache" / f"{year}-{month:02d}.json"
    if cache.exists():
        return year, defaultdict(int, json.loads(cache.read_text()))
    datasets = ["ODRP003"] if year == 2017 else ["ODRP012", "ODRP060", "ODRP010"]
    last_err = None
    for ds in datasets:
        totals = defaultdict(int)
        page = 1
        ok = True
        while True:
            url = f"https://www.ris.gov.tw/rs-opendata/api/v1/datastore/{ds}/{roc}{month:02d}?page={page}"
            for attempt in range(6):
                try:
                    with urllib.request.urlopen(url, timeout=60) as r:
                        d = json.load(r)
                    break
                except Exception:
                    if attempt == 5:
                        raise
                    import time
                    time.sleep(5 * (attempt + 1))
            if d.get("responseCode") != "OD-0101-S":
                last_err = f"{ds} {year}-{month}: {d.get('responseMessage')}"
                ok = False
                break
            for row in d["responseData"]:
                site = row.get("site_id") or row.get("區域別")
                births = row.get("birth_total") or row.get("出生數")
                totals[site[:3]] += int(births)
            if page >= int(d["totalPage"]):
                break
            page += 1
        if ok:
            cache.parent.mkdir(parents=True, exist_ok=True)
            cache.write_text(json.dumps(dict(totals), ensure_ascii=False))
            return year, totals
    raise RuntimeError(last_err)


def main():
    jobs = [(y, m) for y in range(2017, 2026) for m in range(1, 13)]
    annual = defaultdict(lambda: defaultdict(int))
    missing = []
    with ThreadPoolExecutor(max_workers=2) as ex:
        futures = {ex.submit(fetch_month, j): j for j in jobs}
        for fut, (year, month) in futures.items():
            try:
                y, totals = fut.result()
            except Exception as e:
                missing.append((year, month, str(e)))
                print("MISSING", year, month, e, flush=True)
                continue
            for county, v in totals.items():
                annual[y][county] += v
    print("missing months:", missing)
    out = BASE / "data" / "county_births_annual.csv"
    with open(out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["year", "county", "births"])
        for year in sorted(annual):
            total = 0
            for county in COUNTIES:
                v = annual[year][county]
                total += v
                w.writerow([year, county, v])
            print(year, "total", total)
    print("saved", out)


if __name__ == "__main__":
    main()
