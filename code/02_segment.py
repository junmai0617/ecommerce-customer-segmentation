"""Step 2: customer-level features, rule-based RFM segmentation, stability + meaning checks.

Run:  python3 code/02_segment.py   (from the ecommerce_segmentation folder; needs output/tx.pkl from 01_load.py)
"""
import json
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score

df = pd.read_pickle("output/tx.pkl")
df = df[(df.Date >= "2018-01-01") & (df.Date <= "2022-12-31")]  # drop sparse 2023-24 tail

SEGMENTS = ["New", "Lapsed", "At-Risk", "Light", "Regular", "Loyal", "VIP"]
# Spend cutoffs (trailing 12-month $) for active, established customers.
CUT_LIGHT, CUT_REGULAR, CUT_LOYAL = 750, 2000, 5000


def features(tx, T):
    """One row per customer, using only purchases on/before snapshot date T."""
    d = tx[tx.Date <= T]
    g = d.groupby("CustomerID", observed=True)
    d12 = d[d.Date > T - pd.Timedelta(days=365)]
    g12 = d12.groupby("CustomerID", observed=True)
    f = pd.DataFrame({
        "recency": (T - g.Date.max()).dt.days,
        "tenure": (T - g.Date.min()).dt.days,
        "orders12": g12.Date.nunique(),
        "spend12": g12.Revenue.sum(),
        "orders_all": g.Date.nunique(),
        "spend_all": g.Revenue.sum(),
    })
    return f.fillna({"orders12": 0, "spend12": 0})


def assign(row):
    """MECE rule cascade: the first rule that matches wins, the last rule catches everything.
    A visitor with no completed purchase has recency/tenure = NaN -> 'New'."""
    if pd.isna(row.tenure) or row.tenure < 365:
        return "New"
    if row.recency > 180:
        return "Lapsed"
    if row.recency > 90:
        return "At-Risk"
    if row.spend12 < CUT_LIGHT:
        return "Light"
    if row.spend12 < CUT_REGULAR:
        return "Regular"
    if row.spend12 < CUT_LOYAL:
        return "Loyal"
    return "VIP"


T0, T1 = pd.Timestamp("2020-12-31"), pd.Timestamp("2022-12-31")
train = df[df.Date <= T0]
f0 = features(train, T0)
f0["seg"] = f0.apply(assign, axis=1)
f1 = features(df, T1)  # 2021-22 classification may use 2018-20 history (allowed)
f1["seg"] = f1.apply(assign, axis=1)

out = {}
share0 = f0.seg.value_counts(normalize=True).reindex(SEGMENTS)
share1 = f1.seg.value_counts(normalize=True).reindex(SEGMENTS)
out["n_train"] = len(f0); out["n_test"] = len(f1)
out["share_2020"] = share0.round(4).to_dict(); out["share_2022"] = share1.round(4).to_dict()
out["count_2020"] = f0.seg.value_counts().reindex(SEGMENTS).to_dict()
assert share0.between(0.02, 0.40).all(), share0

# ---- k-means benchmark on log RFM (why we chose rules) ----
X = np.log1p(f0[["recency", "orders12", "spend12"]])
Xs = StandardScaler().fit_transform(X)
km = {}
for k in range(3, 8):
    lab = KMeans(k, n_init=10, random_state=0).fit_predict(Xs)
    km[k] = {"silhouette": round(float(silhouette_score(Xs, lab, sample_size=3000, random_state=0)), 3),
             "max_share": round(float(pd.Series(lab).value_counts(normalize=True).max()), 3),
             "min_share": round(float(pd.Series(lab).value_counts(normalize=True).min()), 3)}
out["kmeans"] = km
lab5 = KMeans(5, n_init=10, random_state=0).fit_predict(Xs)
out["kmeans5_vs_rules"] = pd.crosstab(f0.seg, lab5).reindex(SEGMENTS).to_dict()

# ---- transition matrix 2020 -> 2022 (incl. new customers) ----
m = f1[["seg"]].rename(columns={"seg": "seg2022"}).join(f0[["seg"]].rename(columns={"seg": "seg2020"}), how="left")
m["seg2020"] = m.seg2020.fillna("Not yet customer")
tm = pd.crosstab(m.seg2020, m.seg2022).reindex(index=SEGMENTS + ["Not yet customer"], columns=SEGMENTS).fillna(0).astype(int)
tm.to_csv("output/transition_counts.csv")
tm_pct = tm.div(tm.sum(axis=1), axis=0)
tm_pct.round(3).to_csv("output/transition_row_pct.csv")
out["transition_counts"] = tm.to_dict(orient="index")
out["transition_pct"] = tm_pct.round(3).to_dict(orient="index")
order = {s: i for i, s in enumerate(["Lapsed", "At-Risk", "Light", "Regular", "Loyal", "VIP"])}
mm = m[m.seg2020.isin(order) & m.seg2022.isin(order)]
out["same_seg_rate"] = round(float((mm.seg2020 == mm.seg2022).mean()), 3)
out["within_one_rate"] = round(float((mm.seg2020.map(order) - mm.seg2022.map(order)).abs().le(1).mean()), 3)
out["psi"] = round(float(((share1 - share0) * np.log(share1 / share0)).sum()), 4)

# ---- conceptual meaning: profile + forward value ----
fut = df[(df.Date > T0)].groupby("CustomerID", observed=True).agg(fut_spend=("Revenue", "sum"), fut_orders=("Date", "nunique"))
p = f0.join(fut).fillna({"fut_spend": 0, "fut_orders": 0})
aov = train.groupby(["CustomerID", "Date"], observed=True).Revenue.sum().groupby("CustomerID", observed=True).median()
p["aov"] = aov
prof = p.groupby("seg").agg(customers=("recency", "size"), recency=("recency", "median"),
                            orders12=("orders12", "median"), spend12=("spend12", "median"),
                            aov=("aov", "median"), spend_all=("spend_all", "sum"),
                            fut_spend_med=("fut_spend", "median"), fut_spend_mean=("fut_spend", "mean"),
                            active_2122=("fut_orders", lambda s: (s > 0).mean())).reindex(SEGMENTS)
prof["rev_share_1820"] = prof.spend_all / prof.spend_all.sum()
prof["fut_rev_share"] = p.groupby("seg").fut_spend.sum().reindex(SEGMENTS) / p.fut_spend.sum()
prof.round(3).to_csv("output/segment_profile.csv")
out["profile"] = prof.round(3).to_dict(orient="index")

# ---- product mix: category share by segment vs sitewide ----
tr = train.dropna(subset=["ProductCategory"]).merge(f0[["seg"]], left_on="CustomerID", right_index=True)
cat_site = tr.groupby("ProductCategory", observed=True).Revenue.sum().sort_values(ascending=False)
cat_seg = tr.groupby(["seg", "ProductCategory"], observed=True).size().unstack(fill_value=0)
cat_seg_share = cat_seg.div(cat_seg.sum(axis=1), axis=0)
site_share = cat_seg.sum() / cat_seg.sum().sum()
lift = cat_seg_share / site_share
top_cats = site_share.sort_values(ascending=False).head(12).index
lift.loc[SEGMENTS, top_cats].round(2).to_csv("output/category_lift_top12.csv")
out["top12_sitewide_cats"] = list(top_cats)
out["cat_lift_top12"] = lift.loc[SEGMENTS, top_cats].round(2).to_dict(orient="index")
# distinctive categories per segment (min volume 150 lines in segment)
dist = {}
for s in SEGMENTS:
    ok = cat_seg.loc[s] >= 150
    dist[s] = lift.loc[s][ok].sort_values(ascending=False).head(5).round(2).to_dict()
out["distinctive_cats"] = dist

# ---- backtest: does a segment-specific list beat the sitewide best-seller list? ----
# Lists are built on 2018-20 (by item count), evaluated on 2021-22 purchases of those same customers.
test = df[(df.Date > T0)].merge(f0[["seg"]], left_on="CustomerID", right_index=True)
def hit(listsize, key):
    trk = train.dropna(subset=[key]).merge(f0[["seg"]], left_on="CustomerID", right_index=True)
    site_top = set(trk[key].value_counts().head(listsize).index)
    res = {}
    for s in SEGMENTS:
        seg_top = set(trk[trk.seg == s][key].value_counts().head(listsize).index)
        t = test[(test.seg == s)].dropna(subset=[key])
        res[s] = {"sitewide": round(float(t[key].isin(site_top).mean()), 4),
                  "segment": round(float(t[key].isin(seg_top).mean()), 4)}
    t = test.dropna(subset=[key])
    seg_lists = {s: set(trk[trk.seg == s][key].value_counts().head(listsize).index) for s in SEGMENTS}
    res["ALL"] = {"sitewide": round(float(t[key].isin(site_top).mean()), 4),
                  "segment": round(float(np.mean([v in seg_lists[sg] for v, sg in zip(t[key], t.seg)])), 4)}
    return res
out["backtest_cat20"] = hit(20, "ProductCategory")
out["backtest_item100"] = hit(100, "ProductISBN")

# ---- EDA numbers for appendix ----
raw = pd.read_pickle("output/tx.pkl")
yr = raw.groupby(raw.Date.dt.year).agg(rows=("Revenue", "size"), customers=("CustomerID", "nunique"), revenue=("Revenue", "sum"))
yr.to_csv("output/eda_by_year.csv")
out["eda_year"] = yr.round(0).to_dict(orient="index")
out["eda_missing"] = raw.isna().sum().to_dict()
out["eda_dups"] = int(raw.duplicated().sum())
out["eda_rows"] = len(raw)
q = raw.groupby("CustomerID", observed=True).Quantity.max()
out["eda_bulk_accounts_q50"] = int((q >= 50).sum())
cs = f0.spend_all.sort_values(ascending=False)
out["eda_top1pct_rev_share"] = round(float(cs.head(int(len(cs) * .01)).sum() / cs.sum()), 3)
out["eda_top20pct_rev_share"] = round(float(cs.head(int(len(cs) * .2)).sum() / cs.sum()), 3)
out["eda_n_categories"] = int(raw.ProductCategory.nunique())

f0.to_pickle("output/f0.pkl"); f1.to_pickle("output/f1.pkl"); p.to_pickle("output/p.pkl")
json.dump(out, open("output/results.json", "w"), indent=1, default=str)
print(json.dumps({k: out[k] for k in ["share_2020", "share_2022", "same_seg_rate", "within_one_rate", "psi", "kmeans"]}, indent=1))
print(prof.round(2).to_string())
print(tm.to_string()); print(tm_pct.round(2).to_string())
print(json.dumps(out["backtest_cat20"], indent=0)); print(json.dumps(out["backtest_item100"], indent=0))
print(json.dumps(dist, indent=0)); print(out["top12_sitewide_cats"])
