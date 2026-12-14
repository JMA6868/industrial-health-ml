# Stage 2 — S2.4 Final Research Report and Freeze

**Status:** Completed and frozen as an exploratory time-domain ML baseline.  
**Date:** 2026-12-13  
**Original experiment code:** `748bdb6b0b3723ea54914bfc5ba47765c5a979ad`  
**Stage 1:** `main` and `v1.0` were both at `df392c6d1993eb40a198e8c0944f2ee66d579cd3` before this documentation-only closeout.  
**Evidence:** [First-run recording-level features and predictions](evidence/stage2_s2_4_first_run_recordings.csv); [predeclared protocol](stage2_s2_4_ml_baseline_protocol.md).

## 1. Research question and scope

Can simple recording-level time-domain vibration statistics discriminate three bearing fault types across unseen loads and unseen fault-condition combinations in the selected CWRU data?

This is conditional diagnosis of already-abnormal recordings, not an end-to-end alarm or normal/fault classifier. The dataset contains 45 previously examined 12 kHz Drive-End fault recordings: 13 inner race (I), 13 ball (B), 19 outer race (O), in 15 condition/orientation-plus-diameter proxy groups. Ten groups have four load recordings each; five groups are singletons at 0 HP. A recording ID or proxy group is not a verified physical-bearing ID. Stage 1 remains separate.

## 2. Frozen methods

- 1200-sample windows, 600-sample step, 50% overlap; one supervised feature vector per recording.
- Features: median window RMS, population STD, excess kurtosis, crest factor (absolute peak/RMS), and window RMS IQR. No global learned normalization or metadata predictors.
- Logistic Regression (LR): fold-local StandardScaler, C=1.0, max_iter=2000, random_state=42.
- Random Forest (RF): 200 trees, max_depth=5, min_samples_leaf=2, random_state=42, n_jobs=1.
- Leave-one-load-out (cross-load): four folds, validation sizes 15/10/10/10, training sizes 30/35/35/35.
- Condition-group holdout (primary conservative sensitivity analysis): three frozen folds, validation sizes 18/14/13, training sizes 27/31/32; proxy groups never cross training/validation within a fold.
- No hyperparameter search, feature selection or split changes in the first run. Each recording is validated exactly once per strategy/model.

## 3. Execution and evidence integrity

User-executed Codespaces run at 748bdb6: 357 tests passed in 9.52 s. CLI completed with 180 predictions and 14 fold-metric rows. User supplied full prediction CSV contents (181 lines including header), terminal fold metrics, and all 45 feature vectors printed to eight decimal places. Metrics CSV line count was 15 including header; the file itself was not supplied. Prediction counts, unique strategy/model/recording keys, and correctness flags were checked. The archived wide CSV preserves the reported feature precision and four original out-of-fold labels per recording, with metadata and fold assignments. It is derived from those user-provided outputs, not a direct export of the original MAT files or a byte-identical copy of the prediction CSV. No raw data are archived by this change.

An independent feature-level rerun during evidence review using scikit-learn 1.8.0, sorted recording IDs, and the frozen parameters matched all 180 original predictions. Original Codespaces dependency versions, original unrounded feature vectors and raw-file hashes were not captured in the supplied logs; this is not a full raw-signal reproducibility certification.

## 4. All fold results

Confusion matrices are true rows and predicted columns, order I/B/O; semicolons separate rows. Metrics below are the original terminal values (rounded to four decimals).

| Strategy | Fold | Model | n | Accuracy | Macro-F1 | Confusion matrix |
|---|---:|---|---:|---:|---:|---|
| Cross-load | 0 | LR | 15 | .6667 | .6623 | 2,0,2;0,4,0;1,2,4 |
| Cross-load | 0 | RF | 15 | .6667 | .6627 | 2,0,2;0,3,1;1,1,5 |
| Cross-load | 1 | LR | 10 | .8000 | .8056 | 2,0,1;0,3,0;1,0,3 |
| Cross-load | 1 | RF | 10 | .9000 | .8857 | 2,1,0;0,3,0;0,0,4 |
| Cross-load | 2 | LR | 10 | .8000 | .8056 | 2,0,1;0,3,0;1,0,3 |
| Cross-load | 2 | RF | 10 | .9000 | .8963 | 2,0,1;0,3,0;0,0,4 |
| Cross-load | 3 | LR | 10 | .8000 | .8056 | 2,0,1;0,3,0;1,0,3 |
| Cross-load | 3 | RF | 10 | .9000 | .9048 | 3,0,0;0,3,0;1,0,3 |
| Group | 0 | LR | 18 | .6667 | .5387 | 0,0,5;0,4,1;0,0,8 |
| Group | 0 | RF | 18 | .3889 | .4139 | 0,0,5;0,4,1;5,0,3 |
| Group | 1 | LR | 14 | .5000 | .4405 | 4,0,0;1,3,0;5,1,0 |
| Group | 1 | RF | 14 | .4286 | .4038 | 0,0,4;1,3,0;2,1,3 |
| Group | 2 | LR | 13 | .3077 | .1569 | 4,0,0;4,0,0;5,0,0 |
| Group | 2 | RF | 13 | .3077 | .1569 | 4,0,0;4,0,0;5,0,0 |

## 5. Pooled out-of-fold results

Each metric below is calculated from the pooled confusion matrix, not an average of fold metrics.

| Strategy | Model | Correct /45 | Accuracy | Macro-F1 | Pooled confusion matrix |
|---|---|---:|---:|---:|---|
| Cross-load | LR | 34 | 75.56% | .7571 | 8,0,5;0,13,0;4,2,13 |
| Cross-load | RF | 37 | 82.22% | .8198 | 9,1,3;0,12,1;2,1,16 |
| Group | LR | 23 | 51.11% | .5320 | 8,0,5;5,7,1;10,1,8 |
| Group | RF | 17 | 37.78% | .4149 | 4,0,9;5,7,1;12,1,6 |

Class recalls (I/B/O): cross-load LR 61.54/100/68.42%; cross-load RF 69.23/92.31/84.21%; group LR 61.54/53.85/42.11%; group RF 30.77/53.85/31.58%.

A descriptive always-outer majority reference yields 19/45 = 42.22% accuracy and macro-F1 .1979. Outer is also the majority class in every training fold (including possible ties; here none). Group LR exceeds this accuracy by four correct recordings, RF falls below it by two. Both exceed the majority macro-F1. Cross-load-to-group accuracy drops 24.44 percentage points (LR) and 44.44 points (RF). The group split is the primary sensitivity assessment, not a new independent test. Training sizes differ, so the gap is not an isolated causal estimate of group isolation.

## 6. Recording-level error audit

Counts are correct / group support; columns in order cross-load LR, cross-load RF, group LR, group RF.

| Condition | Diameter (in) | n | Cross LR | Cross RF | Group LR | Group RF |
|---|---|---:|---:|---:|---:|---:|
| Inner | .007 | 4 | 4 | 4 | 0 | 0 |
| Inner | .014 | 1 | 0 | 0 | 0 | 0 |
| Inner | .021 | 4 | 0 | 2 | 4 | 0 |
| Inner | .028 | 4 | 4 | 3 | 4 | 4 |
| Ball | .007 | 4 | 4 | 4 | 4 | 4 |
| Ball | .014 | 1 | 1 | 0 | 0 | 0 |
| Ball | .021 | 4 | 4 | 4 | 3 | 3 |
| Ball | .028 | 4 | 4 | 4 | 0 | 0 |
| Outer 6 | .007 | 4 | 0 | 4 | 0 | 0 |
| Outer 6 | .014 | 1 | 0 | 0 | 0 | 0 |
| Outer 6 | .021 | 4 | 4 | 4 | 4 | 0 |
| Outer 3 | .007 | 1 | 0 | 0 | 0 | 0 |
| Outer 3 | .021 | 4 | 4 | 3 | 0 | 2 |
| Outer 12 | .007 | 1 | 1 | 1 | 0 | 1 |
| Outer 12 | .021 | 4 | 4 | 4 | 4 | 3 |

| Diameter (in) | n | Cross LR | Cross RF | Group LR | Group RF |
|---|---:|---:|---:|---:|---:|
| .007 | 14 | 9 | 13 | 4 | 5 |
| .014 | 3 | 1 | 0 | 0 | 0 |
| .021 | 20 | 16 | 17 | 15 | 8 |
| .028 | 8 | 8 | 7 | 4 | 4 |

| Load (HP) | n | Cross LR | Cross RF | Group LR | Group RF |
|---|---:|---:|---:|---:|---:|
| 0 | 15 | 10 | 10 | 5 | 4 |
| 1 | 10 | 8 | 9 | 6 | 5 |
| 2 | 10 | 8 | 9 | 6 | 4 |
| 3 | 10 | 8 | 9 | 6 | 4 |

SKF (n=37): 26/30/19/13 correct; NTN (n=8): 8/7/4/4 correct, in the same four-column order. Outer-only group recalls by position: 3 o'clock LR 0/5, RF 2/5; 6 o'clock LR 4/9, RF 0/9; 12 o'clock LR 4/5, RF 4/5.

Within cross-load, 40 recordings had a same-proxy training counterpart (LR 32/40, RF 36/40 correct); the five singleton proxies had none (LR 2/5, RF 1/5). Singletons are all at 0 HP, so this contrast is descriptive and confounded.

Cases: 105–108 (inner .007) and 3005–3008 (ball .028) are entirely correct under cross-load but entirely misclassified by both group models (as outer and inner respectively). For 234–237 (outer 6 .021), group LR is 4/4 while group RF is 0/4, all predicted inner. These are systematic group-associated errors, not proof of a specific causal mechanism.

## 7. Feature-level evidence audit

All numbers below use the user-supplied eight-decimal feature export. Pearson correlations:

| | RMS | STD | Kurtosis | Crest | RMS IQR |
|---|---:|---:|---:|---:|---:|
| RMS | 1 | .999998 | -.158903 | -.209476 | .877596 |
| STD | .999998 | 1 | -.159732 | -.210113 | .877447 |
| Kurtosis | -.158903 | -.159732 | 1 | .963436 | .080522 |
| Crest | -.209476 | -.210113 | .963436 | 1 | .033864 |
| RMS IQR | .877596 | .877447 | .080522 | .033864 | 1 |

RMS and STD are near duplicates for near-zero-mean windows; RMS squared = population variance + mean squared at window level, not necessarily after median aggregation. Crest/kurtosis also correlate strongly; absolute amplitude is represented repeatedly. Correlation does not establish redundancy for every prediction.

For descriptive analysis only, standardize all 45 vectors using population standard deviation and compute Euclidean distances over all 990 unordered recording pairs. No global scaler is used in supervised validation.

| Pair type | n | Median distance, five features | Without STD |
|---|---:|---:|---:|
| Same proxy | 60 | .193508 | .181820 |
| Same class, different proxy | 267 | 2.205603 | 2.160045 |
| Different class | 663 | 1.956732 | 1.558967 |

Among the 40 non-singleton recordings, 39 have a nearest neighbor from the same proxy with or without STD; recording 225 is the exception. This descriptive analysis uses labels only to categorize distances and is not independent evidence of classifier generalization. Distances and nearest-neighbor counts are correlated, so no IID significance claims are made.

SKF RMS range .10066433–.76470192; NTN .82335226–2.14394638: no overlap. Mean RMS for ball .007/.014/.021 SKF is .14487004/.13076524/.11341323 respectively; ball .028 NTN is 2.10017592 (about 18.5 times SKF ball .021). The manifest ties .028 to NTN, different depths and no outer class; manufacturer, size, depth, geometry and possible acquisition effects cannot be disentangled here.

## 8. Fold 2 distribution shift and prediction collapse

Group fold 2 trains on 32 SKF recordings (9 I, 9 B, 14 O) and validates on 13 (4 I, 4 B, 5 O): NTN 3001–3008, SKF 130–133 and 144. Both models predict all 13 as inner; accuracy 4/13, macro-F1 .1569.

| Feature | Training min | Training max | Validation outside training range |
|---|---:|---:|---:|
| RMS | .10066433 | .57588595 | 12/13 |
| STD | .09954186 | .57584990 | 12/13 |
| Kurtosis | -.18960896 | 28.87489829 | 0/13 |
| Crest | 3.21007549 | 9.29378765 | 0/13 |
| RMS IQR | .00482132 | .12985669 | 4/13 |

All 8 NTN records exceed the training RMS maximum, as do four SKF records. All four NTN ball records exceed the RMS IQR maximum. This is marginal support shift, not a formal multivariate OOD detector or proof that amplitude alone caused the collapse.

Post-hoc feature-level refit mean predicted probability for inner race (not calibrated confidence):

| Validation group | LR | RF |
|---|---:|---:|
| NTN inner .028 | .987568 | .513208 |
| NTN ball .028 | .931826 | .351333 |
| SKF outer 3 .007 | .956649 | .408833 |
| SKF outer 6 .007 | .911404 | .800036 |

For NTN ball, RF mean class probabilities (I/B/O) are .351333/.340000/.308667. LR assigns high inner probabilities to wrong labels; RF's mean scores are closer. Neither is calibrated on an independent dataset. High model score does not establish reliable diagnosis under shift.

## 9. Conclusions and limits

The time-domain baseline has useful within-CWRU cross-load performance but does not demonstrate reliable cross-condition diagnosis. The sharp RF decline, group-associated errors, within-proxy feature similarity and fold-2 shift are consistent with reliance on experimental condition signatures rather than invariant fault physics; they do not prove what the model causally learned.

All recordings were previously examined. Physical-bearing and defect-instance identities are unverified. Small, imbalanced, correlated groups and confounded acquisition/geometry/depth/diameter/orientation limit attribution and effective sample size. No fresh untouched holdout, independent physical bearing evaluation, calibrated probabilities, field/general industrial performance, or end-to-end monitoring claims are supported. Stage 2 is optional relative to frozen Stage 1; no external dataset is introduced.

Lessons for the final project presentation:
1. Verify data provenance and physical independence before modeling.
2. Evaluation design materially changes reported performance.
3. Additional features need not contribute independent information.
4. Models may exploit condition-associated signatures rather than fault mechanisms.
5. Distribution shift can coincide with prediction collapse; high confidence is not a reliability guarantee.

## 10. Reproduction and freeze rules

Original experiment, with local CWRU files available, from the original code commit or this documentation-only closeout:

```bash
python -m pytest -q
python -m src.stage2_ml_baseline --strategy both --output-prefix /tmp/stage2_s2_4_reproduction
```

Choose a new unused prefix (output files cannot be overwritten). Expected counts: 180 prediction and 14 metric rows. Compare against the archived recording CSV by strategy, model and recording_id; preserve the reported feature precision. The CSV also permits feature-level reproduction without MAT files: for each fold column, select all other recordings as training, sort by recording_id, use the five named features and stage2_class labels, fit the fixed model specified in section 2, and compare to the respective prediction column. Compute pooled confusion matrices with I/B/O order; for section 7 use StandardScaler on all rows solely for descriptive analysis and pairwise Euclidean distances. For section 8 use fold 2 predict_proba with column labels from model.classes_.

Completion gates: predeclared code/configuration and splits preserved; user-run tests and real-data experiments completed; all folds and recording errors reviewed; feature-level evidence independently rechecked; qualified report and derived evidence archived. **Freeze S2.4 as the reference baseline, not as a successfully generalized classifier.** Preserve original protocol as the historical preregistration; this report supersedes its pending execution status without rewriting history. No retrospective tuning, relabeling, removing difficult records, or changing the split to improve this baseline. Any future changes must be explicitly versioned as new experiments.

Proposed S2.5 (not started by this closeout): verify SKF/NTN geometry and RPM provenance; examine FFT/envelope spectra; predeclare speed-normalized characteristic-frequency/harmonic/sideband features; compare amplitude-normalized and redundancy ablations with unchanged folds and fixed LR/RF. Avoid using true diagnosis to select geometry/features. Keep all prior results and report both strategies; improvements on reused folds remain exploratory. Do not modify Stage 1 main or v1.0.
