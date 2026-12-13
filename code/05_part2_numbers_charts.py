"""Part 2: top-15% business case numbers and charts.

Uses output/p.pkl from Part 1 (2020 features + 2021-22 spend per customer).
Run from the ecommerce_segmentation folder:  python3 code/05_part2_numbers_charts.py
"""
import json
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

p = pd.read_pickle("output/p.pkl")
n = len(p)
k = int(round(n * 0.15))

# "Most engaged" = most purchase days in the last 12 months (ties broken by spend)
p = p.sort_values(["orders12", "spend12"], ascending=False)
p["top15"] = False
p.iloc[:k, p.columns.get_loc("top15")] = True

top, rest = p[p.top15], p[~p.top15]
BASE = 1_000_000
r = {
    "n": n, "k": k,
    "top_min_orders12": float(top.orders12.min()),
    "top_seg_mix": top.seg.value_counts().to_dict(),
    "top_share_future_sales": top.fut_spend.sum() / p.fut_spend.sum(),
    "top_share_2020_sales": top.spend12.sum() / p.spend12.sum(),
    "top_annual_spend": top.fut_spend.mean() / 2,
    "rest_annual_spend": rest.fut_spend.mean() / 2,
    "top_days_per_year": top.fut_orders.mean() / 2,
    "rest_days_per_year": rest.fut_orders.mean() / 2,
}
r["top_base"] = 0.15 * BASE * r["top_annual_spend"]
r["rest_base"] = 0.85 * BASE * r["rest_annual_spend"]
r["total_base"] = r["top_base"] + r["rest_base"]
r["top_gain"] = 0.20 * r["top_base"]
r["rest_gain_lo"] = 0.03 * r["rest_base"]
r["rest_gain_hi"] = 0.05 * r["rest_base"]
r["top_gain_pct_total"] = r["top_gain"] / r["total_base"]
r["top_share_of_upside_lo"] = r["top_gain"] / (r["top_gain"] + r["rest_gain_hi"])
r["top_share_of_upside_hi"] = r["top_gain"] / (r["top_gain"] + r["rest_gain_lo"])
json.dump(r, open("output/part2_numbers.json", "w"), indent=1, default=float)
for key, v in r.items():
    print(key, v)

# ---- charts (same look as Part 1) ----
INK, MUTED, BG, BLUE, GREY, ORANGE = "#14213D", "#4A5568", "#F7F5F0", "#2F6FB0", "#B9BDC7", "#B4541A"
plt.rcParams.update({"font.size": 20, "axes.edgecolor": MUTED, "figure.facecolor": BG, "axes.facecolor": BG})


def clean(ax):
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)


# d1: share of customers vs share of sales
fig, ax = plt.subplots(figsize=(16, 5.2), dpi=100)
rows = [("Customers", 0.15), ("Sales, 2021–22", r["top_share_future_sales"])]
r["top_sales_2122"] = float(top.fut_spend.sum()); r["rest_sales_2122"] = float(rest.fut_spend.sum())
lab = {"Customers": (f"{len(top):,}", f"{len(rest):,} customers"),
       "Sales, 2021–22": (f"\\${r['top_sales_2122']/1e6:.1f}M", f"\\${r['rest_sales_2122']/1e6:.1f}M")}
for i, (lbl, t) in enumerate(rows[::-1]):
    ax.barh(i, t, color=BLUE, height=0.55)
    ax.barh(i, 1 - t, left=t, color=GREY, height=0.55)
    ax.text(t / 2, i, f"{t:.0%}\n{lab[lbl][0]}", color="white", ha="center", va="center", fontsize=24, fontweight="bold", linespacing=1.3)
    ax.text(t + (1 - t) / 2, i, f"{1 - t:.0%} · {lab[lbl][1]}", color=INK, ha="center", va="center", fontsize=24)
ax.set_yticks([0, 1]); ax.set_yticklabels([r[0] for r in rows[::-1]], fontsize=24, color=INK)
ax.set_xticks([]); ax.set_xlim(0, 1); clean(ax); ax.spines["bottom"].set_visible(False)
ax.text(0, 1.55, "■ Top 15% most engaged", color=BLUE, fontsize=22, fontweight="bold")
ax.text(0.36, 1.55, "■ Other 85%", color=MUTED, fontsize=22, fontweight="bold")
ax.set_ylim(-0.5, 1.8)
fig.tight_layout(); fig.savefig("charts/d1_top15_share.png"); plt.close(fig)

# d2: extra sales per year at 1M customers
fig, ax = plt.subplots(figsize=(16, 6.4), dpi=100)
lo, hi, tg = r["rest_gain_lo"] / 1e6, r["rest_gain_hi"] / 1e6, r["top_gain"] / 1e6
ax.bar(0, tg, color=BLUE, width=0.55)
ax.bar(1, lo, color=GREY, width=0.55)
ax.bar(1, hi - lo, bottom=lo, color=GREY, alpha=0.5, width=0.55, hatch="//", edgecolor=MUTED, linewidth=0)
ax.text(0, tg + 6, f"+\\${tg:.0f}M", ha="center", fontsize=34, fontweight="bold", color=BLUE)
ax.text(1, hi + 6, f"+\\${lo:.0f}M to \\${hi:.0f}M", ha="center", fontsize=30, fontweight="bold", color=INK)
ax.set_xticks([0, 1])
ax.set_xticklabels([f"Top 15% · 150K customers\n+20% of \\${r['top_base']/1e9:.2f}B sales",
                    f"Other 85% · 850K customers\n+3% to +5% of \\${r['rest_base']/1e9:.2f}B sales"], fontsize=22, color=INK)
ax.set_yticks([]); clean(ax); ax.set_ylim(0, tg * 1.2); ax.set_xlim(-0.6, 1.6)
fig.tight_layout(); fig.savefig("charts/d2_value_1m.png"); plt.close(fig)
# d3: groups — share of customers (with count) and of 2018–20 sales (with dollars)
pr = pd.read_csv("output/segment_profile.csv")
fig, ax = plt.subplots(figsize=(16, 7.6), dpi=100)
x = range(len(pr)); w = 0.4
cs = pr.customers / pr.customers.sum(); rs = pr.spend_all / pr.spend_all.sum()
ax.bar([i - w / 2 for i in x], cs, w, color=GREY, label="% of customers (number)")
ax.bar([i + w / 2 for i in x], rs, w, color=BLUE, label="% of 2018–20 sales (dollars)")
for i in x:
    ax.text(i - w / 2, cs[i] + 0.01, f"{cs[i]:.0%}\n{pr.customers[i]:,}", ha="center", va="bottom", fontsize=15, color=MUTED, linespacing=1.15)
    d = pr.spend_all[i]
    ds = f"\\${d/1e6:.1f}M" if d >= 1e6 else f"\\${d/1e3:.0f}K"
    ax.text(i + w / 2, rs[i] + 0.01, f"{rs[i]:.0%}\n{ds}", ha="center", va="bottom", fontsize=15, color=BLUE, fontweight="bold", linespacing=1.15)
ax.set_xticks(list(x)); ax.set_xticklabels(pr.seg, fontsize=22, color=INK)
ax.set_yticks([]); clean(ax); ax.set_ylim(0, 0.6)
ax.legend(frameon=False, fontsize=19, loc="upper left")
fig.tight_layout(); fig.savefig("charts/d3_groups.png"); plt.close(fig)
json.dump(r, open("output/part2_numbers.json", "w"), indent=1, default=float)
print("charts saved")
