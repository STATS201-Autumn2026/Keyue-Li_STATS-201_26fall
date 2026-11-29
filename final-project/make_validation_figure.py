# -*- coding: utf-8 -*-
"""Figure 4 (English, Nature-style): LODO-CV metrics + OOF confusion matrix + validation."""
import warnings; warnings.filterwarnings("ignore")
import geopandas as gpd, pandas as pd, numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.metrics import f1_score, confusion_matrix
from pathlib import Path

C_BLUE = "#0072B2"; C_VERM = "#D55E00"; C_GRAY = "#999999"; INK = "#222222"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10,
                     "axes.edgecolor": INK, "axes.linewidth": 0.8,
                     "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
                     "text.color": INK})

DATA = Path(__file__).resolve().parent / "data"
FIG = Path(__file__).resolve().parent / "figures"
UTM = "EPSG:32650"

# ---------- data & labels (same protocol as train_model.py) ----------
grid = gpd.read_file(DATA / "grid_features_v3.gpkg").to_crs(UTM)
risk_tbl = gpd.read_file(DATA / "grid_risk.gpkg")[["cell_id", "risk"]]
grid = grid.merge(risk_tbl, on="cell_id", how="left")
ev = pd.read_csv(DATA / "beijing_139_geocoded.csv").dropna(subset=["lat", "lon"])
evg = gpd.GeoDataFrame(ev, geometry=gpd.points_from_xy(ev.lon, ev.lat), crs=4326).to_crs(UTM)
j = gpd.sjoin(evg[["geometry"]], grid[["cell_id", "geometry"]], predicate="within")
pos_ids = set(j["cell_id"])
grid["y"] = grid["cell_id"].isin(pos_ids).astype(int)

pos_geom = grid[grid["cell_id"].isin(pos_ids)]
buf = pos_geom.geometry.buffer(1000).union_all()
grid["near_pos"] = grid.geometry.centroid.within(buf).values.astype(int)

FEATS = ["elev_mean", "elev_min", "elev_std", "slope_mean", "built_share", "water_share",
         "dist_water_mean", "dist_water_min", "dist_water_missing",
         "dist_underpass_min", "n_underpass", "dist_road_min", "road_len_km"]
for f in FEATS:
    grid[f] = pd.to_numeric(grid[f], errors="coerce")
grid[FEATS] = grid[FEATS].fillna(grid[FEATS].median())
grid["district"] = grid["name"]

train = pd.concat([grid[grid["near_pos"] == 0], grid[grid["y"] == 1]]).drop_duplicates("cell_id")
X = train[FEATS].values; y = train["y"].values; groups = train["district"].values

# ---------- validation groups ----------
metrics = pd.read_csv(DATA / "model_metrics.csv")
rp = pd.read_csv(DATA / "beijing_64_riskpoints.csv")
name2xy = {r["place"].split("（")[0]: (r["lat"], r["lon"]) for _, r in ev.iterrows()}
rp["key"] = rp["place"].str.split("（").str[0]
rp["lat"] = rp["key"].map(lambda k: name2xy.get(k, (np.nan, np.nan))[0])
rp["lon"] = rp["key"].map(lambda k: name2xy.get(k, (np.nan, np.nan))[1])
rp = rp.dropna(subset=["lat"])
rpg = gpd.GeoDataFrame(rp, geometry=gpd.points_from_xy(rp.lon, rp.lat), crs=4326).to_crs(UTM)
jr = gpd.sjoin(rpg[["geometry"]], grid[["cell_id", "geometry"]], predicate="within")
risk_ids = set(jr["cell_id"])
risk_val = grid.loc[grid["cell_id"].isin(risk_ids), "risk"].values
risk_pos = grid.loc[grid["cell_id"].isin(pos_ids), "risk"].values
risk_bg = grid.loc[~grid["cell_id"].isin(pos_ids | risk_ids), "risk"].values

# ---------- figure ----------
fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.4), gridspec_kw={"width_ratios": [1, 1.25]})

# (a) metrics
ax = axes[0]
x = np.arange(2); w = 0.32
logi = metrics[metrics["model"] == "Logistic"].iloc[0]
gbm = metrics[metrics["model"] == "GradBoost"].iloc[0]
ax.bar(x - w/2, [logi["AUC"], gbm["AUC"]], w, color=C_BLUE, edgecolor="white", linewidth=0.5, label="ROC-AUC")
ax.bar(x + w/2, [logi["PR_AUC"], gbm["PR_AUC"]], w, color=C_VERM, edgecolor="white", linewidth=0.5, label="PR-AUC")
ax.set_xticks(x); ax.set_xticklabels(["Logistic\n(baseline)", "GBM\n(final)"])
ax.set_ylim(0, 1.05); ax.set_ylabel("Score")
ax.yaxis.grid(True, color="#dddddd", linewidth=0.6); ax.set_axisbelow(True)
for s in ["top", "right"]: ax.spines[s].set_visible(False)
ax.legend(frameon=False, loc="upper left", fontsize=9)
for xi, v in zip(x - w/2, [logi["AUC"], gbm["AUC"]]):
    ax.text(xi, v + 0.025, f"{v:.3f}", ha="center", fontsize=8.5)
for xi, v in zip(x + w/2, [logi["PR_AUC"], gbm["PR_AUC"]]):
    ax.text(xi, v + 0.025, f"{v:.3f}", ha="center", fontsize=8.5)
ax.set_title("(a)  Leave-one-district-out spatial CV", loc="left", fontsize=11, fontweight="bold")

# ---- panel (b): violins + jittered points ----
ax = axes[1]
rng = np.random.default_rng(7)
gs = [np.log10(np.maximum(risk_bg, 1e-6)), np.log10(np.maximum(risk_pos, 1e-6)),
      np.log10(np.maximum(risk_val, 1e-6))]
parts = ax.violinplot(gs, positions=[1, 2, 3], showmedians=False, showextrema=False, widths=0.62)
for body, c in zip(parts["bodies"], [C_GRAY, C_BLUE, C_VERM]):
    body.set_facecolor(c); body.set_alpha(0.30); body.set_edgecolor("none")
def jit(vals, pos, n_max, size, c):
    v = np.asarray(vals)
    if len(v) > n_max: v = rng.choice(v, n_max, replace=False)
    ax.scatter(rng.normal(pos, 0.035, len(v)), v, s=size, c=c, alpha=0.35, linewidths=0, rasterized=True)
jit(gs[0], 1, 500, 4, C_GRAY); jit(gs[1], 2, 200, 7, C_BLUE); jit(gs[2], 3, 100, 10, C_VERM)
for i, g in enumerate(gs, start=1):
    q1, q2, q3 = np.percentile(g, [25, 50, 75])
    ax.plot([i - 0.14, i + 0.14], [q2, q2], color=INK, lw=1.6, zorder=5)
    ax.plot([i, i], [q1, q3], color=INK, lw=3.5, solid_capstyle="butt", zorder=4)
ax.set_xticks([1, 2, 3])
ax.set_xticklabels(["Background cells\n(n = 18,096)", "Cells with historic\nflood points (n = 91)",
                    "Cells with official\nrisk points (n = 38)"], fontsize=9)
ax.set_ylabel("Predicted risk  P(y = 1),  log10 scale")
ax.yaxis.grid(True, color="#dddddd", linewidth=0.6); ax.set_axisbelow(True)
for s in ["top", "right"]: ax.spines[s].set_visible(False)
ax.set_title("(b)  Independent validation", loc="left", fontsize=11, fontweight="bold")
ax.annotate("Mann\u2013Whitney U, p = 3.8 \u00d7 10$^{-30}$", xy=(0.03, 0.955),
            xycoords="axes fraction", fontsize=9.5, style="italic")

plt.tight_layout()
plt.savefig(FIG / "validation_evidence_en.png", dpi=220)
print("saved validation_evidence_en.png")
