# -*- coding: utf-8 -*-
"""Train Beijing flood-risk model, LODO-CV, plus validation against official 64 risk points."""
import geopandas as gpd, pandas as pd, numpy as np
from pathlib import Path
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.metrics import roc_auc_score, average_precision_score, f1_score
from sklearn.inspection import permutation_importance
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["PingFang SC", "Hiragino Sans GB", "Arial Unicode MS", "sans-serif"]
plt.rcParams["axes.unicode_minus"] = False

DATA = Path(__file__).resolve().parent / "data"
FIG = Path(__file__).resolve().parent / "figures"
FIG.mkdir(exist_ok=True)
UTM = "EPSG:32650"

grid = gpd.read_file(DATA / "grid_features_v3.gpkg")
ev = pd.read_csv(DATA / "beijing_139_geocoded.csv").dropna(subset=["lat", "lon"])
print("historical points:", len(ev))
evg = gpd.GeoDataFrame(ev, geometry=gpd.points_from_xy(ev.lon, ev.lat), crs=4326).to_crs(UTM)
grid_u = grid.to_crs(UTM)

j = gpd.sjoin(evg[["geometry"]], grid_u[["cell_id", "geometry"]], predicate="within")
pos_ids = set(j["cell_id"])
print("positive cells:", len(pos_ids))
expected_y = grid["cell_id"].isin(pos_ids).astype(int)
if "y" not in grid.columns or "near_pos" not in grid.columns:
    raise ValueError("Run add_labels.py before train_model.py")
assert grid["y"].astype(int).equals(expected_y), "Stored y labels are stale; rerun add_labels.py"

pos_geom = grid_u[grid_u["cell_id"].isin(pos_ids)]
buf = pos_geom.geometry.buffer(1000).union_all()
expected_near_pos = grid_u.geometry.centroid.within(buf).values.astype(int)
assert (grid["near_pos"].to_numpy(dtype=int) == expected_near_pos).all(), \
    "Stored near_pos labels are stale; rerun add_labels.py"

# district column for CV
grid["district"] = grid["name"] if "name" in grid.columns else "未知"

FEATS = ["elev_mean", "elev_min", "elev_std", "slope_mean", "built_share", "water_share",
         "dist_water_mean", "dist_water_min", "dist_water_missing",
         "dist_underpass_min", "n_underpass", "dist_road_min", "road_len_km"]
FEATS = [f for f in FEATS if f in grid.columns]
for f in FEATS:
    grid[f] = pd.to_numeric(grid[f], errors="coerce")
grid[FEATS] = grid[FEATS].fillna(grid[FEATS].median())

train = pd.concat([grid[grid["near_pos"] == 0], grid[grid["y"] == 1]]).drop_duplicates("cell_id")
X = train[FEATS].values
y = train["y"].values
groups = train["district"].values
print("train:", len(train), "pos:", y.sum(), "features:", FEATS)

def lodo_cv(make_model):
    aucs, prs = [], []
    for d in np.unique(groups):
        tr = groups != d
        te = groups == d
        if y[te].sum() == 0 or y[tr].sum() == 0:
            continue
        m = make_model()
        m.fit(X[tr], y[tr])
        p = m.predict_proba(X[te])[:, 1]
        aucs.append(roc_auc_score(y[te], p))
        prs.append(average_precision_score(y[te], p))
    return np.mean(aucs), np.mean(prs), len(aucs)

res = []
for name, mk in [("Logistic", lambda: LogisticRegression(max_iter=2000, C=1.0)),
                 ("GradBoost", lambda: GradientBoostingClassifier(n_estimators=300, max_depth=3, learning_rate=0.05, subsample=0.8, random_state=0))]:
    a, p, n = lodo_cv(mk)
    res.append({"model": name, "AUC": round(a, 3), "PR_AUC": round(p, 3), "n_folds": n})
    print(res[-1])
pd.DataFrame(res).to_csv(DATA / "model_metrics.csv", index=False)

# pick better model by AUC
best = "Logistic" if res[0]["PR_AUC"] >= res[1]["PR_AUC"] else "GradBoost"  # 稀有事件看 PR-AUC
final = LogisticRegression(max_iter=2000, C=1.0) if best == "Logistic" else \
        GradientBoostingClassifier(n_estimators=300, max_depth=3, learning_rate=0.05, subsample=0.8, random_state=0)
final.fit(X, y)
grid["risk"] = final.predict_proba(grid[FEATS].values)[:, 1]
print("final model:", best)

# --- validation vs official 64 risk points (NOT used in training) ---
rp = pd.read_csv(DATA / "beijing_64_riskpoints.csv")
# geocode reuse: match by place name against 139 geocoded table where same name
geo139 = pd.read_csv(DATA / "beijing_139_geocoded.csv")
name2xy = {r["place"].split("（")[0]: (r["lat"], r["lon"]) for _, r in geo139.iterrows() if pd.notna(r["lat"])}
rp["key"] = rp["place"].str.split("（").str[0]
rp["lat"] = rp["key"].map(lambda k: name2xy.get(k, (np.nan, np.nan))[0])
rp["lon"] = rp["key"].map(lambda k: name2xy.get(k, (np.nan, np.nan))[1])
matched = rp.dropna(subset=["lat"])
print("64 risk points matched by name:", len(matched))
if len(matched):
    rpg = gpd.GeoDataFrame(matched, geometry=gpd.points_from_xy(matched.lon, matched.lat), crs=4326).to_crs(UTM)
    jr = gpd.sjoin(rpg[["geometry"]], grid_u[["cell_id","geometry"]], predicate="within")
    risk_cells = grid.set_index("cell_id").loc[jr["cell_id"].unique(), "risk"]
    rest = grid.loc[~grid["cell_id"].isin(pos_ids) & (grid["near_pos"] == 0), "risk"]
    from scipy.stats import mannwhitneyu
    stat, pv = mannwhitneyu(risk_cells, rest, alternative="greater")
    print(f"official-risk cells risk={risk_cells.mean():.3f} vs background={rest.mean():.3f}, MWU p={pv:.2e}")

# feature importance
pi = permutation_importance(final, X, y, n_repeats=10, random_state=0, scoring="average_precision")
imp = pd.DataFrame({"feature": FEATS, "importance": pi.importances_mean}).sort_values("importance")
imp.to_csv(DATA / "feature_importance.csv", index=False)
fig, ax = plt.subplots(figsize=(7, 4.5))
ax.barh(imp["feature"], imp["importance"], color="#2c7fb8")
ax.set_title("特征重要性（Permutation, PR-AUC）")
plt.tight_layout(); plt.savefig(FIG / "feature_importance.png", dpi=150); plt.close()

# continuous risk map
gu = grid.to_crs(UTM)
dist = gpd.read_file(DATA / "beijing_districts.geojson").to_crs(UTM)
fig, ax = plt.subplots(figsize=(8, 8))
gu.plot(column="risk", ax=ax, cmap="YlOrRd", legend=True, edgecolor="none",
        legend_kwds={"label": "预测内涝风险 P(y=1)", "shrink": 0.6})
dist.boundary.plot(ax=ax, color="grey", linewidth=0.5)
evg.plot(ax=ax, color="navy", markersize=8, label="历史积水点")
ax.legend(); ax.set_title(f"北京 1km 网格城市内涝风险预测（{best}，留一区 CV）")
ax.set_axis_off()
plt.tight_layout(); plt.savefig(FIG / "risk_map.png", dpi=150); plt.close()

grid.to_file(DATA / "grid_risk.gpkg", driver="GPKG")
print("saved risk_map.png, feature_importance.png, grid_risk.gpkg")
