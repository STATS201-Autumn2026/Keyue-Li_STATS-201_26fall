"""NeurIPS-style research roadmap figure for the Beijing flood project."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

plt.rcParams["font.family"] = "DejaVu Sans"

# Muted NeurIPS-like palette
INK = "#1a2233"
SUB = "#5a6472"
BLUE = ("#e8f0fb", "#3b6fb5")
GREEN = ("#e9f4ec", "#3d8b5f")
RED = ("#fbeef0", "#b04a5a")
AMBER = ("#fdf4e3", "#b98a2e")
PURPLE = ("#f2ecf9", "#7a5aa8")
GRAY = "#c3cad4"

fig = plt.figure(figsize=(15, 9), dpi=200)
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, 150)
ax.set_ylim(0, 90)
ax.axis("off")
fig.patch.set_facecolor("white")

def card(x, y, w, h, title, body, palette, dashed=False, title_size=10.5, body_size=8.6):
    fill, edge = palette
    box = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.6,rounding_size=1.6",
        linewidth=1.1 if not dashed else 1.2,
        edgecolor=edge, facecolor=fill,
        linestyle="--" if dashed else "-",
        zorder=3,
    )
    ax.add_patch(box)
    ax.text(x + w / 2, y + h - 3.4, title, ha="center", va="top",
            fontsize=title_size, fontweight="bold", color=INK, zorder=4)
    if body:
        ax.text(x + w / 2, y + h - 8.2, body, ha="center", va="top",
                fontsize=body_size, color=SUB, linespacing=1.55, zorder=4)

def arrow(x1, y1, x2, y2, color=GRAY, dashed=False, rad=0.0, lw=1.3):
    a = FancyArrowPatch((x1, y1), (x2, y2),
                        arrowstyle="-|>", mutation_scale=11,
                        linewidth=lw, color=color,
                        linestyle="--" if dashed else "-",
                        connectionstyle=f"arc3,rad={rad}", zorder=2)
    ax.add_patch(a)

# ---------- Title ----------
ax.text(75, 86, "Beijing Urban Flood Risk: Evidence, Learning, and Decision Research",
        ha="center", fontsize=15.5, fontweight="bold", color=INK)
ax.text(75, 82.4, "Solid = completed   ·   Dashed amber = data request pending   ·   Dashed purple = pre-specified frontier design",
        ha="center", fontsize=9, color=SUB)

# ---------- Column headers ----------
for x, label, col in [(16, "E V I D E N C E", BLUE[1]),
                      (63, "L E A R N I N G", GREEN[1]),
                      (115, "D E C I S I O N  R E S E A R C H", RED[1])]:
    ax.text(x, 77.5, label, ha="center", fontsize=10.5, fontweight="bold", color=col)
ax.plot([3, 147], [75.6, 75.6], color="#e3e7ee", lw=1)

# ---------- Evidence column ----------
card(3, 63, 26, 10.5, "Official flood points", "139 points · BWA 2022 map\n91 positive grid cells", BLUE)
card(3, 51.5, 26, 10.5, "Copernicus GLO-90", "Elevation and slope", BLUE)
card(3, 40, 26, 10.5, "ESA WorldCover 2021", "Land cover", BLUE)
card(3, 28.5, 26, 10.5, "OpenStreetMap", "Trunk roads + underpasses", BLUE)
card(3, 12, 26, 13, "Beijing Water Authority",
     "Information-disclosure request\nQuery No. Y26047901\nAnnual records + remediation dates",
     AMBER, dashed=True, body_size=8.2)

# ---------- Learning column ----------
card(50, 61, 26, 13, "1-km grid dataset",
     "18,187 cells · 13 predictors\n17,692 training rows", GREEN)
card(50, 45.5, 26, 13, "Reproducible pipeline",
     "add_labels.py + train_model.py\nmanifest + SHA-256\nGitHub + Hugging Face", GREEN)
card(50, 30, 26, 13, "Spatial model evaluation",
     "GBM vs logistic, identical folds\nleave-one-district-out CV\nROC-AUC 0.912 · PR-AUC 0.490", GREEN)
card(50, 14.5, 26, 13, "Independent validation",
     "58 official simulation risk points\nMann–Whitney p = 3.79e-30", GREEN)

# ---------- Decision research column ----------
card(92, 64, 23, 10.5, "1 · Measurement", "Blind geocode audit\nSuburban label completion", RED, body_size=8.2)
card(92, 52.5, 23, 10.5, "2 · Explanation", "PCA + clustering of\nrecurring flood profiles", RED, body_size=8.2)
card(92, 41, 23, 10.5, "3 · Prediction", "Cell-storm panel, forecast\nrainfall, temporal holdout", RED, body_size=8.2)
card(92, 29.5, 23, 10.5, "4 · Causal inference", "Staggered DiD, ATT(g,t)\npre-trends + placebos", RED, body_size=8.2)
card(92, 18, 23, 10.5, "5 · Optimization", "Fixed-budget site selection\nvs GBM ranking", RED, body_size=8.2)
card(120, 41, 27, 23.5, "6 · Frontier:\nspatial leakage",
     "0.5 / 1 / 2 km buffers\naround treatment sites\n\nPositive or negative\nspillover of remediation",
     RED, body_size=8.4)

# ---------- Edges: evidence -> grid ----------
for y0 in (68.2, 56.7, 45.2, 33.7):
    arrow(29.6, y0, 49, 67.5, rad=0.12 if y0 > 50 else -0.12)

# Learning chain
arrow(63, 60.4, 63, 59.1)
arrow(63, 44.9, 63, 43.6)
arrow(63, 29.4, 63, 28.1)

# Model -> decision branches
targets = [69.2, 57.7, 46.2, 34.7, 23.2]
for t in targets:
    arrow(76.6, 36.5, 91, t, rad=0.1 if t > 40 else -0.1, color="#d8a7ae")
arrow(76.6, 36.5, 119, 52.7, rad=-0.18, color="#d8a7ae")

# Pending data -> causal
arrow(29.6, 18.5, 91, 31.5, color=AMBER[1], dashed=True, rad=-0.15)
ax.text(60, 10.8, "annual panel (pending)", fontsize=8.2, color=AMBER[1],
        ha="center", style="italic")

# ---------- Frontier band ----------
band = FancyBboxPatch((3, 1.5), 144, 7.2,
                      boxstyle="round,pad=0.4,rounding_size=1.4",
                      facecolor=PURPLE[0], edgecolor=PURPLE[1],
                      linewidth=1.1, linestyle="--", zorder=1)
ax.add_patch(band)
ax.text(5.5, 5.1, "Frontier method", fontsize=9.5, fontweight="bold",
        color=PURPLE[1], va="center")
ax.text(24, 5.1,
        "Miao et al. (2026), Nature Sustainability: spatial-leakage staggered DiD on 129,982 restoration projects, 5/10 km buffers",
        fontsize=8.8, color=INK, va="center")
arrow(106, 5.1, 112, 5.1, color=PURPLE[1])
ax.text(114, 5.1,
        "Beijing adaptation: treatment = drainage remediation,\noutcome = repeat flooding, ATT(g,t), not-yet-treated +\nmatched never-treated controls",
        fontsize=8.2, color=INK, va="center", linespacing=1.5)

fig.savefig("/Users/keyue/Desktop/STATS 201/final_pre/roadmap_neurips.png",
            dpi=200, facecolor="white", bbox_inches="tight", pad_inches=0.25)
print("saved")
