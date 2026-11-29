# -*- coding: utf-8 -*-
"""Merge underpass features into Beijing grid (v1, tunnels only)."""
import geopandas as gpd, pandas as pd, numpy as np
from scipy.spatial import cKDTree
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"
UTM = "EPSG:32650"

grid = gpd.read_file(DATA / "grid_features_base.gpkg")
tun = pd.read_pickle(DATA / "osm_underpasses.pkl")
print("grid", len(grid), "tunnels", len(tun))

grid_u = grid.to_crs(UTM)
tun_u = tun.to_crs(UTM)
cent = grid_u.geometry.centroid
cxy = np.array([(p.x, p.y) for p in cent])

def lines_to_points(gdf, step=100.0):
    pts = []
    for geom in gdf.geometry:
        if geom is None or geom.is_empty:
            continue
        geoms = geom.geoms if geom.geom_type == "MultiLineString" else [geom]
        for g in geoms:
            n = max(int(g.length / step), 1)
            for i in range(n + 1):
                p = g.interpolate(i / n, normalized=True)
                pts.append((p.x, p.y))
    return np.array(pts)

tp = lines_to_points(tun_u)
print("underpass sample points:", len(tp))
tree = cKDTree(tp)
d_tun, _ = tree.query(cxy)
grid["dist_underpass_min"] = d_tun

mids = []
for geom in tun_u.geometry:
    if geom is None or geom.is_empty:
        continue
    g0 = geom.geoms[0] if geom.geom_type == "MultiLineString" else geom
    mids.append(g0.interpolate(0.5, normalized=True))
tg = gpd.GeoDataFrame(geometry=mids, crs=UTM)
joined = gpd.sjoin(tg, grid_u[["cell_id", "geometry"]], predicate="within")
cnt = joined.groupby("cell_id").size()
grid["n_underpass"] = grid["cell_id"].map(cnt).fillna(0).astype(int)

grid["dist_water_missing"] = grid["dist_water_mean"].isna().astype(int)
for c in ["dist_water_mean", "dist_water_min"]:
    grid[c] = grid[c].fillna(5000.0)

grid.to_file(DATA / "grid_features_v2.gpkg", driver="GPKG")
grid.drop(columns="geometry").to_csv(DATA / "grid_features_v2.csv", index=False)
print(grid[["dist_underpass_min", "n_underpass"]].describe())
print("saved grid_features_v2")
