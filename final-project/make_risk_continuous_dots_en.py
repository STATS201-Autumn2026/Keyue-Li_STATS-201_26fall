# -*- coding: utf-8 -*-
"""English continuous risk map WITH official points (Figure 2)."""
import geopandas as gpd, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
from matplotlib.lines import Line2D
from pathlib import Path

plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "sans-serif"]
plt.rcParams["axes.unicode_minus"] = False

DATA = Path(__file__).resolve().parent / "data"
FIG = Path(__file__).resolve().parent / "figures"
UTM = "EPSG:32650"

grid = gpd.read_file(DATA / "grid_risk.gpkg").to_crs(UTM)
dist = gpd.read_file(DATA / "beijing_districts.geojson").to_crs(UTM)
ev = pd.read_csv(DATA / "beijing_139_geocoded.csv").dropna(subset=["lat", "lon"])
evg = gpd.GeoDataFrame(ev, geometry=gpd.points_from_xy(ev.lon, ev.lat), crs=4326).to_crs(UTM)

vmax = float(grid["risk"].quantile(0.999))
norm = mcolors.PowerNorm(gamma=0.30, vmin=0, vmax=vmax)
cmap = plt.get_cmap("turbo")

fig, ax = plt.subplots(figsize=(9, 9))
grid.plot(ax=ax, column="risk", cmap=cmap, norm=norm, edgecolor="none")
dist.boundary.plot(ax=ax, color="black", linewidth=0.6)
evg.plot(ax=ax, facecolor="none", edgecolor="black", linewidth=0.9, markersize=26, marker="o", alpha=0.95)

x0, x1 = ax.get_xlim(); y0, y1 = ax.get_ylim()
ax.annotate("N", xy=(x1 - 0.03*(x1-x0), y0 + 0.16*(y1-y0)), fontsize=16, fontweight="bold", ha="center")
ax.arrow(x1 - 0.03*(x1-x0), y0 + 0.10*(y1-y0), 0, 0.04*(y1-y0), head_width=0.008*(x1-x0), head_length=0.015*(y1-y0), fc="k", ec="k")
sb_x, sb_y = x0 + 0.05*(x1-x0), y0 + 0.04*(y1-y0)
ax.plot([sb_x, sb_x+20000], [sb_y, sb_y], color="k", lw=3)
ax.text(sb_x+10000, sb_y+0.012*(y1-y0), "20 km", ha="center", fontsize=11)

sm = plt.cm.ScalarMappable(cmap=cmap, norm=norm)
cb = fig.colorbar(sm, ax=ax, fraction=0.035, pad=0.02)
cb.set_label("Predicted flood risk P(y=1)", fontsize=12)

legend = [Line2D([0], [0], marker="o", color="w", markerfacecolor="none",
                 markeredgecolor="black", markersize=8, label="Official historic flood points (n=139)")]
ax.legend(handles=legend, loc="upper right", fontsize=10.5, framealpha=0.9)

ax.set_xlabel("Easting (m, UTM Zone 50N)", fontsize=12)
ax.set_ylabel("Northing (m, UTM Zone 50N)", fontsize=12)
ax.set_title("Predicted risk surface vs official historic flood points (GBM, 1-km grid)", fontsize=13)
plt.setp(ax.get_xticklabels(), rotation=30, ha="right")
plt.tight_layout()
plt.savefig(FIG / "risk_continuous_dots_en.png", dpi=200)
print("saved risk_continuous_dots_en.png")
