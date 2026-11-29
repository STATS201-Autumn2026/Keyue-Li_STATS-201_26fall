# -*- coding: utf-8 -*-
"""Geocode Beijing 139 official waterlogging points via Photon (curl)."""
import pandas as pd, subprocess, json, time, urllib.parse
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"
df = pd.read_csv(DATA / "beijing_139_points.csv")
BBOX = "115.3,39.3,117.6,41.2"

def photon(q):
    url = "https://photon.komoot.io/api/?q=" + urllib.parse.quote(q) + f"&limit=1&bbox={BBOX}"
    try:
        r = subprocess.run(["curl", "-s", "-m", "15", "-A", "Mozilla/5.0", url],
                           capture_output=True, text=True, timeout=20)
        feats = json.loads(r.stdout).get("features", [])
        if feats:
            f = feats[0]
            lon, lat = f["geometry"]["coordinates"]
            p = f["properties"]
            disp = ",".join(str(p.get(k, "")) for k in ["name", "district", "city", "state"])
            return lat, lon, disp[:120]
    except Exception:
        pass
    return None, None, ""

lats, lons, disps, used = [], [], [], []
for i, row in df.iterrows():
    place = str(row["place"]).split("（")[0]
    hit = None
    for q in [f"北京 {row['district']} {place}", f"北京 {place}"]:
        for attempt in range(3):
            lat, lon, disp = photon(q)
            if lat is not None:
                hit = (lat, lon, disp, q)
                break
            time.sleep(2)
        if hit:
            break
        time.sleep(0.5)
    if hit:
        lats.append(hit[0]); lons.append(hit[1]); disps.append(hit[2]); used.append(hit[3])
    else:
        lats.append(None); lons.append(None); disps.append(""); used.append("")
    print(i + 1, "/139", row["place"], "->", "OK" if hit else "MISS", flush=True)

df["lat"] = lats; df["lon"] = lons; df["osm_display"] = disps; df["query_used"] = used
df.to_csv(DATA / "beijing_139_geocoded.csv", index=False)
print("geocoded:", df["lat"].notna().sum(), "/139")
