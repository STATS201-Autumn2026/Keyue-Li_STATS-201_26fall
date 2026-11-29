# -*- coding: utf-8 -*-
"""Composite page-3 figure: (a) permutation importance + (b-e) SHAP spatial maps."""
import warnings; warnings.filterwarnings("ignore")
import geopandas as gpd, pandas as pd, numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
from matplotlib.gridspec import GridSpec
from sklearn.ensemble import GradientBoostingClassifier
import shap
from pathlib import Path

C_BLUE = "#0072B2"; C_VERM = "#D55E00"; INK = "#222222"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9,
                     "axes.edgecolor": INK, "axes.linewidth": 0.8,
                     "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
                     "text.color": INK})

DATA = Path(__file__).resolve().parent / "data"
FIG = Path(__file__).resolve().parent / "figures"
UTM = "EPSG:32650"

# ---------- permutation importance (from train_model output) ----------
imp = pd.read_csv(DATA / "feature_importance.csv")
name_en = {"built_share": "Built-up share", "road_len_km": "Major-road length (km)",
           "slope_mean": "Mean slope", "dist_underpass_min": "Dist. to underpass (m)",
           "elev_mean": "Mean elevation", "elev_std": "Elevation std",
           "dist_road_min": "Dist. to major road (m)", "n_underpass": "Underpass count",
           "elev_min": "Min elevation", "dist_water_min": "Min dist. to water (m)",
           "dist_water_mean": "Mean dist. to water (m)", "water_share": "Water share",
           "dist_water_missing": "Water-dist. missing"}
imp["en"] = imp["feature"].map(name_en).fillna(imp["feature"])
imp = imp.tail(8)  # top-8 for display

# ---------- SHAP (9-feature interpretation model) ----------
grid = gpd.read_file(DATA / "grid_features_v3.gpkg").to_crs(UTM)
ev = pd.read_csv(DATA / "beijing_139_geocoded.csv").dropna(subset=["lat", "lon"])
evg = gpd.GeoDataFrame(ev, geometry=gpd.points_from_xy(ev.lon, ev.lat), crs=4326).to_crs(UTM)
j = gpd.sjoin(evg[["geometry"]], grid[["cell_id", "geometry"]], predicate="within")
grid["y"] = grid["cell_id"].isin(set(j["cell_id"])).astype(int)
buf = grid[grid.y == 1].geometry.buffer(1000).union_all()
grid["near"] = grid.geometry.centroid.within(buf).values.astype(int)
FEATS = ["built_share", "road_len_km", "slope_mean", "dist_underpass_min", "elev_mean",
         "water_share", "dist_water_mean", "dist_road_min", "n_underpass"]
for f in FEATS:
    grid[f] = pd.to_numeric(grid[f], errors="coerce")
grid[FEATS] = grid[FEATS].fillna(grid[FEATS].median())
tr = pd.concat([grid[grid.near == 0], grid[grid.y == 1]]).drop_duplicates("cell_id")
X = tr[FEATS].values; y = tr["y"].values
m = GradientBoostingClassifier(n_estimators=300, max_depth=3, learning_rate=0.05,
                               subsample=0.8, random_state=0)
m.fit(X, y)
bg = shap.sample(tr[FEATS], 100, random_state=0)
ex = shap.TreeExplainer(m, data=bg, feature_perturbation="interventional", model_output="probability")
sv = np.asarray(ex.shap_values(X))
fi = {f: i for i, f in enumerate(FEATS)}
TOP = [("built_share", "Built-up share"), ("road_len_km", "Major-road length"),
       ("slope_mean", "Mean slope"), ("dist_underpass_min", "Dist. to underpass")]
cx = tr.geometry.centroid.x.values; cy = tr.geometry.centroid.y.values
dist = gpd.read_file(DATA / "beijing_districts.geojson").to_crs(UTM)

# ---------- composite ----------
fig = plt.figure(figsize=(13.5, 6.4))
gs = GridSpec(2, 3, figure=fig, width_ratios=[1.35, 1, 1], wspace=0.06, hspace=0.18)

# (a) importance
axa = fig.add_subplot(gs[:, 0])
axa.barh(imp["en"], imp["importance"], color=C_BLUE, edgecolor="white", height=0.62)
for i, v in enumerate(imp["importance"]):
    axa.text(v + 0.012, i, f"{v:.2f}", va="center", fontsize=8, color=INK)
axa.set_xlim(0, 1.08)
axa.set_xlabel("Permutation importance (drop in PR-AUC)")
axa.xaxis.grid(True, color="#dddddd", linewidth=0.6); axa.set_axisbelow(True)
for s in ["top", "right"]: axa.spines[s].set_visible(False)
axa.set_title("(a)  Global feature importance", loc="left", fontsize=11, fontweight="bold")

# (b)-(e) SHAP maps
for k, (f, label) in enumerate(TOP):
    ax = fig.add_subplot(gs[k % 2, 1 + k // 2])
    v = sv[:, fi[f]]
    lim = np.percentile(np.abs(v), 99)
    norm = mcolors.TwoSlopeNorm(vmin=-lim, vcenter=0, vmax=lim)
    ax.scatter(cx, cy, c=v, cmap="RdBu_r", norm=norm, s=2.2, alpha=0.85, linewidths=0, rasterized=True)
    dist.boundary.plot(ax=ax, color="#666666", linewidth=0.35)
    sm = plt.cm.ScalarMappable(cmap="RdBu_r", norm=norm)
    cb = fig.colorbar(sm, ax=ax, fraction=0.045, pad=0.015)
    cb.ax.tick_params(labelsize=7)
    cb.set_label("SHAP", fontsize=8)
    ax.set_title(f"({'bcde'[k]})  {label}", loc="left", fontsize=10, fontweight="bold")
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values(): s.set_visible(False)

fig.text(0.5, 0.005, "Panels (b)-(e): per-cell SHAP contributions in probability units (interventional, 100-cell background). "
                     "Red = raises predicted flood risk; blue = lowers it.",
         ha="center", fontsize=8.5, style="italic", color="#555555")
plt.savefig(FIG / "importance_shap_en.png", dpi=220, bbox_inches="tight")
print("saved importance_shap_en.png")
