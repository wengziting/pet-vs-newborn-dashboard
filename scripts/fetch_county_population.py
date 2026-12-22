#!/usr/bin/env python3
"""Fetch 2025 county population from RIS open API and build quadrant data.

Population: ODRP014 (village household/population), people_total summed by
county (site_id prefix). Midyear = end of June 2025 (11406), used as the
denominator for crude birth rate and pet registrations per 1,000 people;
year-end (11412) is kept for cross-checking.

Outputs:
  data/county_population_2025.csv
  data/county_2025_quadrant.csv  (merged with county_2025_ranking.csv)
"""
import csv
import json
import time
import urllib.request
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COUNTIES = ["新北市", "臺北市", "臺中市", "臺南市", "高雄市", "桃園市", "宜蘭縣",
            "新竹縣", "苗栗縣", "彰化縣", "南投縣", "雲林縣", "嘉義縣", "屏東縣",
            "臺東縣", "花蓮縣", "澎湖縣", "基隆市", "新竹市", "嘉義市", "金門縣", "連江縣"]


def fetch_population(yyyymm):
    totals = defaultdict(int)
    page = 1
    while True:
        url = f"https://www.ris.gov.tw/rs-opendata/api/v1/datastore/ODRP014/{yyyymm}?page={page}"
        for attempt in range(6):
            try:
                with urllib.request.urlopen(url, timeout=60) as r:
                    d = json.load(r)
                break
            except Exception:
                if attempt == 5:
                    raise
                time.sleep(5 * (attempt + 1))
        assert d.get("responseCode") == "OD-0101-S", d.get("responseMessage")
        for row in d["responseData"]:
            totals[row["site_id"][:3]] += int(row["people_total"])
        if page >= int(d["totalPage"]):
            break
        page += 1
    assert set(totals) == set(COUNTIES), set(totals) ^ set(COUNTIES)
    return totals


def ranking_path():
    for p in [ROOT / "data/county_2025_ranking.csv", ROOT / "county_2025_ranking.csv"]:
        if p.exists():
            return p
    raise FileNotFoundError("county_2025_ranking.csv")


def main():
    mid = fetch_population("11406")
    end = fetch_population("11412")
    print("midyear total", sum(mid.values()), "year-end total", sum(end.values()))
    data_dir = ROOT / "data"
    data_dir.mkdir(exist_ok=True)
    with open(data_dir / "county_population_2025.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["county", "midyear_population_2025_06", "yearend_population_2025_12"])
        for c in COUNTIES:
            w.writerow([c, mid[c], end[c]])

    ranking = {r["county"]: r for r in csv.DictReader(open(ranking_path()))}
    total_pop = sum(mid.values())
    total_births = sum(int(ranking[c]["births"]) for c in COUNTIES)
    total_pets = sum(int(ranking[c]["pets"]) for c in COUNTIES)
    avg_cbr = total_births / total_pop * 1000
    avg_pet = total_pets / total_pop * 1000
    print(f"national avg crude birth rate {avg_cbr:.3f}, pet registrations/1000 {avg_pet:.3f}")

    def quadrant(cbr, pet_rate):
        if cbr < avg_cbr and pet_rate >= avg_pet:
            return "少子化又愛養"
        if cbr >= avg_cbr and pet_rate >= avg_pet:
            return "真的愛養"
        if cbr < avg_cbr and pet_rate < avg_pet:
            return "單純少子化"
        return "小孩多毛孩少"

    with open(data_dir / "county_2025_quadrant.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["county", "midyear_population", "births", "pets",
                    "crude_birth_rate_per_1000", "pet_registrations_per_1000",
                    "pet_birth_ratio", "quadrant"])
        for c in COUNTIES:
            pop = mid[c]
            births = int(ranking[c]["births"])
            pets = int(ranking[c]["pets"])
            cbr = births / pop * 1000
            pet_rate = pets / pop * 1000
            w.writerow([c, pop, births, pets, f"{cbr:.3f}", f"{pet_rate:.3f}",
                        f"{pets / births:.3f}", quadrant(cbr, pet_rate)])
    print("saved", data_dir / "county_population_2025.csv")
    print("saved", data_dir / "county_2025_quadrant.csv")


if __name__ == "__main__":
    main()
