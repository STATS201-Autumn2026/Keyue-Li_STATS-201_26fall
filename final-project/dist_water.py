# -*- coding: utf-8 -*-
"""Distance-to-water per grid cell (Beijing), vectorized."""
import rasterio, numpy as np, pandas as pd, geopandas as gpd
from scipy import ndimage
from rasterio.features import rasterize
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"

grid = gpd.read_file(DATA / "grid_features_base.gpkg")[["cell_id", "geometry"]]

with rasterio.open(DATA / "worldcover_mosaic.tif") as wc:
    wat = np.isin(wc.read(1), [80, 90]).astype("uint8")
    transform = wc.transform

h, w = wat.shape[0] // 4 * 4, wat.shape[1] // 4 * 4
wat4 = wat[:h, :w].reshape(h // 4, 4, w // 4, 4).max(axis=(1, 3))
dist = ndimage.distance_transform_edt(1 - wat4).astype("float32") * 40.0
tr4 = rasterio.Affine(transform.a * 4, transform.b, transform.c,
                      transform.d, transform.e * 4, transform.f)

cell_arr = rasterize(((g, cid) for g, cid in zip(grid.geometry, grid.cell_id)),
                     out_shape=dist.shape, transform=tr4, fill=-1, dtype="int32")
flat_cell = cell_arr.ravel(); flat_dist = dist.ravel()
ok = flat_cell >= 0
df = pd.DataFrame({"cell_id": flat_cell[ok], "dist_water": flat_dist[ok]})
agg = df.groupby("cell_id").agg(dist_water_mean=("dist_water", "mean"),
                                dist_water_min=("dist_water", "min")).reset_index()

base = gpd.read_file(DATA / "grid_features_base.gpkg")
base = base.drop(columns=[c for c in ["dist_water_mean", "dist_water_min"] if c in base.columns])
base = base.merge(agg, on="cell_id", how="left")
base.to_file(DATA / "grid_features_base.gpkg", driver="GPKG")
base.to_csv(DATA / "grid_features_base.csv", index=False)
print(base.dist_water_mean.describe().round(0).to_string())
print("saved.")
