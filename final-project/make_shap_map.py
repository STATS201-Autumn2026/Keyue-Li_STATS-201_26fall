# -*- coding: utf-8 -*-
"""SHAP spatial contribution maps for top-4 features (Nature-style 2x2 panels)."""
import warnings; warnings.filterwarnings("ignore")
import geopandas as gpd, pandas as pd, numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
from sklearn.ensemble import GradientBoostingClassifier
import shap
from pathlib import Path

INK = "#222222"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10,
                     "axes.edgecolor": INK, "axes.linewidth": 0.8})

DATA = Path(__file__).resolve().parent / "data"
FIG = Path(__file__).resolve().parent / "figures"
UTM = "EPSG:32650"

grid = gpd.read_file(DATA / "grid_features_v3.gpkg").to_crs(UTM)
ev = pd.read_csv(DATA / "beijing_139_geocoded.csv").dropna(subset=["lat", "lon"])
evg = gpd.GeoDataFrame(ev, geometry=gpd.points_from_xy(ev.lon, ev.lat), crs=4326).to_crs(UTM)
j = gpd.sjoin(evg[["geometry"]], grid[["cell_id", "geometry"]], predicate="within")
pos_ids = set(j["cell_id"])
grid["y"] = grid["cell_id"].isin(pos_ids).astype(int)

pos_geom = grid[grid["cell_id"].isin(pos_ids)]
buf = pos_geom.geometry.buffer(1000).union_all()
grid["near_pos"] = grid.geometry.centroid.within(buf).values.astype(int)

# 精简到 9 个特征：去掉高度共线的 elev_min/elev_std/dist_water_min/dist_water_missing，
# 否则共线特征的 SHAP 值会数量级巨大且相互抵消，无法解读（加性校验仍成立）
FEATS = ["built_share", "road_len_km", "slope_mean", "dist_underpass_min", "elev_mean",
         "water_share", "dist_water_mean", "dist_road_min", "n_underpass"]
for f in FEATS:
    grid[f] = pd.to_numeric(grid[f], errors="coerce")
grid[FEATS] = grid[FEATS].fillna(grid[FEATS].median())

train = pd.concat([grid[grid["near_pos"] == 0], grid[grid["y"] == 1]]).drop_duplicates("cell_id")
X_train = train[FEATS].values; y_train = train["y"].values

final = GradientBoostingClassifier(n_estimators=300, max_depth=3, learning_rate=0.05,
                                   subsample=0.8, random_state=0)
final.fit(X_train, y_train)

# SHAP on the training pool cells only (matches PeerJ: contributions at observation sites)
X_all = train[FEATS].values
bg = shap.sample(train[FEATS], 200, random_state=0)
explainer = shap.TreeExplainer(final, data=bg, feature_perturbation="interventional",
                               model_output="probability")
sv = np.asarray(explainer.shap_values(X_all))
if sv.ndim == 3:
    sv = sv[:, :, 1]
# 加性校验：shap 之和 + base 应等于预测概率
p_chk = final.predict_proba(X_all)[:, 1]
err = np.abs(sv.sum(axis=1) + float(explainer.expected_value) - p_chk).max()
print("shap values:", sv.shape, "range:", sv.min().round(4), sv.max().round(4), "recon err:", round(float(err), 8))

TOP = [("built_share", "Built-up share"), ("road_len_km", "Major-road length in cell"),
       ("dist_underpass_min", "Distance to nearest underpass"), ("elev_mean", "Mean elevation")]
fi = {f: i for i, f in enumerate(FEATS)}

cx = train.geometry.centroid.x.values
cy = train.geometry.centroid.y.values
dist = gpd.read_file(DATA / "beijing_districts.geojson").to_crs(UTM)

fig, axes = plt.subplots(2, 2, figsize=(12.5, 12))
for ax, (f, label), pl in zip(axes.flat, TOP, ["(a)", "(b)", "(c)", "(d)"]):
    v = sv[:, fi[f]]
    lim = np.percentile(np.abs(v), 99)
    norm = mcolors.TwoSlopeNorm(vmin=-lim, vcenter=0, vmax=lim)
    ax.scatter(cx, cy, c=v, cmap="RdBu_r", norm=norm, s=7, alpha=0.85, linewidths=0, rasterized=True)
    dist.boundary.plot(ax=ax, color="#444444", linewidth=0.5)
    sm = plt.cm.ScalarMappable(cmap="RdBu_r", norm=norm)
    cb = fig.colorbar(sm, ax=ax, fraction=0.04, pad=0.02)
    cb.set_label("SHAP value", fontsize=9)
    ax.set_title(f"{pl}  {label}", loc="left", fontsize=12, fontweight="bold")
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values(): s.set_visible(False)

fig.suptitle("Spatial distribution of per-cell SHAP contributions (9-feature GBM, interpretation model)",
             fontsize=13, fontweight="bold", y=0.995)
fig.text(0.5, 0.005, "Red = feature raises predicted flood risk at that cell; blue = lowers it. "
                     "SHAP in probability units (interventional, 100-cell background); scale clipped at the 99th percentile of |SHAP|.",
         ha="center", fontsize=9, style="italic", color="#555555")
plt.tight_layout(rect=[0, 0.015, 1, 0.99])
plt.savefig(FIG / "shap_spatial_en.png", dpi=200)
print("saved shap_spatial_en.png")

# global mean |SHAP| table for reporting
meanabs = pd.DataFrame({"feature": FEATS, "mean_abs_shap": np.abs(sv).mean(axis=0)}) \
            .sort_values("mean_abs_shap", ascending=False)
meanabs.to_csv(DATA / "shap_importance.csv", index=False)
print(meanabs)
