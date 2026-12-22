#!/usr/bin/env python3
"""Inject county annual data into index.html between DATA markers.

Reads data/county_pets_annual.csv + data/county_births_annual.csv,
builds REGIONS = {全國: [[year,dog,cat,births],...], 縣市: [...]}.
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
    html_path.write_text(new)
    print("injected", len(regions), "regions,", years[0], "-", years[-1])


if __name__ == "__main__":
    main()
