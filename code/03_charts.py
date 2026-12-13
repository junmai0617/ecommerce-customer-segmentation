"""Step 3: charts for the deck (large fonts, one idea per chart)."""
import json
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

R = json.load(open("output/results.json"))
SEG = ["New", "Lapsed", "At-Risk", "Light", "Regular", "Loyal", "VIP"]
INK, MUTED, BG = "#14213D", "#5B6478", "#F7F5F0"
BLUE, ORANGE, GREY = "#2F6FB0", "#D9691F", "#B8BDC7"
plt.rcParams.update({"font.size": 26, "font.family": "DejaVu Sans", "axes.edgecolor": MUTED,
                     "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "figure.facecolor": BG, "axes.facecolor": BG, "savefig.facecolor": BG})
OUT = "charts/"


def save(fig, name):
    fig.tight_layout()
    fig.savefig(OUT + name, dpi=100)
    plt.close(fig)


prof = pd.read_csv("output/segment_profile.csv", index_col=0).reindex(SEG)

# 1. customers vs revenue share
fig, ax = plt.subplots(figsize=(16, 7.2))
x = np.arange(len(SEG)); w = 0.38
c = prof.customers / prof.customers.sum() * 100
r = prof.rev_share_1820 * 100
ax.bar(x - w/2, c, w, color=GREY, label="% of customers")
ax.bar(x + w/2, r, w, color=BLUE, label="% of 2018–20 revenue")
for i in range(len(SEG)):
    ax.text(x[i] - w/2, c.iloc[i] + 1, f"{c.iloc[i]:.0f}%", ha="center", fontsize=22, color=MUTED)
    ax.text(x[i] + w/2, r.iloc[i] + 1, f"{r.iloc[i]:.0f}%", ha="center", fontsize=22, color=BLUE, fontweight="bold")
ax.set_xticks(x, SEG); ax.set_yticks([]); ax.spines["left"].set_visible(False)
ax.legend(frameon=False, loc="upper left", fontsize=24)
save(fig, "c1_size_vs_revenue.png")

# 2. future value
fig, ax = plt.subplots(figsize=(16, 7.2))
v = prof.fut_spend_med
cols = [GREY] * 3 + [BLUE] * 3 + [ORANGE]
ax.bar(SEG, v, color=cols)
for i, val in enumerate(v):
    ax.text(i, val + 250, f"${val/1000:.1f}K", ha="center", fontsize=24, color=INK, fontweight="bold")
ax.set_yticks([]); ax.spines["left"].set_visible(False)
ax.set_ylabel("")
save(fig, "c2_future_value.png")

# 3. transition heatmap (row %)
tm = pd.read_csv("output/transition_row_pct.csv", index_col=0)
tm = tm[SEG]
rows = SEG + ["Not yet customer"]
tm = tm.reindex(rows)
fig, ax = plt.subplots(figsize=(16, 8.6))
from matplotlib.colors import LinearSegmentedColormap
cmap = LinearSegmentedColormap.from_list("b", [BG, "#9DBCDD", BLUE, "#1B3F6B"])
ax.imshow(tm.values, cmap=cmap, vmin=0, vmax=0.7, aspect="auto")
for i in range(tm.shape[0]):
    for j in range(tm.shape[1]):
        val = tm.values[i, j]
        ax.text(j, i, f"{val*100:.0f}%", ha="center", va="center", fontsize=22,
                color="#F7F5F0" if val > 0.4 else INK, fontweight="bold" if (rows[i] == tm.columns[j]) else "normal")
ax.set_xticks(range(tm.shape[1]), tm.columns, fontsize=22)
ax.set_yticks(range(len(rows)), ["Not yet\ncustomer" if s == "Not yet customer" else s for s in rows], fontsize=22)
ax.xaxis.tick_top(); ax.set_xlabel("Segment on Dec 31, 2022", fontsize=22, labelpad=12); ax.xaxis.set_label_position("top")
ax.set_ylabel("Segment on Dec 31, 2020", fontsize=22)
for s in ax.spines.values(): s.set_visible(False)
ax.tick_params(length=0)
save(fig, "c3_transition.png")

# 4. share stability
fig, ax = plt.subplots(figsize=(16, 7.2))
s0 = pd.Series(R["share_2020"]).reindex(SEG) * 100
s1 = pd.Series(R["share_2022"]).reindex(SEG) * 100
ax.bar(x - w/2, s0, w, color=GREY, label="Dec 2020 (train)")
ax.bar(x + w/2, s1, w, color=BLUE, label="Dec 2022 (test)")
for i in range(len(SEG)):
    ax.text(x[i] - w/2, s0.iloc[i] + 0.6, f"{s0.iloc[i]:.0f}%", ha="center", fontsize=21, color=MUTED)
    ax.text(x[i] + w/2, s1.iloc[i] + 0.6, f"{s1.iloc[i]:.0f}%", ha="center", fontsize=21, color=BLUE, fontweight="bold")
ax.axhline(2, color=ORANGE, lw=2, ls="--"); ax.axhline(40, color=ORANGE, lw=2, ls="--")
ax.text(6.6, 40.8, "40% cap", color=ORANGE, fontsize=20, ha="right"); ax.text(6.6, 2.8, "2% floor", color=ORANGE, fontsize=20, ha="right")
ax.set_xticks(x, SEG); ax.set_yticks([]); ax.spines["left"].set_visible(False); ax.set_ylim(0, 45)
ax.legend(frameon=False, loc="upper left", fontsize=24)
save(fig, "c4_share_stability.png")

# 5. recommendation backtest
pv = pd.read_csv("output/personal_vs_sitewide.csv", index_col=0).reindex(SEG)
fig, ax = plt.subplots(figsize=(16, 7.2))
ax.bar(x - w/2, pv.site_top20_cat * 100, w, color=GREY, label="Site-wide top-20 categories (today)")
ax.bar(x + w/2, pv.own_top20_cat * 100, w, color=ORANGE, label="Customer’s own top-20 categories")
for i in range(len(SEG)):
    ax.text(x[i] - w/2, pv.site_top20_cat.iloc[i] * 100 + 0.6, f"{pv.site_top20_cat.iloc[i]*100:.0f}%", ha="center", fontsize=21, color=MUTED)
    ax.text(x[i] + w/2, pv.own_top20_cat.iloc[i] * 100 + 0.6, f"{pv.own_top20_cat.iloc[i]*100:.0f}%", ha="center", fontsize=21, color=ORANGE, fontweight="bold")
ax.set_xticks(x, SEG); ax.set_yticks([]); ax.spines["left"].set_visible(False); ax.set_ylim(0, 38)
ax.legend(frameon=False, loc="upper left", fontsize=23)
save(fig, "c5_reco_backtest.png")

# 6. EDA monthly revenue
raw = pd.read_pickle("output/tx.pkl")
m = raw.groupby(raw.Date.dt.to_period("M")).Revenue.sum()
m.index = m.index.to_timestamp()
fig, ax = plt.subplots(figsize=(16, 6.6))
ax.plot(m.index, m.values / 1e6, color=BLUE, lw=4)
ax.axvspan(pd.Timestamp("2018-01-01"), pd.Timestamp("2020-12-31"), color=GREY, alpha=.25)
ax.axvspan(pd.Timestamp("2021-01-01"), pd.Timestamp("2022-12-31"), color="#9DBCDD", alpha=.25)
ax.text(pd.Timestamp("2019-07-01"), 1.42, "Train 2018–20", ha="center", fontsize=24, color=INK)
ax.text(pd.Timestamp("2022-01-01"), 1.42, "Test 2021–22", ha="center", fontsize=24, color=INK)
ax.text(pd.Timestamp("2023-09-01"), 0.25, "Sparse\n2023–24", ha="center", fontsize=22, color=ORANGE)
ax.set_ylabel("Monthly revenue ($M)", fontsize=24); ax.set_ylim(0, 1.55)
save(fig, "c6_eda_monthly.png")

# 7. Lorenz / concentration
f0 = pd.read_pickle("output/f0.pkl")
s = np.sort(f0.spend_all.values)[::-1]
cum = np.cumsum(s) / s.sum(); pct = np.arange(1, len(s) + 1) / len(s)
fig, ax = plt.subplots(figsize=(11, 7.2))
ax.plot(pct * 100, cum * 100, color=BLUE, lw=5)
ax.plot([0, 100], [0, 100], color=GREY, lw=2, ls="--")
for p_ in (0.01, 0.2):
    k = int(len(s) * p_)
    ax.scatter([p_ * 100], [cum[k - 1] * 100], color=ORANGE, s=160, zorder=3)
    ax.text(p_ * 100 + 3, cum[k - 1] * 100 - 6, f"Top {p_*100:.0f}% → {cum[k-1]*100:.0f}% of revenue", fontsize=24, color=INK)
ax.set_xlabel("% of customers (ranked by spend)", fontsize=24); ax.set_ylabel("% of revenue", fontsize=24)
save(fig, "c7_eda_concentration.png")
print("ok")
