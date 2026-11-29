# -*- coding: utf-8 -*-
"""PeerJ-style classified risk map for Beijing + official risk points overlay."""
import geopandas as gpd, pandas as pd, numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
from pathlib import Path

plt.rcParams["font.sans-serif"] = ["PingFang SC", "Hiragino Sans GB", "Arial Unicode MS", "sans-serif"]
plt.rcParams["axes.unicode_minus"] = False

DATA = Path(__file__).resolve().parent / "data"
FIG = Path(__file__).resolve().parent / "figures"
UTM = "EPSG:32650"

grid = gpd.read_file(DATA / "grid_risk.gpkg").to_crs(UTM)
dist = gpd.read_file(DATA / "beijing_districts.geojson").to_crs(UTM)
ev = pd.read_csv(DATA / "beijing_139_geocoded.csv").dropna(subset=["lat", "lon"])
evg = gpd.GeoDataFrame(ev, geometry=gpd.points_from_xy(ev.lon, ev.lat), crs=4326).to_crs(UTM)

qs = grid["risk"].quantile([0.90, 0.98]).values
lo, hi = qs[0], qs[1]
def classify(p):
    if p >= hi: return f"High (≥{hi:.3f})"
    if p >= lo: return f"Moderate ({lo:.3f}–{hi:.3f})"
    return f"Low (<{lo:.3f})"
grid["cls"] = grid["risk"].map(classify)
labels = [f"Low (<{lo:.3f})", f"Moderate ({lo:.3f}–{hi:.3f})", f"High (≥{hi:.3f})"]
colors = dict(zip(labels, ["#2166ac", "#fddc3e", "#b2182b"]))
grid["color"] = grid["cls"].map(colors)

fig, ax = plt.subplots(figsize=(9, 9))
grid.plot(ax=ax, color=grid["color"], edgecolor="none")
dist.boundary.plot(ax=ax, color="black", linewidth=0.6)
evg.plot(ax=ax, color="black", markersize=10, marker="o", alpha=0.85)

x0, x1 = ax.get_xlim(); y0, y1 = ax.get_ylim()
ax.annotate("N", xy=(x1 - 0.03*(x1-x0), y0 + 0.16*(y1-y0)), fontsize=16, fontweight="bold", ha="center")
ax.arrow(x1 - 0.03*(x1-x0), y0 + 0.10*(y1-y0), 0, 0.04*(y1-y0), head_width=0.008*(x1-x0), head_length=0.015*(y1-y0), fc="k", ec="k")
sb_x, sb_y = x0 + 0.05*(x1-x0), y0 + 0.04*(y1-y0)
ax.plot([sb_x, sb_x+20000], [sb_y, sb_y], color="k", lw=3)
ax.text(sb_x+10000, sb_y+0.012*(y1-y0), "20 km", ha="center", fontsize=11)

legend = [Patch(facecolor=colors[l], label=l) for l in labels] + \
         [Line2D([0], [0], marker="o", color="w", markerfacecolor="k", markersize=7, label="官方历史积水点 (n=139)")]
ax.legend(handles=legend, loc="upper right", fontsize=11, title="Risk class", title_fontsize=12, framealpha=0.9)

ax.set_xlabel("Easting (m, UTM Zone 50N)", fontsize=12)
ax.set_ylabel("Northing (m, UTM Zone 50N)", fontsize=12)
ax.set_title("北京城市内涝风险分类图（GBM，1km 网格，留一区 CV AUC=0.84）", fontsize=14)
plt.setp(ax.get_xticklabels(), rotation=30, ha="right")
plt.tight_layout()
plt.savefig(FIG / "risk_class_map.png", dpi=200)
print("counts:", grid["cls"].value_counts().to_dict())
print("saved risk_class_map.png")
