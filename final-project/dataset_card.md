---
license: odbl
task_categories:
  - tabular-classification
tags:
  - urban-flood
  - beijing
  - geospatial
  - susceptibility-mapping
---

# Beijing Urban Flood-Point Records and Labeled 1-km Grid (STATS 201)

## Dataset summary

Digitized, geocoded Beijing Water Authority flood-risk records paired with open geospatial features on a 1-km grid covering Beijing municipality (18,187 cells). This revision includes the modeling labels directly in the feature table and retains the raw source files needed to rerun the pipeline.

Authors: Guoyuan Gu, Keyue Li, and Yuwen Zhou, Duke Kunshan University, STATS 201.

Code repository: https://github.com/STATS201-Autumn2026/Keyue-Li_STATS-201_26fall

## Contents

| File or directory | Unit | Description |
|---|---|---|
| `beijing_139_points.csv` | point | 139 typical historic flood points transcribed from the official 2022 flood-risk map |
| `beijing_139_geocoded.csv` | point | Geocoded via Photon, 139/139 matched; original queries and returned names retained |
| `beijing_64_riskpoints.csv` | point | 64 official simulation-based risk points; 58 name-matched for independent validation |
| `beijing_districts_raw.json` | district | Source DataV.GeoAtlas response |
| `beijing_districts.geojson` | district | 16 district polygons used in the pipeline |
| `dem/*.tif` | raster tile | 9 Copernicus GLO-90 source tiles |
| `worldcover_N39E114.tif`, `worldcover_N39E117.tif` | raster tile | ESA WorldCover 2021 v200 source tiles |
| `official_139points.png`, other map PNG/JPG files | image | Official map attachments and digitization references |
| `osm_*.pkl` | cached vector extract | Raw tiled and merged OSM road/tunnel query outputs |
| `grid_features_base.csv/.gpkg` | 1-km grid cell | Terrain and land-cover features |
| `grid_features_v2.csv/.gpkg` | 1-km grid cell | Intermediate water and underpass features |
| `grid_features_v3.csv/.gpkg` | 1-km grid cell | 13 predictors plus `y` and `near_pos` |
| `grid_risk.gpkg` | 1-km grid cell | Final GBM predicted risk per cell |
| `model_metrics.csv` | model | LODO-CV metrics |
| `feature_importance.csv` | feature | Permutation importance |
| `shap_importance.csv` | feature | Mean absolute SHAP values |
| `data_manifest.csv` | file | Byte sizes and SHA-256 checksums for all data files |

## Label definition

- `y=1`: at least one geocoded official historic flood point falls within the grid cell; otherwise `y=0`.
- `near_pos=1`: the grid-cell centroid is within a 1-km buffer around any positive cell.
- Counts: 18,187 total cells, 91 positive cells, 586 buffer cells, and 17,692 training cells. The training pool includes every positive and excludes unlabeled buffer cells.
- Labels are created by `add_labels.py` using a spatial join in EPSG:32650. `train_model.py` checks the stored labels against a fresh spatial join before fitting.

## Processing pipeline

1. `build_grid_features.py`: construct the 1-km grid and derive DEM/WorldCover features.
2. `dist_water.py`: derive mean and minimum distance to water.
3. `pull_osm_tunnels.py` and `pull_osm_roads.py`: query and cache OSM extracts.
4. `geocode_139.py`: geocode the official points with Photon.
5. `merge_osm_features_v1.py` and `merge_road_features.py`: derive underpass and road features.
6. `add_labels.py`: write `y` and `near_pos` to both CSV and GPKG.
7. `train_model.py`: fit logistic regression and GBM, run LODO-CV and independent external validation.

The cached OSM outputs and all raw rasters are included so the pipeline does not depend on rerunning live downloads. Exact versions and commands are documented in the linked code repository.

## Source citations

- Beijing Water Authority (2022). 北京城市积水内涝风险地图. https://swj.beijing.gov.cn/swdt/tzgg/202207/t20220707_2766190.html
- European Space Agency/Copernicus. Copernicus DEM GLO-90. https://doi.org/10.5270/ESA-c5d3d65
- Zanaga et al. (2022). ESA WorldCover 10 m 2021 v200. https://doi.org/10.5281/zenodo.7254221
- OpenStreetMap contributors (2026), ODbL. https://www.openstreetmap.org/copyright ; Overpass API, accessed November 2026.
- Photon geocoding. https://photon.komoot.io/ , accessed November 2026.
- DataV.GeoAtlas areas_v3, Beijing response. https://geo.datav.aliyun.com/areas_v3/bound/110000_full.json

## Validation and limitations

GBM leave-one-district-out CV: ROC-AUC 0.912 and PR-AUC 0.490. For the 58 name-matched official simulation-based points, mean predicted risk is 0.742 versus 0.001 in background cells (Mann-Whitney U p = 3.79e-30).

Official labels cover the central city, sub-center, and Huilongguan-Tiantongyuan; suburban predictions are extrapolations. The 139-point list contains typical government-confirmed locations, not a complete incident register. Predictions are susceptibility rankings, not calibrated probabilities or an engineering basis for flood-control decisions.

## License and reuse

OSM-derived features are ODbL. WorldCover is CC BY 4.0. Copernicus GLO-90 is free and open under its source license with attribution. Official lists are government-published information digitized for research use. DataV.GeoAtlas states that its boundary data are from AutoNavi, version 2021.5, for learning and exchange. Please cite the original sources when reusing derived files.
