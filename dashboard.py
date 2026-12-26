"""Build the customer churn dashboard image from customers.csv.

Run:  python dashboard.py      ->  dashboard.png (1600x900)
"""
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import matplotlib.ticker as mtick

BG = "#0D1117"
PANEL = "#161B22"
BORDER = "#30363D"
TEXT = "#E6EDF3"
MUTED = "#8B949E"
BLUE = "#58A6FF"
GREEN = "#3FB950"
AMBER = "#D29922"
RED = "#F85149"
PURPLE = "#A371F7"
GRID = "#21262D"

df = pd.read_csv("customers.csv")

customers = len(df)
churned = int(df["churned"].sum())
churn_rate = churned / customers * 100
retained = customers - churned
revenue_at_risk = df.loc[df["churned"] == 1, "monthly_fee"].sum()
mrr = df["monthly_fee"].sum()

bands = [0, 6, 12, 24, 10_000]
labels = ["1-6 months", "7-12 months", "13-24 months", "25+ months"]
df["tenure_band"] = pd.cut(df["tenure_months"], bins=bands, labels=labels, include_lowest=True)
by_band = df.groupby("tenure_band", observed=True)["churned"].agg(["mean", "sum", "count"])
by_band["rate"] = by_band["mean"] * 100

SHORT = {
    "Too expensive": "Price",
    "Switched to a competitor": "Competitor",
    "Missing features I need": "Missing features",
    "Too hard to use": "Too hard to use",
    "No longer needed": "No longer needed",
    "Poor support experience": "Support",
}
reasons = (df[df["churned"] == 1]["churn_reason"].value_counts().sort_values())
reason_share = reasons / churned * 100
reason_share.index = [SHORT.get(i, i) for i in reason_share.index]

max_month = 24
retention = pd.Series(
    {m: (df["tenure_months"] >= m).sum() / customers * 100 for m in range(1, max_month + 1)}
)

fig = plt.figure(figsize=(16, 9), dpi=100)
fig.patch.set_facecolor(BG)

fig.text(0.045, 0.945, "Customer churn", fontsize=27, fontweight="bold", color=TEXT)
fig.text(0.045, 0.905,
         f"Sample data  ·  {customers:,} invented subscription customers  ·  signups 2024-2025  ·  currency: EGP per month",
         fontsize=11, color=MUTED)
fig.text(0.955, 0.945, "Retention & risk", fontsize=13, color=MUTED, ha="right")

kpis = [
    ("Churn rate", f"{churn_rate:,.1f}%", RED, f"{churned:,} of {customers:,} customers"),
    ("Customers retained", f"{retained:,}", GREEN, f"{100 - churn_rate:,.1f}% of the base"),
    ("Revenue at risk", f"EGP {revenue_at_risk/1e3:,.0f}K", AMBER,
     f"{revenue_at_risk/mrr*100:,.1f}% of monthly recurring revenue"),
    ("Highest churn band", by_band["rate"].idxmax(), PURPLE,
     f"{by_band['rate'].max():,.1f}% in {by_band['rate'].idxmax()}"),
]

tile_y, tile_h, tile_w, gap = 0.665, 0.145, 0.2155, 0.0145
for i, (label, value, colour, sub) in enumerate(kpis):
    x = 0.045 + i * (tile_w + gap)
    fig.patches.append(FancyBboxPatch((x, tile_y), tile_w, tile_h,
                                      boxstyle="round,pad=0.004,rounding_size=0.012",
                                      linewidth=1, edgecolor=BORDER, facecolor=PANEL,
                                      transform=fig.transFigure, zorder=1))
    fig.text(x + 0.016, tile_y + tile_h - 0.038, label, fontsize=10.5, color=MUTED, zorder=2)
    fig.text(x + 0.016, tile_y + 0.048, value, fontsize=23, fontweight="bold", color=colour, zorder=2)
    fig.text(x + 0.016, tile_y + 0.016, sub, fontsize=9.5, color=MUTED, zorder=2)

def panel(ax, title):
    ax.set_facecolor(PANEL)
    for spine in ax.spines.values():
        spine.set_color(BORDER)
    ax.tick_params(colors=MUTED, labelsize=9.5, length=0)
    ax.set_title(title, color=TEXT, fontsize=13, loc="left", pad=12)
    ax.grid(axis="y", color=GRID, linewidth=0.9)
    ax.set_axisbelow(True)

# churn rate by tenure band
ax1 = fig.add_axes([0.045, 0.075, 0.29, 0.505])
panel(ax1, "Churn rate by tenure")
bars = ax1.bar(by_band.index.astype(str), by_band["rate"], color=BLUE, width=0.58)
bars[by_band["rate"].values.argmax()].set_color(RED)
ax1.set_ylim(0, max(by_band["rate"]) * 1.28)
ax1.yaxis.set_major_formatter(mtick.FuncFormatter(lambda v, _: f"{v:.0f}%"))
for x, (rate, count) in enumerate(zip(by_band["rate"], by_band["count"])):
    ax1.text(x, rate + max(by_band["rate"]) * 0.03, f"{rate:.1f}%", ha="center",
             color=TEXT, fontsize=10, fontweight="bold")
    ax1.text(x, rate + max(by_band["rate"]) * 0.10, f"n={count:,}", ha="center",
             color=MUTED, fontsize=8.5)
ax1.tick_params(axis="x", labelsize=9)

# retention curve
ax2 = fig.add_axes([0.375, 0.075, 0.27, 0.505])
panel(ax2, "Retention curve")
ax2.plot(retention.index, retention.values, color=GREEN, linewidth=2.4)
ax2.fill_between(retention.index, retention.values, color=GREEN, alpha=0.12)
ax2.set_ylim(0, 105)
ax2.set_xlim(1, max_month)
ax2.yaxis.set_major_formatter(mtick.FuncFormatter(lambda v, _: f"{v:.0f}%"))
ax2.set_xlabel("months since signup", color=MUTED, fontsize=9.5)
for m in (6, 12, 24):
    ax2.plot([m], [retention[m]], "o", color=GREEN, markersize=5,
             markeredgecolor=BG, markeredgewidth=1.2)
    ax2.annotate(f"{retention[m]:.0f}% at {m}m", xy=(m, retention[m]), xytext=(-8, 14),
                 textcoords="offset points", color=TEXT, fontsize=9, ha="right")

# churn reasons
ax3 = fig.add_axes([0.745, 0.075, 0.21, 0.505])
panel(ax3, "Why customers leave")
ax3.barh(reason_share.index, reason_share.values, color=AMBER, height=0.6)
ax3.set_xticks([])
ax3.grid(False)
ax3.set_xlim(0, reason_share.max() * 1.28)
for y, (name, share) in enumerate(reason_share.items()):
    ax3.text(share + reason_share.max() * 0.03, y, f"{share:.0f}%", va="center",
             color=TEXT, fontsize=9.5)
ax3.tick_params(axis="y", labelsize=9.5)
ax3.set_xlim(0, reason_share.max() * 1.30)

fig.text(0.045, 0.025,
         "Built with Python (pandas, matplotlib) from customers.csv  ·  all figures are synthetic",
         fontsize=9.5, color=MUTED)

fig.savefig("dashboard.png", facecolor=BG, dpi=100)
print(f"churn rate {churn_rate:.2f}% ({churned}/{customers}) | revenue at risk {revenue_at_risk:,.0f} EGP/month")
print("by band:", ", ".join(f"{k} {v:.1f}%" for k, v in by_band["rate"].items()))
print("retention:", ", ".join(f"m{m} {retention[m]:.0f}%" for m in (3, 6, 12, 18, 24)))
print("reasons:", ", ".join(f"{k} {v:.1f}%" for k, v in reason_share.sort_values(ascending=False).items()))
