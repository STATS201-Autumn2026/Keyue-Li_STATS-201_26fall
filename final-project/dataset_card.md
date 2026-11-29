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

# Beijing Urban Flood-Point Records and 1-km Grid Features (STATS 201)

## Dataset summary

First digitized, geocoded, openly reusable version of the Beijing Water Authority's official flood-risk records, paired with open geospatial features on a 1-km grid covering the Beijing municipality (18,187 cells).

## Contents

| File | Unit | Description |
|---|---|---|
| `beijing_139_points.csv` | point | 139 typical historic flood points transcribed from the official 2022 flood-risk map (id, district, place) |
| `beijing_139_geocoded.csv` | point | same, geocoded via Photon (139/139 matched; five bridges on district borders assigned to the district containing most of the bridge) |
| `beijing_64_riskpoints.csv` | point | 64 official simulation-based risk points (independent validation set; 58 name-matched to coordinates) |
| `grid_features_v3.csv` | 1-km grid cell | 13 features: elevation (mean/min/std), slope, built-up share, water share, distances to water, underpass count/distance, major-road distance/length |
| `grid_risk.csv` (from gpkg) | 1-km grid cell | final GBM predicted risk per cell |

## Source, preparation, and dates

- Labels digitized line-by-line from the Beijing Water Authority flood-risk map (2022 edition, swj.beijing.gov.cn), November 2026.
- Features derived from Copernicus GLO-90 DEM (90 m), ESA WorldCover 2021 (10 m), and OpenStreetMap (Overpass API, accessed 2026-11).
- Grid: 1 km x 1 km, UTM Zone 50N (EPSG:32650); cells clipped to district boundaries.

## Known limitations

- Official labels cover the central city, the sub-center, and Huilongguan-Tiantongyuan; suburban districts have no labels, so predictions there are extrapolations.
- The 139-point list contains "typical" sites, not a complete incident register.
- The label measures government-confirmed flood locations, not every flood event.

## License and reuse

OSM-derived features: ODbL. Official lists are government-published information digitized for research use. DEM/WorldCover under their respective open licenses. Please cite the source datasets when reusing.

## Course-project disclaimer

Prepared for STATS 201 (Duke Kunshan University). Grid-level susceptibility rankings only; not an engineering basis for flood-control decisions.
