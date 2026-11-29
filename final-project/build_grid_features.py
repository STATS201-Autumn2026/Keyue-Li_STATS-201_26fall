# -*- coding: utf-8 -*-
"""Build 1km grid over Beijing + raster features (SRTM, slope, WorldCover).
Adapted from shanghai_flood. UTM zone 50N (EPSG:32650)."""
import geopandas as gpd
import rasterio
import numpy as np
import pandas as pd
from pathlib import Path
from rasterio.features import geometry_mask
from rasterio.merge import merge

DATA = Path(__file__).resolve().parent / "data"

# ---------- mosaic WorldCover 2 tiles ----------
wc_mos = DATA / "worldcover_mosaic.tif"
if not wc_mos.exists():
    srcs = [rasterio.open(DATA / f"worldcover_{t}.tif") for t in ["N39E114", "N39E117"]]
    arr, tr = merge(srcs)
    with rasterio.open(wc_mos, "w", driver="GTiff", height=arr.shape[1], width=arr.shape[2],
                       count=1, dtype="uint8", crs=srcs[0].crs, transform=tr,
                       compress="lzw") as dst:
        dst.write(arr[0], 1)
    for s in srcs:
        s.close()
    print("worldcover mosaic saved")

# ---------- mosaic SRTM 2 tiles ----------
srtm_mos = DATA / "srtm_mosaic.tif"
if not srtm_mos.exists():
    import glob
    tifs = sorted(glob.glob(str(DATA / "dem" / "*.tif")))
    print("srtm tiles:", tifs)
    srcs = [rasterio.open(t) for t in tifs]
    arr, tr = merge(srcs)
    with rasterio.open(srtm_mos, "w", driver="GTiff", height=arr.shape[1], width=arr.shape[2],
                       count=1, dtype="float32", crs=srcs[0].crs, transform=tr,
                       compress="lzw", nodata=srcs[0].nodata) as dst:
        dst.write(arr[0].astype("float32"), 1)
    for s in srcs:
        s.close()
    print("srtm mosaic saved")

# ---------- 1km grid ----------
bj = gpd.read_file(DATA / "beijing_districts.geojson")[["adcode", "name", "geometry"]]
bj = bj.set_crs(4326)
utm = bj.to_crs(32650)
minx, miny, maxx, maxy = utm.total_bounds
xs = np.arange(np.floor(minx / 1000) * 1000, maxx, 1000)
ys = np.arange(np.floor(miny / 1000) * 1000, maxy, 1000)
pts = [(x, y) for x in xs for y in ys]
grid = gpd.GeoDataFrame(geometry=gpd.points_from_xy([p[0] for p in pts], [p[1] for p in pts]), crs=32650)
grid = gpd.GeoDataFrame(geometry=grid.buffer(500, cap_style=3), crs=32650).to_crs(4326)
grid = gpd.sjoin(grid, bj[["name", "geometry"]], predicate="intersects").drop(columns="index_right")
grid = grid.reset_index(drop=True)
grid["cell_id"] = range(len(grid))
print("grid cells:", len(grid))

def cell_stats(raster_path, cell, stat_funcs):
    with rasterio.open(raster_path) as src:
        win = rasterio.windows.from_bounds(*cell.geometry.bounds, src.transform).round_offsets().round_lengths()
        if win.width <= 0 or win.height <= 0:
            return {k: np.nan for k in stat_funcs}
        arr = src.read(1, window=win, masked=True)
        if arr.size == 0 or arr.shape[0] == 0 or arr.shape[1] == 0:
            return {k: np.nan for k in stat_funcs}
        m = geometry_mask([cell.geometry], out_shape=arr.shape, transform=src.window_transform(win), invert=True)
        vals = arr[m]
        vals = vals[vals != src.nodata] if src.nodata is not None else vals
        vals = vals[np.isfinite(vals)]
        if len(vals) == 0:
            return {k: np.nan for k in stat_funcs}
        return {k: f(vals) for k, f in stat_funcs.items()}

rows = []
for _, cell in grid.iterrows():
    rows.append(cell_stats(srtm_mos, cell, {"elev_mean": np.mean, "elev_min": np.min, "elev_std": np.std}))
grid = pd.concat([grid.reset_index(drop=True), pd.DataFrame(rows)], axis=1)
print("elev done")

dem = rasterio.open(srtm_mos)
dem_arr = dem.read(1, masked=True).astype("float32")
grad = np.hypot(*np.gradient(dem_arr.filled(np.nan), dem.res[1] * 111320, dem.res[0] * 111320 * np.cos(np.deg2rad(40))))
slope_raster = DATA / "slope.tif"
with rasterio.open(slope_raster, "w", driver="GTiff", height=dem.height, width=dem.width,
                   count=1, dtype="float32", crs=dem.crs, transform=dem.transform, nodata=np.nan) as dst:
    dst.write(grad.astype("float32"), 1)
rows = []
for _, cell in grid.iterrows():
    rows.append(cell_stats(slope_raster, cell, {"slope_mean": np.mean}))
grid = pd.concat([grid.reset_index(drop=True), pd.DataFrame(rows)], axis=1)
print("slope done")

with rasterio.open(wc_mos) as wc:
    lc = wc.read(1)
    imp = (lc == 50).astype("uint8")
    wat = np.isin(lc, [80, 90]).astype("uint8")
    wtr, wcrs = wc.transform, wc.crs
with rasterio.open(DATA / "built10m.tif", "w", driver="GTiff", height=lc.shape[0], width=lc.shape[1],
                   count=1, dtype="uint8", crs=wcrs, transform=wtr, compress="lzw") as dst:
    dst.write(imp, 1)
with rasterio.open(DATA / "water10m.tif", "w", driver="GTiff", height=lc.shape[0], width=lc.shape[1],
                   count=1, dtype="uint8", crs=wcrs, transform=wtr, compress="lzw") as dst:
    dst.write(wat, 1)

rows = []
for _, cell in grid.iterrows():
    b = cell_stats(DATA / "built10m.tif", cell, {"built_share": np.mean})
    w = cell_stats(DATA / "water10m.tif", cell, {"water_share": np.mean})
    rows.append({**b, **w})
grid = pd.concat([grid.reset_index(drop=True), pd.DataFrame(rows)], axis=1)
print("landcover done")

grid.to_file(DATA / "grid_features_base.gpkg", driver="GPKG")
grid.to_csv(DATA / "grid_features_base.csv", index=False)
print(grid.describe().round(2).to_string())
print("saved grid_features_base.*")
