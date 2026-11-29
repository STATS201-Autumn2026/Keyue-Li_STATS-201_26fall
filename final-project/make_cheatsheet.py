# -*- coding: utf-8 -*-
"""Appendix A cheat-sheet diagram: question -> data -> method -> evaluation -> evidence -> revision."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "figures" / "cheatsheet_en.png"

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9})

fig, ax = plt.subplots(figsize=(11.5, 6.9), dpi=200)
ax.set_xlim(0, 115); ax.set_ylim(0, 68); ax.axis("off")

C = {"q": "#4C72B0", "d": "#55A868", "m": "#8172B3",
     "e": "#C44E52", "v": "#DD8452", "r": "#64B5AC"}

H = 20  # box height
Y1, Y2 = 42, 12  # row tops' bottom-y

boxes = [
    ("q",  2, Y1, 32, H, "QUESTION",
     ["Which 1-km cells in Beijing are",
      "most flood-prone? Did remediation",
      "causally reduce re-flooding at",
      "treated sites?"], C["q"]),
    ("d", 40, Y1, 34, H, "DATA & MEASUREMENT",
     ["Unit: 1-km grid cell (n = 18,187)",
      "Label: 139 official flood points from",
      "the Water Authority map (2022 ed.)",
      "Features: DEM, WorldCover, OSM roads",
      "and underpasses",
      "Validation: 64 official simulated risk",
      "points, never used in training"], C["d"]),
    ("m", 80, Y1, 33, H, "METHOD",
     ["GBM vs logistic baseline (13 features)",
      "Rare positives (0.5%): model selection",
      "on PR-AUC",
      "Causal design: staggered DiD",
      "(Callaway & Sant'Anna 2021)"], C["m"]),
    ("e", 80, Y2, 33, H, "EVALUATION",
     ["Leave-one-district-out CV (10 folds):",
      "tests spatial generalization,",
      "not random splits",
      "External check: Mann-Whitney U on the",
      "64 official simulated risk points"], C["e"]),
    ("v", 40, Y2, 34, H, "EVIDENCE",
     ["GBM AUC 0.912 / PR-AUC 0.490",
      "vs logistic 0.860 / 0.197",
      "Official risk cells: mean risk 0.742 vs",
      "background 0.001 (p = 3.8e-30)"], C["v"]),
    ("r",  2, Y2, 32, H, "REVISION",
     ["Media-compiled labels replaced by",
      "the official ledger (3x positives)",
      "Road-network features added:",
      "AUC 0.844 -> 0.912"], C["r"]),
]

def draw_box(x, y, w, h, title, lines, color):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.6,rounding_size=1.2",
                                fc="white", ec=color, lw=2.2, zorder=2))
    ax.add_patch(FancyBboxPatch((x, y + h - 4.4), w, 3.8, boxstyle="round,pad=0.6,rounding_size=1.2",
                                fc=color, ec=color, lw=0, zorder=3))
    ax.text(x + w / 2, y + h - 2.6, title, ha="center", va="center",
            fontsize=9.5, fontweight="bold", color="white", zorder=4)
    ax.text(x + w / 2, y + h - 6.4, "\n".join(lines), ha="center", va="top",
            fontsize=8.2, color="#222222", linespacing=1.45, zorder=4)

for key, x, y, w, h, title, lines, color in boxes:
    draw_box(x, y, w, h, title, lines, color)

def arrow(p1, p2, color="#555555", style="-", conn="arc3,rad=0"):
    ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle="-|>", mutation_scale=16,
                                 lw=2, color=color, linestyle=style,
                                 connectionstyle=conn, zorder=1))

arrow((34.6, 52), (39.4, 52))          # Q -> Data
arrow((74.6, 52), (79.4, 52))          # Data -> Method
arrow((96.5, 41.4), (96.5, 32.6))      # Method -> Evaluation
arrow((79.4, 22), (74.6, 22))          # Evaluation -> Evidence
arrow((39.4, 22), (34.6, 22))          # Evidence -> Revision
# feedback: evaluation back to measurement (dashed)
arrow((86, 32.6), (72, 41.4), color=C["e"], style=(0, (5, 3)), conn="arc3,rad=0.18")
ax.text(55, 37.2, "if validation fails: fix label coverage / features",
        fontsize=7.8, color=C["e"], style="italic", ha="center", va="center")

ax.add_patch(FancyBboxPatch((2, 1), 66, 7.5, boxstyle="round,pad=0.5,rounding_size=1",
                            fc="#FBF3D5", ec="#C9A227", lw=1.4, zorder=2))
ax.text(4, 6.2, "KEY ASSUMPTION", fontsize=8.5, fontweight="bold", color="#8a6d1a")
ax.text(4, 3.6, "The official list represents the true spatial distribution of flood-prone locations.",
        fontsize=8.6, color="#333333")
ax.add_patch(FancyBboxPatch((72, 1), 41, 7.5, boxstyle="round,pad=0.5,rounding_size=1",
                            fc="#E8F0E9", ec="#55A868", lw=1.4, zorder=2))
ax.text(74, 6.2, "COMPARISONS", fontsize=8.5, fontweight="bold", color="#2e6b40")
ax.text(74, 4.2, "Logistic vs GBM", fontsize=8.6, color="#333333")
ax.text(74, 2.2, "predicted risk vs official 64 simulated risk points", fontsize=8.6, color="#333333")

fig.savefig(OUT, bbox_inches="tight", facecolor="white")
print("saved", OUT)
