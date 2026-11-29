# -*- coding: utf-8 -*-
"""Add major-road features (dist_road_min, road_len_km) to Beijing grid -> v3."""
import geopandas as gpd, pandas as pd, numpy as np
from scipy.spatial import cKDTree
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"
UTM = "EPSG:32650"

grid = gpd.read_file(DATA / "grid_features_v2.gpkg")
roads = pd.read_pickle(DATA / "osm_major_roads.pkl")
print("grid", len(grid), "roads", len(roads))

grid_u = grid.to_crs(UTM)
roads_u = gpd.GeoDataFrame(roads, crs=4326).to_crs(UTM)
cent = grid_u.geometry.centroid
cxy = np.array([(p.x, p.y) for p in cent])

def lines_to_points(gdf, step=200.0):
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

rp = lines_to_points(roads_u)
print("road sample points:", len(rp))
tree = cKDTree(rp)
d_road, _ = tree.query(cxy)
grid["dist_road_min"] = d_road

# 每格主干道总长（km）：路段与网格求交
roads_clip = gpd.overlay(roads_u[["geometry"]], grid_u[["cell_id", "geometry"]], how="intersection")
roads_clip["seg_len_km"] = roads_clip.geometry.length / 1000.0
rlen = roads_clip.groupby("cell_id")["seg_len_km"].sum()
grid["road_len_km"] = grid["cell_id"].map(rlen).fillna(0.0)

grid.to_file(DATA / "grid_features_v3.gpkg", driver="GPKG")
grid.drop(columns="geometry").to_csv(DATA / "grid_features_v3.csv", index=False)
print(grid[["dist_road_min", "road_len_km"]].describe())
print("saved grid_features_v3")
