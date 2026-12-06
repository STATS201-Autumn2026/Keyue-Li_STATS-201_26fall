# Teaching unit: Testing spatial transfer with leave-one-district-out cross-validation

A reusable teaching unit from the STATS 201 final project "Mapping and Evaluating Urban Flood Risk in Beijing" (Guoyuan Gu, Keyue Li, Yuwen Zhou, Duke Kunshan University).

## Audience

Undergraduate students in an introductory machine-learning-for-social-science course who have already trained a first classifier (logistic regression or a tree ensemble) and have used random train-test splits. No GIS background required; all spatial structure is handled through one grouping column.

## Learning objective

After this unit, learners can explain why random cross-validation overstates performance for spatial models, and can run and interpret a leave-one-group-out (spatial) cross-validation themselves. Success criterion: the learner states, in their own words, what information leaks under a random split when neighboring observations are similar, and predicts the direction of the resulting bias before running the code.

## Materials

- `data/grid_features_v3.csv` (18,187 rows, 13 predictors, columns `y`, `near_pos`, `district`): processed feature table from the Beijing flood project. Pinned dataset revision: https://huggingface.co/datasets/DKU-STATS201-Autumn2026/Keyue_final at revision `be755a2`.
- Python 3 with `pandas` and `scikit-learn` (see `requirements.txt`).
- Optional: `train_model.py`, the full pipeline script this unit is extracted from.

## Activity (45-60 minutes)

1. **Predict first (5 min).** Before running anything: "If we randomly split grid cells into train and test, will the measured AUC be higher, lower, or the same as the model's true performance on a district it has never seen? Why?"
2. **Random split baseline (15 min).** Train a gradient boosting classifier on `grid_features_v3.csv` using 5-fold random cross-validation (exclude `near_pos == 1` buffer cells from evaluation). Record ROC-AUC and PR-AUC.
3. **Spatial split (15 min).** Repeat with `GroupKFold` (or `LeaveOneGroupOut`) using the `district` column as the group. Same model, same features, same budget.
4. **Compare and interpret (15 min).** Compute the gap between random and spatial AUC. Discuss: what did the random split leak? Which number should a city agency trust if the model will be deployed in districts with no historical flood records?
5. **Extension (optional).** Repeat with logistic regression. Is the random-vs-spatial gap smaller or larger for the simpler model? What does that imply about model complexity and overfitting to place?

## Expected output and reference answer

Reference results from the project pipeline (`train_model.py`, 17,692 training rows, 16 districts):

| Metric | Random-split intuition | Leave-one-district-out (observed) |
|---|---|---|
| GBM ROC-AUC | Typically visibly higher than spatial CV | 0.912 |
| GBM PR-AUC | Inflated for the same reason | 0.490 |
| Logistic ROC-AUC | Smaller gap | 0.860 |
| Logistic PR-AUC | Smaller gap | 0.197 |

A correct answer to the extension: the simpler model shows a smaller random-vs-spatial gap, because it has less capacity to memorize place-specific idiosyncrasies; this illustrates the complexity/generalization trade-off. Exact numbers vary with seed; the direction (random > spatial) should not.

## Common failure modes to discuss

- Evaluating on buffer cells adjacent to positives (`near_pos == 1`), which softens the spatial split.
- Claiming calibrated flood probabilities from a susceptibility ranking.
- Interpreting a high random-split AUC as evidence the model will transfer to unlabeled regions.

## Reuse terms

This teaching unit is released under CC BY 4.0. The underlying feature table inherits the licenses of its sources (OpenStreetMap ODbL, ESA WorldCover CC BY 4.0, Copernicus GLO-90 free and open with attribution); see the repository README and `data_manifest.csv`. Attribution: "Gu, Li and Zhou (2026), STATS 201, Duke Kunshan University." Feedback and reuse reports are welcome via GitHub issues.
