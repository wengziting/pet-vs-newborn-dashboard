#!/usr/bin/env python3
"""Inject county annual data into index.html between DATA markers.

Reads data/county_pets_annual.csv + data/county_births_annual.csv,
builds REGIONS = {全國: [[year,dog,cat,births],...], 縣市: [...]}.
Also reads data/county_2025_quadrant.csv and injects QUAD (bubble chart:
[ county, crude_birth_rate, pet_registrations_per_1000, midyear_population,
pet_birth_ratio ]) plus QUAD_AVG = [national crude birth rate, national
pet registrations per 1000] between QUAD markers.
"""
import csv
import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COUNTIES = ["新北市", "臺北市", "臺中市", "臺南市", "高雄市", "桃園市", "宜蘭縣",
            "新竹縣", "苗栗縣", "彰化縣", "南投縣", "雲林縣", "嘉義縣", "屏東縣",
            "臺東縣", "花蓮縣", "澎湖縣", "基隆市", "新竹市", "嘉義市", "金門縣", "連江縣"]


def main():
    pets = {}
    for r in csv.DictReader(open(ROOT / "data/county_pets_annual.csv")):
        pets[(int(r["year"]), r["county"])] = (int(r["dog_registrations"]), int(r["cat_registrations"]))
    births = {}
    for r in csv.DictReader(open(ROOT / "data/county_births_annual.csv")):
        births[(int(r["year"]), r["county"])] = int(r["births"])
    years = sorted({y for y, _ in pets})
    regions = {}
    national = []
    for y in years:
        d = sum(pets[(y, c)][0] for c in COUNTIES)
        c_ = sum(pets[(y, c)][1] for c in COUNTIES)
        b = sum(births[(y, c)] for c in COUNTIES)
        national.append([y, d, c_, b])
    regions["全國"] = national
    for county in COUNTIES:
        regions[county] = [[y, pets[(y, county)][0], pets[(y, county)][1], births[(y, county)]]
                           for y in years]
    html_path = ROOT / "index.html"
    html = html_path.read_text()
    payload = "const REGIONS=" + json.dumps(regions, ensure_ascii=False, separators=(",", ":")) + ";"
    new, n = re.subn(r"//DATA-START.*?//DATA-END",
                     "//DATA-START\n" + payload + "\n//DATA-END", html, flags=re.S)
    assert n == 1, "DATA markers not found"

    quad = []
    total_pop = total_births = total_pets = 0
    for r in csv.DictReader(open(ROOT / "data/county_2025_quadrant.csv")):
        quad.append([r["county"], float(r["crude_birth_rate_per_1000"]),
                     float(r["pet_registrations_per_1000"]),
                     int(r["midyear_population"]), float(r["pet_birth_ratio"])])
        total_pop += int(r["midyear_population"])
        total_births += int(r["births"])
        total_pets += int(r["pets"])
    assert len(quad) == 22, len(quad)
    quad_avg = [round(total_births / total_pop * 1000, 3),
                round(total_pets / total_pop * 1000, 3)]
    payload = ("const QUAD=" + json.dumps(quad, ensure_ascii=False, separators=(",", ":")) + ";\n"
               "const QUAD_AVG=" + json.dumps(quad_avg) + ";")
    new, n = re.subn(r"//QUAD-START.*?//QUAD-END",
                     "//QUAD-START\n" + payload + "\n//QUAD-END", new, flags=re.S)
    assert n == 1, "QUAD markers not found"
    html_path.write_text(new)
    print("injected", len(regions), "regions,", years[0], "-", years[-1],
          "; quadrant", len(quad), "counties, avg", quad_avg)


if __name__ == "__main__":
    main()
