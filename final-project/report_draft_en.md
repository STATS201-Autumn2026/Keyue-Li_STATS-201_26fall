# Mapping and Evaluating Urban Flood Risk in Beijing: From Official Flood-Point Records to a Reproducible 1-km Grid Model

Guoyuan Gu, Keyue Li, Yuwen Zhou

Submitted to STATS 201 Introduction to Machine Learning for Social Science, instructed by Prof. Luyao (Sunshine) Zhang, Duke Kunshan University.

**Acknowledgements.** The authors thank the midterm workshop participants for feedback on the Shanghai pilot, which motivated the switch to official government records, and the course teaching team for guidance on spatial cross-validation design.

**Team Contribution Statement.** G.G., K.L., and Y.Z. jointly formulated the research question (Conceptualization). K.L. collected and processed the geospatial data, built the grid features and models, ran the validation, and produced the figures (Data curation, Methodology, Software, Validation, Visualization). G.G. and Y.Z. collected news reports and the official flood-point records and drafted the report (Data curation, Writing). All authors interpreted the findings, revised the report, and approved the submission.

**Academic Integrity Pledge.** "We affirm that we produced and verified this work, credited all sources and contributions, and followed the course requirements for academic integrity, AI use, and data use."

**GitHub · course organization.** https://github.com/COURSE_ORG/YOUR_REPOSITORY · [commit or tag to fill]

**Hugging Face · course organization.** https://huggingface.co/datasets/COURSE_ORG/YOUR_DATASET · [revision to fill]

---

## 1. Question and contribution

### Research question and social science context

Which 1-km grid cells in Beijing are most prone to urban pluvial flooding during intense rainfall, and has the Beijing Water Authority's annual "flood-point remediation" program causally reduced re-flooding at treated sites?

The intended users are municipal flood-control planners who must allocate a limited remediation budget across thousands of candidate sites. Urban flooding is among the most damaging climate risks for Chinese megacities: the July 2012 "7·21" storm killed 79 people in Beijing, and underpass flooding remains a recurring disruption every summer monsoon. Since 2022, the Beijing Water Authority has published flood-risk maps listing 139 typical historic flood points, 244 sunken underpasses, and 64 model-simulated risk points, but only as image files, never as reusable structured data.

### Closest work and contribution

The closest work is a recent PeerJ study that maps flood susceptibility in Beijing with machine learning on field-sampled points. Three gaps remain: (a) its labels come from sampling rather than government-confirmed incident records; (b) predictions are not validated against any independent official benchmark; (c) no causal component evaluates remediation policy.

This project contributes: (1) the first digitized, geocoded, openly reusable dataset of the Beijing Water Authority's official flood-point records (139/139 points geocoded, plus the independent 64-point simulated-risk list); (2) a 1-km grid model trained on open terrain, land-cover, road-network and underpass features, evaluated with leave-one-district-out spatial cross-validation; (3) validation against the authority's own simulation-based risk list, which was never used in training; (4) a staggered difference-in-differences design (Callaway–Sant'Anna) to estimate the causal effect of remediation, using disappearance from subsequent official lists as the outcome.

**Figure 1.** Predicted urban flood risk in Beijing on a 1-km grid (18,187 cells), from the final gradient-boosting model. Warmer colors indicate higher predicted probability that a cell contains a government-confirmed flood point; the color scale uses a power-law stretch (gamma = 0.3) so that low-to-moderate risk remains visible. Data: Copernicus GLO-90 DEM, ESA WorldCover 2021, OpenStreetMap; labels from the Beijing Water Authority flood-risk map (2022 edition). `figures/risk_continuous_map_en.png`

---

## 2. Data and measurement

### Data source and unit

The observation unit is a 1 km × 1 km grid cell over the Beijing municipality (18,187 cells, UTM Zone 50N). Each record is one cell with 13 features and one binary label.

| Data | Source | Resolution | Derived variables |
|---|---|---|---|
| District boundaries (16 districts) | Public GeoJSON | District | CV grouping |
| Elevation, Copernicus GLO-90 DEM | ESA/Copernicus | 90 m | elev_mean, elev_min, elev_std, slope_mean |
| Land cover, ESA WorldCover 2021 | ESA | 10 m | built_share, water_share, dist_water_mean, dist_water_min |
| Tunnels/underpasses | OpenStreetMap | 2,973 ways | dist_underpass_min, n_underpass |
| Major roads (motorway to secondary) | OpenStreetMap | 34,115 ways | dist_road_min, road_len_km |
| 139 typical historic flood points | Beijing Water Authority flood-risk map, 2022 ed. | Points | Label (y) |
| 64 simulated flood-risk points | Same source | Points | Independent validation set |

Dataset revision: Hugging Face dataset [revision to fill].

### Measurement and evidence quality

The label measures a government-confirmed flood location, not every flood event. The 139 points were transcribed line by line from the official high-resolution risk-map attachment and geocoded via Photon (139/139 matched; five bridges sit exactly on district borders and are assigned to the district containing most of the bridge). Cells containing a flood point are positives (91 cells; some points share a cell), and the training pool is 17,692 cells.

Validity check: the model is validated against the authority's own 64 simulation-based risk points, an entirely separate measurement process (hydrodynamic modeling rather than incident records). A meaningful coverage gap remains: the official list covers the central city, the sub-center, and the Huilongguan–Tiantongyuan area; suburban districts carry no labels, so predictions there are extrapolations.

For the causal component, treatment timing comes from the Water Authority's annual remediation reports (e.g., four listed points remediated in 2021, including the Fengyu and Fengtai West railway underpasses; 19 sites in Haidian in 2023). The outcome is whether a treated point disappears from subsequent official lists and incident reports.

**Figure 2.** The continuous predicted-risk surface overlaid with the 139 official historic flood points (open circles). The near-complete concentration of points inside the warm-colored cells of the central city is the direct visual check that the label and the features agree spatially. `figures/risk_continuous_dots_en.png`

---

## 3. Method and evaluation

### Main empirical purpose and design

The primary purpose is prediction: rank 1-km cells by flood susceptibility to support remediation prioritization. A gradient-boosting classifier (GBM) is compared against a logistic-regression baseline on the same 13 features. Because positives are rare (0.5% prevalence), model selection uses PR-AUC; ROC-AUC is reported for reference. The critical assumption is that the official list represents the true spatial distribution of flood-prone locations; the independent validation below partially tests it.

For the causal component, the design is staggered difference-in-differences (Callaway–Sant'Anna 2021, csdid): treatment time is the year a listed point was remediated; not-yet-treated listed points form the comparison group; pre-trends are examined through the points' co-occurrence in earlier official lists. At this draft stage the causal component is a documented design with descriptive evidence; estimation waits on the systematic year-by-year treatment roster.

### Evaluation

Prediction uses leave-one-district-out cross-validation (LODO-CV, 10 usable folds): all cells of one district are held out each round. Random CV would overstate accuracy because neighboring cells share nearly identical features; LODO-CV tests spatial generalization, which is the claim a risk map actually makes. The convincing bar set in advance: held-out ROC-AUC clearly above the logistic baseline, and a statistically significant elevation of predicted risk at the 64 official validation points (Mann–Whitney U, one-sided).

**Figure 3.** (a) Permutation importance of the final GBM (mean drop in PR-AUC over 10 repeats): built-up share dominates (0.97), followed by major-road length (0.50), mean slope (0.50) and distance to the nearest underpass (0.22). (b)–(e) Spatial distribution of per-cell SHAP contributions for the top four features (9-feature interpretation GBM; interventional probability-scale SHAP, additivity error < 1e-7). Red raises and blue lowers predicted risk. `figures/importance_shap_en.png`

---

## 4. Initial findings and response to feedback

### Initial finding and limits

Under LODO-CV, logistic regression reaches AUC 0.860 / PR-AUC 0.197; GBM reaches AUC 0.912 / PR-AUC 0.490 and is selected as the final model. The decisive evidence is external: at the 58 name-matched official simulation-based risk points (never used in training), mean predicted risk is 0.742 versus 0.001 in the background (Mann–Whitney U, p = 3.79e-30). A model trained only on open features reproduces the spatial core of the authority's hydrodynamic judgment. High-risk cells concentrate in the six central districts and the Huilongguan–Tiantongyuan corridor, matching the 139 historic points.

Two limits matter practically. First, absolute probabilities should not be read literally at this prevalence; the supported claim is about ranking, so we report ranks and validation, not calibrated probabilities. Second, suburban cells are label-free, so suburban risk on the map is an extrapolation flagged for future measurement work.

### Progress and next revision

Workshop feedback on the Shanghai pilot flagged that media-compiled flood labels carry severe reporting bias. Response: the label source was replaced with the digitized official Beijing ledger, tripling usable positives and enabling the independent official validation; major-road features were then added, raising GBM AUC from 0.844 to 0.912 (verified in `model_metrics.csv` and the commit history).

### Week 6 feedback question

The causal outcome is "disappearance from subsequent official lists," but monitoring intensity itself may change after remediation. For a DiD built on administrative-list turnover, what sensitivity analysis best addresses this measurement-error concern?

**Figure 4.** (a) Leave-one-district-out CV scores for the logistic baseline and the final GBM. (b) Distribution of predicted risk in background cells, cells containing the 139 historic flood points (training labels), and cells containing the 58 name-matched official simulated risk points (never used in training); the official risk cells sit almost four orders of magnitude above the background (Mann–Whitney U, p = 3.79e-30). `figures/validation_evidence_en.png`

---

## References

- Beijing Water Authority (2022). Beijing urban flood-risk map, 2022 edition (139 historic flood points; 244 sunken underpasses; 64 simulated risk points). swj.beijing.gov.cn.
- Callaway, B., & Sant'Anna, P. H. C. (2021). Difference-in-differences with multiple time periods. Journal of Econometrics, 225(2), 200–230.
- ESA WorldCover (2021). 10 m global land-cover map. esa-worldcover.org.
- Copernicus GLO-90 digital elevation model. European Space Agency.
- OpenStreetMap contributors (2026). Roads and tunnels extract for Beijing. openstreetmap.org, ODbL.
- Tang, Y. (2026). A spatially interpretable machine learning framework for urban waterlogging risk mapping in Beijing. *PeerJ, 14*, e20977. https://doi.org/10.7717/peerj.20977. [Springer reference list](kimi-cite://web?url=https%3A%2F%2Flink.springer.com%2Farticle%2F10.1007%2Fs10708-026-11692-7&text=A%20spatially%20interpretable%20machine%20learning%20framework%20for%20urban%20waterlogging%20risk%20mapping%20in%20Beijing "citation")

## Disclaimer

This is a course project. Predictions are grid-level susceptibility rankings from open data and are not an engineering basis for flood-control decisions. No simulated or illustrative evidence is used; all reported numbers come from runs archived in the GitHub repository.

## Responsible AI and Open Science statement

**Responsible AI and data governance.** Project-specific risk: a public risk map can stigmatize neighborhoods flagged as high-risk (property values, insurance). Mitigation: we report grid-level rankings only, avoid address-level disclosure, and state the label's central-city coverage limit wherever the map is shown. All data are public; OSM data under ODbL; official lists are government-published information. No personal data are involved.

**Open Science and reproducibility.** Code and data versions: GitHub [commit to fill], Hugging Face dataset [revision to fill]. Rerun: `pip install -r requirements.txt`, then `python build_grid_features.py && python merge_osm_features_v1.py && python merge_road_features.py && python train_model.py` reproduces `data/model_metrics.csv` and all figures; expected headline output is GBM AUC 0.912, PR-AUC 0.490, and validation p ≈ 4e-30.

**GenAI Use Statement.** The authors used a generative AI assistant (Kimi, Moonshot AI) during this project for topic exploration, code drafting and debugging, figure generation, and language polishing. All AI-assisted outputs were reviewed, verified, and revised by the authors, who take full responsibility for the final content of this report.

---

## Appendix A · Project-specific cheat sheet

**Figure A1** (`figures/cheatsheet_en.png`). Question (which cells flood; does remediation work) → data and measurement (unit: 1-km cell; label: official flood point; features: DEM, WorldCover, OSM roads/underpasses) → method (GBM with logistic baseline; staggered DiD design) → evaluation (LODO-CV; PR-AUC as primary metric; independent official 64-point validation) → evidence (AUC 0.912; validation p = 3.79e-30) → revision (media labels replaced by the official ledger; road features added). Arrows show that validation failures feed back to measurement (label coverage) and features. Labeled assumption: the official list represents the true spatial distribution of flood-prone locations. Labeled comparison: logistic vs GBM; predicted vs official risk points.

**Editable source.** https://github.com/COURSE_ORG/YOUR_REPOSITORY/blob/main/docs/cheatsheet.drawio [to fill]

## Appendix B · Future research roadmap

**What future researchers can build on.** The digitized official flood-point dataset (139 + 64 points, geocoded) is directly reusable. The boundary that motivates follow-up: official labels cover only the central city, so suburban risk is extrapolated.

**Why this is the main method now.** The question is predictive ranking under rare positives, so GBM with PR-AUC-based selection fits the evidence the data can support. A causal claim about remediation needs a year-by-year treatment roster that is only partially available today.

1. **Data and measurement.** Add suburban labels via Water Authority district ledgers and 12345 citizen flood complaints. Check: overlap rate with the official list. *(proposed)*
2. **Explanation.** Decompose why road and underpass features dominate by adding drainage-network density and imperviousness. Check: SHAP interaction analysis. *(proposed)*
3. **Prediction.** Move to event-level prediction with hourly rainfall rasters (CMFD). Check: hold out one storm event as a temporal test. *(proposed)*
4. **Causal inference.** Estimate remediation effects with staggered DiD, outcome = disappearance from subsequent official lists. Check: event-study pre-trends and placebo treatment years. *(proposed)*
5. **Optimization.** Allocate a fixed remediation budget across cells by predicted risk × population exposure. Check: rank correlation with the authority's actual remediation sequence. *(proposed)*
6. **Frontier method.** Test a graph neural network over grid adjacency. Check: same LODO-CV protocol against GBM, looking for gains in suburban districts. *(proposed)*

**Return to the scientific advance cycle.** If errors cluster in suburban districts, improve measurement (direction 1), respecify features (direction 2), and re-run the same evaluation before any causal claim.
