"""2025 county ranking: pet registrations per newborn, Taiwan."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

BASE = Path(__file__).parent
plt.rcParams["font.family"] = ["Noto Sans CJK TC", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

pets = pd.read_csv(BASE / "data" / "county_2025_pets.csv")
births = pd.read_csv(BASE / "data" / "county_2025_births.csv")
assert births["births"].sum() == 107812, births["births"].sum()

df = pets.merge(births, on="county", validate="one_to_one")
df["pets"] = df["dog_registrations"] + df["cat_registrations"]
df["pet_birth_ratio"] = df["pets"] / df["births"]
df["cat_birth_ratio"] = df["cat_registrations"] / df["births"]
df = df.sort_values("pet_birth_ratio", ascending=False).reset_index(drop=True)
df.insert(0, "rank", range(1, len(df) + 1))
df.to_csv(BASE / "county_2025_ranking.csv", index=False)
print(df.round(2).to_string(index=False))
print("\nnational ratio:", round(df["pets"].sum() / df["births"].sum(), 2))

plot = df.sort_values("pet_birth_ratio")
colors = ["#d62728" if c == "金門縣" else "#4C78A8" for c in plot["county"]]
fig, ax = plt.subplots(figsize=(9, 7))
ax.barh(plot["county"], plot["pet_birth_ratio"], color=colors)
ax.axvline(2.38, color="gray", linestyle="--", linewidth=1, label="全國 2.38")
for y, v in enumerate(plot["pet_birth_ratio"]):
    ax.text(v + 0.05, y, f"{v:.2f}", va="center", fontsize=9)
ax.set_xlabel("2025 年犬貓新登記數 ÷ 新生兒出生數")
ax.set_title("各縣市毛孩／新生兒比（2025）")
ax.set_xlim(0, plot["pet_birth_ratio"].max() * 1.15)
ax.legend()
ax.grid(axis="x", alpha=0.3)
fig.tight_layout()
fig.savefig(BASE / "county_ranking.png", dpi=200)
print("saved county_ranking.png")
