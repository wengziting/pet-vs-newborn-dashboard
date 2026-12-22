#!/usr/bin/env python3
"""Cat vs dog structure by county: cat share 2015/2025 and pp change."""
import csv
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
pets = {}
for r in csv.DictReader(open(ROOT / 'data/county_pets_annual.csv')):
    pets[(r['county'], int(r['year']))] = (int(r['dog_registrations']),
                                           int(r['cat_registrations']))
rows = []
for c in sorted({c for c, y in pets}):
    d15, c15 = pets[(c, 2015)]; d25, c25 = pets[(c, 2025)]
    s15 = c15 / (d15 + c15) * 100; s25 = c25 / (d25 + c25) * 100
    rows.append([c, d15, c15, f'{s15:.1f}', d25, c25, f'{s25:.1f}', f'{s25-s15:.1f}'])
rows.sort(key=lambda r: -float(r[6]))
out = ROOT / 'data/county_cat_dog_structure.csv'
with open(out, 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['county','dogs_2015','cats_2015','cat_share_2015_pct',
                'dogs_2025','cats_2025','cat_share_2025_pct','cat_share_change_pp'])
    w.writerows(rows)
print('saved', out)
