#!/usr/bin/env python3
"""Numerator vs denominator decomposition 2015->2025 by county (total mode).
Log decomposition: ln(ratio growth)=ln(registration factor)-ln(birth factor)."""
import csv, math
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
pets={};births={}
for r in csv.DictReader(open(ROOT/'data/county_pets_annual.csv')):
    pets[(r['county'],int(r['year']))]=int(r['dog_registrations'])+int(r['cat_registrations'])
for r in csv.DictReader(open(ROOT/'data/county_births_annual.csv')):
    births[(r['county'],int(r['year']))]=int(r['births'])
rows=[]
for c in sorted({c for c,y in pets}):
    reg=pets[(c,2025)]/pets[(c,2015)]; bir=births[(c,2025)]/births[(c,2015)]
    lr,lb=math.log(reg),-math.log(bir); tot=lr+lb
    rows.append([c,f'{(reg-1)*100:.1f}',f'{(bir-1)*100:.1f}',f'{reg/bir:.3f}',
                 f'{lr/tot*100:.1f}',f'{lb/tot*100:.1f}'])
rows.sort(key=lambda r:-float(r[3]))
out=ROOT/'data/county_decomposition.csv'
with open(out,'w',newline='') as f:
    w=csv.writer(f)
    w.writerow(['county','registrations_change_pct','births_change_pct','ratio_growth_multiple',
                'registration_contribution_pct','birth_decline_contribution_pct'])
    w.writerows(rows)
print('saved',out)
