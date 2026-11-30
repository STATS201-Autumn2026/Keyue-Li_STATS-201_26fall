# Beijing Urban Flood Risk: Official Records to a Reproducible 1-km Grid Model

STATS 201 (Introduction to Machine Learning for Social Science, Duke Kunshan University) final project.

**Question.** Which 1-km grid cells in Beijing are most prone to urban pluvial flooding, and has the Beijing Water Authority's annual flood-point remediation program causally reduced re-flooding at treated sites?

**Headline results.** GBM, leave-one-district-out CV: ROC-AUC 0.912, PR-AUC 0.490 (logistic baseline: 0.860 / 0.197). Independent validation against the Water Authority's 64 simulation-based risk points (never used in training): mean predicted risk 0.742 vs 0.001 background, Mann-Whitney U p = 3.79e-30.

## Project method map (Appendix A)

![Appendix A project method map: question -> data -> method -> evaluation -> evidence -> revision](figures/cheatsheet_en.png)

Editable source: [docs/cheatsheet.drawio](docs/cheatsheet.drawio) (open with draw.io / diagrams.net).

## Repository structure

```
├── data/                     # processed data (large rasters excluded, see Data sources)
│   ├── beijing_139_points.csv         # 139 official historic flood points (digitized)
│   ├── beijing_139_geocoded.csv       # geocoded version (Photon), 139/139 matched
│   ├── beijing_64_riskpoints.csv      # 64 official simulated risk points (validation)
│   ├── beijing_districts.geojson      # 16 district boundaries
│   ├── grid_features_v3.csv/.gpkg     # 18,187 1-km cells x 13 features
│   ├── grid_risk.gpkg                 # final per-cell predicted risk
│   ├── model_metrics.csv              # LODO-CV metrics
│   ├── feature_importance.csv         # permutation importance
│   └── shap_importance.csv            # mean |SHAP| per feature
├── figures/                  # all report figures (English)
├── build_grid_features.py    # DEM + WorldCover -> grid features
├── dist_water.py             # water-distance features
├── pull_osm_tunnels.py       # OSM tunnels/underpasses (tiled, resumable)
├── pull_osm_roads.py         # OSM major roads (tiled, resumable)
├── geocode_139.py            # geocode official points via Photon
├── merge_osm_features_v1.py  # underpass features -> grid (v2)
├── merge_road_features.py    # road features -> grid (v3)
├── train_model.py            # training, LODO-CV, independent validation
├── make_risk_continuous_map_en.py   # Figure 1
├── make_risk_continuous_dots_en.py  # Figure 2
├── make_figures_en.py               # classified map + feature importance (Figure 3)
├── make_validation_figure.py        # Figure 4
├── make_shap_map.py                 # Figure A2 (SHAP spatial maps)
└── build_report_pdf.py              # report PDF
```

## Setup and rerun

```bash
pip install -r requirements.txt
python build_grid_features.py   # needs DEM/WorldCover rasters, see below
python dist_water.py
python pull_osm_tunnels.py      # network access to Overpass API
python pull_osm_roads.py
python merge_osm_features_v1.py
python merge_road_features.py
python train_model.py           # -> data/model_metrics.csv, figures/risk maps
python make_risk_continuous_map_en.py && python make_risk_continuous_dots_en.py
python make_figures_en.py && python make_validation_figure.py && python make_shap_map.py
python build_report_pdf.py
```

Expected headline output: GBM AUC 0.912, PR-AUC 0.490, validation p ≈ 4e-30.

## Data sources

| Data | Source | Notes |
|---|---|---|
| 139 historic flood points, 64 simulated risk points | Beijing Water Authority flood-risk map, 2022 ed. (swj.beijing.gov.cn) | digitized manually from the official high-resolution attachment |
| Elevation | Copernicus GLO-90 DEM | 9 tiles N39-41 x E115-117; download links in `data/dem/` |
| Land cover | ESA WorldCover 2021 (10 m) | 2 tiles; large rasters not committed |
| Roads, tunnels | OpenStreetMap (ODbL) | pulled via Overpass API, 2026-11 |
| District boundaries | public GeoJSON (DataV.GeoAtlas) | 16 districts |

Large rasters (`data/dem/*.tif`, `data/worldcover_*.tif`, `data/*mosaic.tif`, `data/slope.tif`, `data/built10m.tif`, `data/water10m.tif`) are excluded via `.gitignore`; re-download from the sources above to rerun the feature pipeline.

## License / access

OSM-derived data under ODbL. Official flood-point lists are government-published information; digitized here for research use. This is a course project; predictions are grid-level susceptibility rankings, not an engineering basis for flood-control decisions.
