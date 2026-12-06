# Mapping and Evaluating Urban Flood Risk in Beijing: From Official Flood-Point Records to a Reproducible 1-km Grid Model

**Guoyuan Gu · Keyue Li · Yuwen Zhou | Team 3 | STATS 201, Autumn 2026 | Duke Kunshan University**

[Final paper](./final-project/STATS201_Beijing_Flood_Report.pdf) · [A0 poster](./final-project/Team3_Beijing_Flood_A0.pdf) · [Code and research artifacts](./final-project/) · [Project dataset](https://huggingface.co/datasets/DKU-STATS201-Autumn2026/Keyue_final)

## Acknowledgements and author contributions

**Course submission.** Submitted to STATS 201 Introduction to Machine Learning for Social Science, instructed by Prof. Luyao (Sunshine) Zhang, Duke Kunshan University.

**Project acknowledgement.** This project began in STATS 201, Machine Learning for Social Science, at Duke Kunshan University. We thank Prof. Luyao Zhang, our course instructor and research mentor, for guidance on the reproducibility requirements and the frontier-method component, which led us to add the pinned dataset revisions and the pre-specified causal roadmap. We thank our peer reviewers in the course (class-only review IDs) for feedback that led to the revised data-source citations and the explicit labeling of proposed versus observed results.

**Team contribution statement.** Guoyuan Gu: report revision and integration, future research roadmap and causal design, frontier-method adaptation. Keyue Li: data pipeline and geocoding, model training and validation, reproducibility package (GitHub and Hugging Face releases), poster production. Yuwen Zhou: [TODO: confirm with teammate before submission]. Shared work: research question, digitization audit of the official flood points, and report editing; Keyue Li verified the headline results; all authors approved this version.

## Poster

[![A0 exhibition poster: Beijing urban flood susceptibility from official records to a reproducible 1-km grid model](./final-project/poster_preview.png)](./final-project/Team3_Beijing_Flood_A0.pdf)

[Open the A0 poster PDF](./final-project/Team3_Beijing_Flood_A0.pdf) · **Editable team design:** [Canva](https://www.canva.com/design/DAHc33wmpjI/V3VTdn0BO1YahZcJLCohqw/edit) (subject to sharing permissions).

A0 landscape poster (1189 x 841 mm), adapted from the course Canva master.

## Table of contents

[Question and contribution](#question-and-contribution) · [Data and paper](#data-and-paper) · [Method map](#method-map) · [Frontier comparison](#frontier-comparison) · [Findings and reproduction](#findings-and-reproduction) · [Roadmap and SDG](#roadmap-and-sdg) · [Review and revisions](#review-and-revisions) · [Learning and handoff](#learning-and-handoff) · [Statements and references](#statements-and-references)

## Question and contribution

Which 1-km grid cells in Beijing are most susceptible to urban pluvial flooding, and can a model trained on official historic flood points rank risk in districts it has never seen? The intended beneficiaries are municipal drainage planners and researchers who need a reproducible, transferable susceptibility baseline rather than another black-box risk map.

Closest published work: Tang (2026) used the same 139 Beijing waterlogging points with XGBoost and spatially varying coefficients (AUC 0.913), with prediction and spatial interpretation as the endpoint. Our contribution: (1) a fully reproducible pipeline from raw sources to labels with SHA-256 manifests; (2) leave-one-district-out validation of geographic transfer; (3) independent external validation against 58 official hydrodynamic simulation risk points; (4) a pre-specified roadmap from susceptibility mapping to causal evaluation of remediation.

[![Figure 1. Beijing predicted flood susceptibility across 18,187 1-km cells](./final-project/figures/risk_continuous_map_en.png)](./final-project/figures/risk_continuous_map_en.png)

**Project paper.** [Final report PDF](./final-project/STATS201_Beijing_Flood_Report.pdf) (four pages plus references, statements and Appendices A-D); [progress report](./final-project/STATS201_Progress_Report_Beijing_Flood.pdf). **Project repository.** https://github.com/STATS201-Autumn2026/Keyue-Li_STATS-201_26fall, pinned at commit [`a5a04dd`](https://github.com/STATS201-Autumn2026/Keyue-Li_STATS-201_26fall/commit/a5a04dd) (main, 2026-12-06).

## Data and paper

| Major dataset | Hugging Face dataset and revision | Associated dataset paper | Scope and reuse |
|---|---|---|---|
| Beijing flood-point records and labeled 1-km grid | [Dataset card](https://huggingface.co/datasets/DKU-STATS201-Autumn2026/Keyue_final), revision [`be755a2`](https://huggingface.co/datasets/DKU-STATS201-Autumn2026/Keyue_final/tree/be755a297b5489e87c2d47702add8728b4e7bc92) | No associated paper by the creators; dataset card in the repository ([`final-project/dataset_card.md`](./final-project/dataset_card.md)) and on Hugging Face | 18,187 1-km cells covering Beijing municipality, features from 2021-2022 sources, ODbL/CC BY 4.0 components |
| Beijing Water Authority flood-risk map, 2022 ed. | Included above (digitized points) | Government publication, no DOI; [official notice](https://swj.beijing.gov.cn/swdt/tzgg/202207/t20220707_2766190.html) | 139 historic points + 64 simulation-based risk points; government-published information digitized for research use |
| Copernicus DEM GLO-90 | `data/dem/*.tif` on Hugging Face | ESA/Copernicus, DOI 10.5270/ESA-c5d3d65 | 9 tiles N39-41 x E115-117; free and open with attribution |
| ESA WorldCover 2021 v200 (10 m) | `worldcover_*.tif` on Hugging Face | Zanaga et al. (2022), DOI 10.5281/zenodo.7254221 | 2 tiles; CC BY 4.0 |
| OpenStreetMap roads and underpasses | `osm_*.pkl` on Hugging Face | OpenStreetMap contributors, ODbL; via Overpass API, accessed 2026-11 | Cached tiled extracts; grid distances, counts, lengths |

How one record becomes a measure: each digitized official flood point is geocoded (Photon), snapped to the 1-km grid, and a cell is labeled `y = 1` if at least one official point falls inside it. Validity checks: all 139/139 points matched; `train_model.py` re-verifies stored labels against a fresh spatial join; per-point query screenshots (`t139_g*.png`) are retained for audit. A point-by-point blind geocode audit remains an open roadmap item.

## Method map

[![Appendix A. Project method map: question, measurement, method, evaluation, evidence, revision](./final-project/figures/cheatsheet_en.png)](./final-project/figures/cheatsheet_en.png)

[Open the GitHub map](./final-project/figures/cheatsheet_en.png) · [Editable draw.io source](./final-project/docs/cheatsheet.drawio) · [Open in diagrams.net](https://app.diagrams.net/?url=https%3A%2F%2Fraw.githubusercontent.com%2FSTATS201-Autumn2026%2FKeyue-Li_STATS-201_26fall%2Fmain%2Ffinal-project%2Fdocs%2Fcheatsheet.drawio) (repository access may be required).

The map traces the question through measurement (official points -> 1-km grid labels), empirical purpose (prediction with spatial transfer), method (GBM vs logistic baseline), evaluation (LODO-CV plus independent simulation-point validation) and revision (peer review and roadmap).

## Frontier comparison

Conventional baseline: logistic regression on the same 13 predictors. Frontier component observed in this study: gradient boosting (GBM) under identical leave-one-district-out folds, identical cases and budget. Frontier component proposed (not yet run): spatial-leakage staggered difference-in-differences adapted from Miao et al. (2026, Nature Sustainability), with drainage remediation as treatment and repeat flooding as outcome.

| Metric and unit | Preferred direction | Baseline (logistic) | Frontier (GBM) | Evidence and limit |
|---|---|---:|---:|---|
| ROC-AUC (LODO-CV) | Higher | 0.860 | 0.912 | Observed; identical folds |
| PR-AUC (LODO-CV) | Higher | 0.197 | 0.490 | Observed; rare-positive setting |
| External validation p (Mann-Whitney, 58 points) | Lower | — | 3.79e-30 | Observed for GBM scores; one-sided |

We would adopt the frontier causal design (staggered DiD with not-yet-treated controls and 0.5/1/2 km spillover buffers) only if pre-treatment trends hold and placebo dates are null; otherwise we retain the susceptibility-ranking baseline. The DiD comparison is a pre-specified design awaiting annual outcome data (see Roadmap); no causal estimates are claimed.

## Findings and reproduction

[![Figure 4. Held-out model performance and validation-score distributions](./final-project/figures/validation_evidence_en.png)](./final-project/figures/validation_evidence_en.png)

Main finding: a GBM trained on 91 positive cells generalizes to unseen districts (LODO ROC-AUC 0.912) and to an independent official simulation inventory (mean predicted risk 0.742 vs 0.001 background, p = 3.79e-30). Applies to relative susceptibility ranking across Beijing's 1-km grid. Most important limitation: official labels concentrate in the central city, sub-center and Huilongguan-Tiantongyuan, so suburban rankings are extrapolations; scores are rankings, not calibrated probabilities.

| To reproduce one result | Project instructions |
|---|---|
| Start | Python 3, `pip install -r requirements.txt` (in [`final-project/`](./final-project/)); processed inputs are in [`final-project/data/`](./final-project/data/), raw rasters on Hugging Face (revision `be755a2`) |
| Run | `python train_model.py` (offline-capable; cached OSM/geocoding outputs included); about a minute on a laptop |
| Check | `data/model_metrics.csv` should show GBM ROC-AUC 0.912, PR-AUC 0.490, validation p approximately 4e-30; verify inputs against [`data_manifest.csv`](./final-project/data_manifest.csv) SHA-256 checksums |

Full pipeline order and figure scripts are documented in [`final-project/README.md`](./final-project/README.md).

## Roadmap and SDG

[![Appendix B. Six-direction roadmap: evidence, learning and decision research](./final-project/figures/roadmap_neurips.png)](./final-project/figures/roadmap_neurips.png)

Starting limitation: the label set is a single-year, center-biased cross-section, which caps both geographic transfer and any causal claim. Six directions (next question, data/design, evaluation check):

1. **Data and measurement.** Do geocoding errors and center-biased labeling change district rankings? Needs blind geocode audit and suburban event completion; check coordinate error distribution and per-district positive-rate stability.
2. **Explanation.** Do recurring terrain/infrastructure profiles explain repeat flooding? PCA + clustering on the 13 predictors; check cluster stability under LODO refits.
3. **Prediction.** Can forecast-available rainfall turn the static map into a storm-level warning? Cell-storm panel with temporal holdout; check PR-AUC and recall at a fixed alert budget.
4. **Causal inference.** Has remediation causally reduced re-flooding? Staggered DiD (ATT(g,t), not-yet-treated controls); check pre-trends and placebo dates. Blocked on annual flood-point records and remediation dates: application filed with the Beijing Water Authority via the official information-disclosure portal, query number Y26047901.
5. **Optimization.** Which sites should a fixed budget treat first? Cost and exposure-weighted site selection benchmarked against the GBM ranking; check exposed-population reduction per yuan.
6. **Frontier methods.** Does remediation shift risk to neighboring cells? Miao et al. (2026) spatial-leakage design with 0.5/1/2 km buffers; check buffer ATT(g,t) sign and magnitude.

Frontier test in detail: technology = heterogeneity-robust staggered DiD (Callaway and Sant'Anna) with spatial leakage buffers; it changes the estimand from "where is risk" to "does treatment reduce recurrence or displace it". Baseline = susceptibility ranking alone. Fixed: same grid, same outcome definition, same covariates; budget = one analyst, annual panel once released. Metrics: ATT(g,t) in repeat-flooding probability points (lower better) and buffer leakage share (sign matters). Adopt if pre-trends hold and treated-site ATT is negative with no positive leakage; retain baseline otherwise. Next runner: this team, once the Water Authority responds. SDG 11.5 (reduce deaths and losses from water-related disasters): stakeholder = Beijing municipal drainage agencies; indicator = recurrence rate at treated sites; trade-off = prioritizing high-risk central districts versus under-labeled suburbs.

## Review and revisions

Appendix C in the [final report](./final-project/STATS201_Beijing_Flood_Report.pdf) documents the review we gave and received (class-only review IDs protect private feedback). Major revisions: (1) data section rebuilt for full reproducibility with citations to every source, source files, processed files and the pipeline; `y` labels added to `grid_features_v3` (commit `dba257c`); (2) in-text citations and reference list corrected and verified against publisher pages; (3) frontier component upgraded from a generic proposal to a specific adaptation of Miao et al. (2026); (4) government data request filed and cited (query Y26047901); (5) poster, teaching unit and pinned revisions added to this repository. Retained without major change: model choice (GBM vs logistic), since both reviewers found the baseline comparison credible.

## Learning and handoff

Appendix D gives each author's growth reflection and the two poster URLs (PDF above; editable Canva design above). The pedagogy practice that changed a research decision: the "measurement before modeling" pathway milestone moved us to digitize and checksum every source before any training, which is what made the manifest-based pipeline possible.

Reusable teaching unit: [`final-project/teaching_unit.md`](./final-project/teaching_unit.md), "Testing spatial transfer with leave-one-district-out cross-validation". Intended learner: introductory ML-for-social-science students. One activity: compare random vs district-grouped CV on `grid_features_v3.csv`; reference answer included (expected direction: random AUC higher than spatial AUC). Reuse terms: CC BY 4.0.

## Statements and references

**Course-project disclaimer.** The authors are responsible for the analysis and interpretations in this student project. Predictions are grid-level susceptibility rankings, not calibrated probabilities or an engineering basis for flood-control decisions.

**Responsible AI.** Generative AI assistance (Kimi) was used for code debugging, LaTeX/PDF formatting and copy-editing under the course's authorized-use rules; all data, analyses, figures and claims were verified by the authors against the sources cited. No AI system generated research results unverified by the team.

**Open science.** Code, processed data, manifests and figures: this repository, pinned commit `a5a04dd`. Raw and processed data mirror: Hugging Face revision `be755a2`. Licenses: OSM-derived data ODbL; ESA WorldCover CC BY 4.0; Copernicus GLO-90 free and open with attribution; official flood-point lists are government-published information digitized for research use. Reproduce one figure: run `python make_risk_continuous_map_en.py` in `final-project/` after the setup steps and compare with [`figures/risk_continuous_map_en.png`](./final-project/figures/risk_continuous_map_en.png).

**Individual honor pledge.** I have neither given nor received any unacknowledged aid on this project. Guoyuan Gu, 2026-12; Keyue Li, 2026-12; Yuwen Zhou, 2026-12.

**References and visual permissions.** Beijing Water Authority (2022), Beijing urban waterlogging risk map, https://swj.beijing.gov.cn/swdt/tzgg/202207/t20220707_2766190.html. Copernicus DEM GLO-90, DOI 10.5270/ESA-c5d3d65. Zanaga, D. et al. (2022), ESA WorldCover 10 m 2021 v200, DOI 10.5281/zenodo.7254221, CC BY 4.0. OpenStreetMap contributors, ODbL, via Overpass API (accessed 2026-11). Photon geocoder, Komoot (accessed 2026-11). DataV.GeoAtlas district boundaries (AutoNavi, 2021.5, learning and exchange use). Tang (2026), A spatially interpretable machine learning framework for urban waterlogging risk mapping in Beijing, PeerJ, DOI 10.7717/peerj.20977. Miao et al. (2026), Restoration-driven positive and negative leakage in sub-Saharan Africa, Nature Sustainability, DOI 10.1038/s41893-026-01936-2. Callaway, B. and Sant'Anna, P. (2021), Journal of Econometrics 225(2):200-230. Poster template: STATS 201 A0 Canva master (course-provided). Map and figure assets: generated by the authors from the sources above.

**University mark.** Duke Kunshan University supplies the bilingual mark. It identifies the course affiliation. DKU retains the rights to its logo. [DKU Communications and Brand Identity Guide](https://www.dukekunshan.edu.cn/media/).
