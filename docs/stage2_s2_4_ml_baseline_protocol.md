# Stage 2 — S2.4 Traditional ML Baselines: Predeclared Implementation

**Status:** Code and tests authored on the Stage 2 branch; actual CWRU training/evaluation has NOT been executed by the GitHub connector. The results of local runs must be checked before accepting S2.4.
**Stage 1 freeze:** `v1.0` (`df392c6`) remains unchanged.

## Objective and eligibility

Stage 2 operates **conditionally on already-abnormal** CWRU recordings; diagnostic labels are `inner_race`, `ball`, and `outer_race`. All 45 selected CWRU 12 kHz Drive-End fault recordings are previously examined. Normal recordings are not training labels for this model, and this is not an end-to-end industrial monitoring evaluation.

## Fixed feature engineering

One feature vector is produced for **each recording**, not per overlapping window as an independent supervised sample. The original recording determines train/validation membership before feature computation. The existing `src.cwru_loader.load_cwru_de_signal` reads the 12 kHz Drive-End channel including 3001–3008 special MAT keys.

Each 1200-sample window (step 600, 50% overlap) yields RMS, population std, excess kurtosis and peak-absolute/RMS crest factor. Five **fixed, unlabeled** recording-level summary features are used:

1. Median window RMS.
2. Median window standard deviation.
3. Median window excess kurtosis (zero for near-constant windows).
4. Median window crest factor (zero for zero-RMS windows).
5. Window RMS interquartile range (P75-P25).

These are fixed deterministic transforms with no cross-recording fitting or global normalization. Neither source RPM, fault diameter, load, bearing manufacturer nor file ID is included as a predictor. These fields remain provenance/subgroup descriptors. Recording-level aggregation avoids treating many correlated overlapping windows as independent supervised observations.

## Predeclared models

- **Logistic Regression:** StandardScaler fitted *inside the training fold*, followed by sklearn LogisticRegression(C=1.0, max_iter=2000, random_state=42).
- **Random Forest:** sklearn RandomForestClassifier(n_estimators=200, max_depth=5, min_samples_leaf=2, random_state=42, n_jobs=1).

No hyperparameter search, test-based threshold selection, nested CV, or claim of universal optimality. These are initial comparison baselines; after observing evaluation folds, changing parameters would start a separate explicitly exploratory experiment.

## Predeclared evaluation

Both S2.3 strategies are evaluated as-is, with no reshuffling or refitting on validation recordings:

- `leave_one_load_out`: 4 folds; an explicitly weaker cross-load reference.
- `condition_group_3fold`: 3 folds; condition/orientation + diameter proxy is kept intact. This is the more conservative primary sensitivity assessment, though not verified physical-bearing independence.

Each recording is held in validation exactly once **per model per strategy**. Report fold-wise recording-level confusion matrix (rows/columns in `inner_race, ball, outer_race` order), macro-F1, accuracy and support. Do not select only the best fold or best strategy. Later evidence review should also calculate pooled out-of-fold metrics **once per recording**, and examine manufacturer, defect size, load and outer-race orientation failures where support permits.

**Causal/independence limitations:** the recording IDs are not independent bearing IDs, all local data were previously examined during Stage 1, and manufacturer/depth/diameter/outer-race position are confounded. Thus results can characterize exploratory within-CWRU behavior only and cannot support fresh independent holdout, field performance or prospective alarm claims.

## Codespaces execution

```bash
cd /workspaces/industrial-health-ml
git pull --ff-only
python -m pytest -q
python -m src.stage2_ml_baseline --strategy both --output-prefix /tmp/stage2_s2_4_first_run
```

Outputs:

- `/tmp/stage2_s2_4_first_run_predictions.csv`: one row per validation prediction, with true and predicted class.
- `/tmp/stage2_s2_4_first_run_metrics.csv`: fold-wise recording-level accuracy, macro-F1, and confusion matrix.

Results are written **only** to explicitly named new paths; existing results are never overwritten. There should be 180 prediction rows: 45 recordings x 2 classifiers x 2 strategies, and 14 metric rows: (4+3) folds x 2 models. Running the command again with the same output-prefix intentionally raises FileExistsError; choose another new prefix.

## Completion gates

- [x] Feature recipe and both model configurations frozen in source.
- [x] Use fixed S2.3 split assignments and recording-level supervised samples.
- [x] Add data-free unit tests for features, fold membership and output rules.
- [ ] Execute full tests in Codespaces (must not infer passing count from prior S2.3).
- [ ] Execute first real-CWRU model fitting and save prediction/metric results.
- [ ] Audit every fold, errors and potential feature acquisition artifacts before interpreting results.
- [ ] Publish qualified, reproducible S2.4 results only after review.

**This protocol intentionally contains no fabricated Stage 2 accuracy numbers.**
