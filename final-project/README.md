# Beijing Urban Flood Risk: Official Records to a Reproducible 1-km Grid Model

STATS 201 (Introduction to Machine Learning for Social Science, Duke Kunshan University) final project by Guoyuan Gu, Keyue Li, and Yuwen Zhou.

**Question.** Which 1-km grid cells in Beijing are most prone to urban pluvial flooding, and has the Beijing Water Authority's annual flood-point remediation program causally reduced re-flooding at treated sites?

**Headline results.** GBM, leave-one-district-out CV: ROC-AUC 0.912, PR-AUC 0.490 (logistic baseline: 0.860 / 0.197). Independent validation uses the 58 name-matched locations among the Water Authority's 64 simulation-based risk points, none used in training: mean predicted risk 0.742 vs 0.001 background, Mann-Whitney U p = 3.79e-30.

## Reproducibility package

- Code, figures, processed data, and the exact processing pipeline are in this repository.
- Full source and processed data are mirrored in the Hugging Face dataset: https://huggingface.co/datasets/DKU-STATS201-Autumn2026/Keyue_final
- `data_manifest.csv` lists every source and processed data file with byte size and SHA-256 checksum.
- Raw Copernicus and WorldCover GeoTIFFs, cached OSM extracts, official map images, intermediate grids, labels, predictions, and model metrics are retained. The complete raw source package is stored on Hugging Face; GitHub contains the processed data, code, source citations, and checksums, with large rasters linked to Hugging Face rather than duplicated in Git history.

## Repository structure

```
├── data/
│   ├── dem/*.tif                      # 9 source Copernicus GLO-90 tiles
│   ├── worldcover_N39E114.tif         # source ESA WorldCover 2021 tile
│   ├── worldcover_N39E117.tif         # source ESA WorldCover 2021 tile
│   ├── beijing_139_points.csv         # 139 official historic flood points (digitized)
│   ├── beijing_139_geocoded.csv       # Photon geocoding, 139/139 matched
│   ├── beijing_64_riskpoints.csv      # 64 official simulated risk points
│   ├── beijing_districts_raw.json     # source district boundary response
│   ├── beijing_districts.geojson      # 16 district boundaries used by the pipeline
│   ├── osm_*.pkl                      # cached OSM road/tunnel extracts
│   ├── grid_features_base.csv/.gpkg   # terrain and land-cover features
│   ├── grid_features_v2.csv/.gpkg     # plus water and underpass features
│   ├── grid_features_v3.csv/.gpkg     # 18,187 cells, 13 features, y, near_pos
│   ├── grid_risk.gpkg                 # final per-cell predicted risk
│   ├── model_metrics.csv              # LODO-CV metrics
│   ├── feature_importance.csv         # permutation importance
│   └── shap_importance.csv            # mean |SHAP| per feature
├── build_grid_features.py             # DEM + WorldCover -> base grid
├── dist_water.py                      # water-distance features
├── pull_osm_tunnels.py                # OSM tunnels/underpasses (Overpass)
├── pull_osm_roads.py                  # OSM major roads (Overpass)
├── geocode_139.py                     # geocode official points via Photon
├── merge_osm_features_v1.py           # underpass features -> grid (v2)
├── merge_road_features.py             # road features -> grid (v3)
├── add_labels.py                      # spatial join -> y and near_pos
├── train_model.py                     # training, LODO-CV, external validation
├── make_*.py                          # figures and maps
└── build_report_pdf.py                # report PDF
```

## Grid labels and training pool

`grid_features_v3.csv` and `grid_features_v3.gpkg` contain the same `cell_id`, `y`, and `near_pos` values.

| Field | Definition |
|---|---|
| `y` | 1 if at least one geocoded official historic flood point falls within the cell; otherwise 0 |
| `near_pos` | 1 if the cell centroid is within a 1-km buffer around any positive cell; otherwise 0 |

There are 139 geocoded points in 91 positive cells. The training pool retains all 91 positives plus unlabeled cells outside the buffer, giving 17,692 rows. The label represents government-confirmed historic flood locations, not a complete event register.

## Setup and rerun

```bash
pip install -r requirements.txt
python build_grid_features.py
python dist_water.py
python pull_osm_tunnels.py
python pull_osm_roads.py
python merge_osm_features_v1.py
python merge_road_features.py
python add_labels.py
python train_model.py
python make_risk_continuous_map_en.py
python make_risk_continuous_dots_en.py
python make_figures_en.py
python make_validation_figure.py
python make_shap_map.py
python build_report_pdf.py
```

The OSM and Photon steps require network access. Their cached outputs are included so the later stages can also be rerun offline. `train_model.py` verifies that the stored labels still match a fresh spatial join.

Expected headline output: GBM AUC 0.912, PR-AUC 0.490, validation p approximately 4e-30.

## Source citations

| Data | Source and exact access point | Local source files | Processing |
|---|---|---|---|
| 139 historic points; 64 simulation-based points | Beijing Water Authority (2022), [北京城市积水内涝风险地图](https://swj.beijing.gov.cn/swdt/tzgg/202207/t20220707_2766190.html) | official map PNG/JPG files and digitized point CSVs | Manual transcription; Photon geocoding for the 139 points |
| Elevation | ESA/Copernicus, [Copernicus DEM GLO-90](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM), DOI: https://doi.org/10.5270/ESA-c5d3d65 | `data/dem/*.tif` | Mosaic, grid statistics, slope gradient |
| Land cover | Zanaga et al. (2022), [ESA WorldCover 10 m 2021 v200](https://doi.org/10.5281/zenodo.7254221), CC BY 4.0 | `data/worldcover_N39E114.tif`, `data/worldcover_N39E117.tif` | Mosaic; built-up class 50; water classes 80/90 |
| Roads and tunnels | [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL; [Overpass API](https://wiki.openstreetmap.org/wiki/Overpass_API), accessed 2026-11 | `data/osm_*.pkl` | Cached tiled queries; grid distances, counts, and lengths |
| Geocoding | [Photon](https://photon.komoot.io/), accessed 2026-11 | `data/beijing_139_geocoded.csv` | Original queries and returned display names retained |
| District boundaries | [DataV.GeoAtlas](https://datav.aliyun.com/portal/school/atlas/area_selector), areas_v3, [Beijing full boundary response](https://geo.datav.aliyun.com/areas_v3/bound/110000_full.json) | `data/beijing_districts_raw.json`, `data/beijing_districts.geojson` | 16 district polygons; LODO-CV groups and grid construction |

## License and responsible use

OSM-derived data are under ODbL. WorldCover is CC BY 4.0. Copernicus GLO-90 is free and open under its source license with attribution. Official flood-point lists are government-published information digitized for research use. DataV.GeoAtlas states that its boundary data are from AutoNavi, version 2021.5, for learning and exchange.

Predictions are grid-level susceptibility rankings, not calibrated probabilities or an engineering basis for flood-control decisions. Official labels cover the central city, sub-center, and Huilongguan-Tiantongyuan; suburban predictions are extrapolations.
