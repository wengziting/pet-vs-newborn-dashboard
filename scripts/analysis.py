"""Pet registrations vs newborn births, Taiwan 2015-2025.

Sources:
- Dog/cat new registrations: Ministry of Agriculture pet registration
  public query (pet.gov.tw/Web/O302.aspx), queried 2026-12-22.
  Registration count (A) = animals completing registration in the period,
  by owner's household-registration county.
- Births: Ministry of the Interior household registration statistics
  (annual registered births).
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

BASE = Path(__file__).parent
plt.rcParams["font.family"] = ["Noto Sans CJK TC", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

df = pd.read_csv(BASE / "data" / "annual.csv")
df["pets"] = df["dog_registrations"] + df["cat_registrations"]
df["pet_birth_ratio"] = df["pets"] / df["births"]
df["cat_birth_ratio"] = df["cat_registrations"] / df["births"]
df.to_csv(BASE / "annual_with_ratios.csv", index=False)
print(df.to_string(index=False))

crossover = df.loc[df["pets"] > df["births"], "year"].min()
cat_crossover = df.loc[df["cat_registrations"] > df["births"], "year"].min()
print(f"\npets > births from: {crossover}")
print(f"cats alone > births from: {cat_crossover}")
print(f"2025 ratio: {df.iloc[-1]['pet_birth_ratio']:.2f}")

fig, ax = plt.subplots(figsize=(9, 5))
ax.plot(df["year"], df["pets"] / 10000, marker="o", label="犬貓新登記合計")
ax.plot(df["year"], df["births"] / 10000, marker="s", label="新生兒出生數")
ax.plot(df["year"], df["cat_registrations"] / 10000, marker="^", linestyle="--", label="貓新登記")
ax.plot(df["year"], df["dog_registrations"] / 10000, marker="v", linestyle="--", label="狗新登記")
ax.axvline(crossover, color="gray", linestyle=":", linewidth=1)
ax.annotate(f"交叉點 {crossover}", (crossover, 20), textcoords="offset points", xytext=(6, 0))
ax.set_xlabel("年")
ax.set_ylabel("萬（隻／人）")
ax.set_title("台灣寵物新登記 vs 新生兒出生數（2015–2025）")
ax.legend()
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(BASE / "trend.png", dpi=200)
print("saved trend.png")
