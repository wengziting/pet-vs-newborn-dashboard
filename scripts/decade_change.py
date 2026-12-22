#!/usr/bin/env python3
"""County decade change 2015 vs 2025: pet/birth ratio slope + crossover years.

Reads data/county_pets_annual.csv + data/county_births_annual.csv.
Writes data/county_decade_change.csv sorted by ratio growth multiple.
Crossover year is the first year in 2015-2025 with registrations > births;
2015 means already above 1 when the series starts (crossed in or before 2015).
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COUNTIES = ["新北市", "臺北市", "臺中市", "臺南市", "高雄市", "桃園市", "宜蘭縣",
            "新竹縣", "苗栗縣", "彰化縣", "南投縣", "雲林縣", "嘉義縣", "屏東縣",
            "臺東縣", "花蓮縣", "澎湖縣", "基隆市", "新竹市", "嘉義市", "金門縣", "連江縣"]


def load(name):
    for p in [ROOT / "data" / name, ROOT / name]:
        if p.exists():
            return list(csv.DictReader(open(p)))
    raise FileNotFoundError(name)


def main():
    pets, births = {}, {}
    for r in load("county_pets_annual.csv"):
        pets[(r["county"], int(r["year"]))] = (int(r["dog_registrations"]),
                                               int(r["cat_registrations"]))
    for r in load("county_births_annual.csv"):
        births[(r["county"], int(r["year"]))] = int(r["births"])

    rows = []
    for c in COUNTIES:
        ratio = {y: sum(pets[(c, y)]) / births[(c, y)] for y in range(2015, 2026)}
        cross = next((y for y in range(2015, 2026)
                      if sum(pets[(c, y)]) > births[(c, y)]), None)
        cat_cross = next((y for y in range(2015, 2026)
                          if pets[(c, y)][1] > births[(c, y)]), None)
        rows.append([c, cross, cat_cross, f"{ratio[2015]:.3f}", f"{ratio[2025]:.3f}",
                     f"{ratio[2025] / ratio[2015]:.3f}", f"{ratio[2025] - ratio[2015]:.3f}"])
    rows.sort(key=lambda r: -float(r[5]))

    out = ROOT / "data" / "county_decade_change.csv"
    out.parent.mkdir(exist_ok=True)
    with open(out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["county", "crossover_year", "cat_only_crossover_year",
                    "ratio_2015", "ratio_2025", "growth_multiple", "ratio_increase"])
        w.writerows(rows)
    for r in rows:
        print(r)
    print("saved", out)


if __name__ == "__main__":
    main()
