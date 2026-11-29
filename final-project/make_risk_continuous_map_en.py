# -*- coding: utf-8 -*-
"""English continuous-color risk map, no overlay points."""
import geopandas as gpd, pandas as pd, numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
from pathlib import Path

plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "sans-serif"]
plt.rcParams["axes.unicode_minus"] = False

DATA = Path(__file__).resolve().parent / "data"
FIG = Path(__file__).resolve().parent / "figures"
UTM = "EPSG:32650"

grid = gpd.read_file(DATA / "grid_risk.gpkg").to_crs(UTM)
dist = gpd.read_file(DATA / "beijing_districts.geojson").to_crs(UTM)

vmax = float(grid["risk"].quantile(0.999))
norm = mcolors.PowerNorm(gamma=0.30, vmin=0, vmax=vmax)
cmap = plt.get_cmap("turbo")

fig, ax = plt.subplots(figsize=(9, 9))
grid.plot(ax=ax, column="risk", cmap=cmap, norm=norm, edgecolor="none")
dist.boundary.plot(ax=ax, color="black", linewidth=0.6)

x0, x1 = ax.get_xlim(); y0, y1 = ax.get_ylim()
ax.annotate("N", xy=(x1 - 0.03*(x1-x0), y0 + 0.16*(y1-y0)), fontsize=16, fontweight="bold", ha="center")
ax.arrow(x1 - 0.03*(x1-x0), y0 + 0.10*(y1-y0), 0, 0.04*(y1-y0), head_width=0.008*(x1-x0), head_length=0.015*(y1-y0), fc="k", ec="k")
sb_x, sb_y = x0 + 0.05*(x1-x0), y0 + 0.04*(y1-y0)
ax.plot([sb_x, sb_x+20000], [sb_y, sb_y], color="k", lw=3)
ax.text(sb_x+10000, sb_y+0.012*(y1-y0), "20 km", ha="center", fontsize=11)

sm = plt.cm.ScalarMappable(cmap=cmap, norm=norm)
cb = fig.colorbar(sm, ax=ax, fraction=0.035, pad=0.02)
cb.set_label("Predicted flood risk P(y=1)", fontsize=12)

ax.set_xlabel("Easting (m, UTM Zone 50N)", fontsize=12)
ax.set_ylabel("Northing (m, UTM Zone 50N)", fontsize=12)
ax.set_title("Predicted urban flood risk in Beijing (GBM, 1-km grid, LODO-CV AUC=0.91)", fontsize=13)
plt.setp(ax.get_xticklabels(), rotation=30, ha="right")
plt.tight_layout()
plt.savefig(FIG / "risk_continuous_map_en.png", dpi=200)
print("saved risk_continuous_map_en.png")
