# -*- coding: utf-8 -*-
"""Add official flood-point labels to the 1-km grid (CSV and GPKG).

y=1 marks a cell containing at least one geocoded official historic flood point.
near_pos=1 marks a cell whose centroid lies within 1 km of any positive cell;
these unlabeled buffer cells are excluded from training, while positive cells
are always retained. Coordinates are handled in UTM Zone 50N (EPSG:32650).
"""
from pathlib import Path

import geopandas as gpd
import pandas as pd

DATA = Path(__file__).resolve().parent / "data"
UTM = "EPSG:32650"


def main() -> None:
    grid = gpd.read_file(DATA / "grid_features_v3.gpkg")
    grid = grid.drop(columns=[c for c in ["y", "near_pos"] if c in grid.columns])
    events = pd.read_csv(DATA / "beijing_139_geocoded.csv").dropna(subset=["lat", "lon"])

    events_g = gpd.GeoDataFrame(
        events,
        geometry=gpd.points_from_xy(events.lon, events.lat),
        crs="EPSG:4326",
    ).to_crs(UTM)
    grid_u = grid.to_crs(UTM)

    joined = gpd.sjoin(
        events_g[["geometry"]],
        grid_u[["cell_id", "geometry"]],
        predicate="within",
    )
    positive_ids = set(joined["cell_id"])
    grid["y"] = grid["cell_id"].isin(positive_ids).astype("int8")

    positive_geometry = grid_u[grid_u["cell_id"].isin(positive_ids)]
    buffer_union = positive_geometry.geometry.buffer(1000).union_all()
    grid["near_pos"] = grid_u.geometry.centroid.within(buffer_union).values.astype("int8")

    train = grid[(grid["near_pos"] == 0) | (grid["y"] == 1)].drop_duplicates("cell_id")
    assert grid["cell_id"].is_unique, "cell_id must uniquely identify each grid cell"
    assert set(grid["y"].unique()) <= {0, 1}, "y must be binary"
    assert int(grid["y"].sum()) == len(positive_ids), "Label count mismatch"
    assert int(train["y"].sum()) == int(grid["y"].sum()), "Training lost positive cells"

    grid.to_file(DATA / "grid_features_v3.gpkg", driver="GPKG")
    grid.drop(columns="geometry").to_csv(DATA / "grid_features_v3.csv", index=False)

    print(f"grid cells: {len(grid)}")
    print(f"geocoded official points: {len(events)}")
    print(f"positive cells (y=1): {len(positive_ids)}")
    print(f"buffer cells (near_pos=1): {int(grid['near_pos'].sum())}")
    print(f"training pool: {len(train)} cells, {int(train['y'].sum())} positives")
    print("saved grid_features_v3.csv and grid_features_v3.gpkg")


if __name__ == "__main__":
    main()
