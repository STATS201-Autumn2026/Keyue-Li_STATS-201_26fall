# -*- coding: utf-8 -*-
"""Pull OSM major roads (motorway/trunk/primary/secondary) for Beijing in tiles."""
import requests, pandas as pd, time
from shapely.geometry import LineString
import geopandas as gpd
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"
TILES = ["39.35,115.35,40.25,116.45", "39.35,116.45,40.25,117.55",
         "40.25,115.35,41.15,116.45", "40.25,116.45,41.15,117.55"]
ENDPOINTS = ["https://overpass.kumi.systems/api/interpreter",
             "https://overpass.private.coffee/api/interpreter",
             "https://overpass-api.de/api/interpreter"]
HEADERS = {"User-Agent": "stats201-student-project/1.0 (coursework)"}

def save_tile(elems, path):
    rows = []
    for e in elems:
        if e["type"] != "way" or "geometry" not in e:
            continue
        coords = [(p["lon"], p["lat"]) for p in e["geometry"]]
        if len(coords) < 2:
            continue
        tags = e.get("tags", {})
        rows.append({"osm_id": e["id"], "geometry": LineString(coords),
                     **{k: tags.get(k) for k in ["highway", "name", "ref", "maxspeed", "lanes"]}})
    gpd.GeoDataFrame(rows, crs=4326).to_pickle(path)

for ti, bbox in enumerate(TILES):
    tp = DATA / f"osm_roads_tile{ti}.pkl"
    if tp.exists():
        print("tile", ti, "exists, skip", flush=True)
        continue
    q = f'[out:json][timeout:600];\nway["highway"~"^(motorway|trunk|primary|secondary)$"]({bbox});\nout geom;'
    for ep in ENDPOINTS:
        ok = False
        for attempt in range(2):
            try:
                t0 = time.time()
                r = requests.post(ep, data={"data": q}, headers=HEADERS, timeout=620)
                r.raise_for_status()
                save_tile(r.json()["elements"], tp)
                print(f"tile{ti} saved via {ep.split('/')[2]} in {time.time()-t0:.0f}s", flush=True)
                ok = True
                break
            except Exception as ex:
                print(f"tile{ti} {ep.split('/')[2]} try{attempt+1} failed: {type(ex).__name__}", flush=True)
                time.sleep(20)
        if ok:
            break
    if not tp.exists():
        print("tile", ti, "ALL FAILED", flush=True)

parts = [pd.read_pickle(DATA / f"osm_roads_tile{i}.pkl") for i in range(4) if (DATA / f"osm_roads_tile{i}.pkl").exists()]
if parts:
    g = gpd.GeoDataFrame(pd.concat(parts, ignore_index=True), crs=4326).drop_duplicates("osm_id")
    g.to_pickle(DATA / "osm_major_roads.pkl")
    print("osm_major_roads.pkl", len(g), "ways (tiles:", len(parts), ")")
print("done")
