# Stage 2 — S2.5.5 Comparative Model Evaluation

**Date:** 2026-12-17  
**Status:** Actual ablation run and prediction-level comparative audit completed; final S2.5.6 freeze pending confirmation of S2.5.4 full pytest result and final evidence synthesis.  
**Implementation:** `6bec197f132047968f63bd6ee83296d6b434284c` ([protocol](stage2_s2_5_4_ablation_protocol.md)).  
**Frozen design:** `835ac8b`; feature matrices `37f9433`; spectral audit `5ce3b9b`; original baseline `97b4c3b`; Stage 1 `df392c6`.

## 1. Execution and evidence verification

User-run CLI completed T5 replay (180/180 labels) and all 18 configurations, 252 fits, 3240 predictions, 252 fold metrics, 72 pooled metrics, zero captured warnings. NumPy 2.5.4, SciPy 1.18.1, sklearn 1.9.1. Full repository pytest result for this implementation has not yet been supplied; prior S2.5.3 reported 390 tests, not evidence of the new test suite. No additional models were fitted during this review.

Read original S2.5.4 and S2.5.3 evidence ZIPs in the audit runtime. CRC of S2.5.4 passed; all six output hashes match run summary, all five input hashes independently match the S2.5.3 archive and frozen report. Exactly 45 unique recording IDs per configuration/model/strategy, correct true labels and prediction flags, finite probabilities within [0,1] summing to one, predicted class has maximum probability. All 3240 prediction fold assignments independently reconstructed from load and deterministic class/condition-group greedy assignment. Original 180 baseline labels and fold membership cross-checked against repository S2.4 archive blob `083041e39268520602d5977a5c5deae52a56b138`; all match replay and T5 prediction rows. Independently recomputed all 252 fold and 72 pooled confusion matrices, class supports/recalls, accuracy and macro-F1 from prediction rows; all agree with supplied metrics. This verifies archived predictions and arithmetic, not an independent rerun of model fitting or raw MAT processing.

| Evidence | SHA-256 |
|---|---|
| s2_5_4_first_run_evidence.zip | 621ce79e19d61cc43c3808e290309d247c0050e51a5bbe5009d6199e1dbf7174 |
| run_summary.json | 1d7c0adbeb0b7612bcc49de46c464dc27e0cb68810ab100f589e8a9e4b5f58b5 |
| audit_metadata.csv | 4659bd32ad7d1e04160fa52c64682884638a60e49023ebb7d98c13b2835edf19 |
| baseline_replay.csv | 3e190560a678ce2e409001ec04b262e650d4a1459e80d1a7610c81929cec9666 |
| fit_warnings.json | 37517e5f3dc66819f61f5a7bb8ace1921282415f10551d2defa5c3eb0985b570 |
| fold_metrics.csv | f0b6a276072d8d800aa9f86b9d79554c0d173ed8b623aeb4e6c3f5c314e0bd07 |
| pooled_metrics.csv | d2dc14cd662541058a6c8a8eec67534bfbf820f2190d8dc34dccc0ed6aa074b8 |
| predictions.csv | c3625bad2eb24ba28a7ef789e6f22e5a351056502d5e039f187159b258970004 |

Preserve original evidence directories and external backups; transfer ZIP need not remain in repository root. No raw MAT or large binaries committed.

## 2. All 72 pooled results

Each cell = correct recordings out of 45 / pooled macro-F1 (rounded four decimals). LR and RF use the original fixed settings. No fold averaging or winner-only reporting. Mixed is the primary speed policy. T5/T4 use neither RPM policy.

| Features | RPM | Load LR | Load RF | Group LR | Group RF |
|---|---|---:|---:|---:|---:|
| T5 | n/a | 34/.7571 | 37/.8198 | 23/.5320 | 17/.4149 |
| T4 | n/a | 34/.7571 | 35/.7749 | 22/.5050 | 16/.3722 |
| R12 | mixed | 43/.9484 | 41/.8974 | 22/.4750 | 19/.4223 |
| R12 | nominal | 43/.9484 | 42/.9230 | 22/.4718 | 20/.4426 |
| E_low12 | mixed | 42/.9301 | 40/.8840 | 27/.5267 | 36/.7773 |
| E_low12 | nominal | 41/.9055 | 40/.8840 | 29/.5960 | 36/.7773 |
| E_high12 | mixed | 40/.8818 | 43/.9530 | 34/.7252 | 33/.7109 |
| E_high12 | nominal | 41/.9087 | 43/.9530 | 34/.7252 | 33/.7091 |
| E24 | mixed | 43/.9568 | 42/.9287 | 29/.5852 | 35/.7517 |
| E24 | nominal | 43/.9568 | 42/.9287 | 33/.7024 | 35/.7517 |
| E32 | mixed | 43/.9568 | 41/.9034 | 34/.7294 | 37/.8024 |
| E32 | nominal | 43/.9568 | 41/.9034 | 34/.7297 | 36/.7773 |
| O24 | mixed | 42/.9312 | 43/.9530 | 28/.6021 | 26/.5740 |
| O24 | nominal | 43/.9530 | 43/.9530 | 28/.6111 | 26/.5628 |
| R36 | mixed | 43/.9568 | 42/.9287 | 32/.6684 | 33/.6976 |
| R36 | nominal | 43/.9568 | 42/.9287 | 32/.6740 | 31/.6491 |
| T28 | mixed | 43/.9568 | 41/.9034 | 25/.4689 | 36/.7773 |
| T28 | nominal | 43/.9568 | 42/.9287 | 29/.5689 | 35/.7517 |

Cross-load accuracy remains substantially higher for most spectral configurations; R12 mixed LR achieves 43/45 under load, 22/45 under group. This warns against treating load transfer as unseen condition transfer. E32 mixed RF reaches 37/45 (82.22%, F1 .802420) under group, the highest observed group macro-F1 in this comparison, not an independently selected/validated winner. E32 nominal LR has the highest observed group LR F1 (.729695 vs mixed .729415, both 34/45). Main endpoint remains mixed E24 versus original T5.

## 3. Primary endpoint and paired failures

Group mixed E24 versus T5: LR 23 to 29 correct (51.11% to 64.44%, +13.33 pp); macro-F1 .531987 to .585243 (+.053256); RF 17 to 35 correct (37.78% to 77.78%, +40 pp); macro-F1 .414939 to .751687 (+.336748). Paired LR: 19 previously wrong fixed, 13 previously correct regress, 10 both correct, 3 both wrong. RF: 26 fixed, 8 regress, 9 both correct, 2 both wrong. These are descriptive paired results, not independent statistical significance.

Group confusion matrices (row/column order inner, ball, outer):

| Model/set | Matrix | Recall inner / ball / outer |
|---|---|---|
| LR T5 | 8,0,5;5,7,1;10,1,8 | 8/13,7/13,8/19 |
| LR E24 | 4,7,2;2,7,4;1,0,18 | 4/13,7/13,18/19 |
| LR E32 | 8,5,0;2,8,3;0,1,18 | 8/13,8/13,18/19 |
| RF T5 | 4,0,9;5,7,1;12,1,6 | 4/13,7/13,6/19 |
| RF E24 | 9,4,0;4,8,1;0,1,18 | 9/13,8/13,18/19 |
| RF E32 | 9,4,0;3,10,0;0,1,18 | 9/13,10/13,18/19 |

Fold correct counts (validation sizes 18/14/13): LR T5 12/7/4, E24 12/8/9, E32 15/10/9; RF T5 7/6/4, E24 17/9/9, E32 18/10/9. For both models fold 2 E24/E32 gets 9/13 (F1 .555556) versus T5 4/13 (F1 .156863). No guarantee all subgroups improve.

## 4. Fixed ablation contrasts, hypotheses

- T4: removing redundant STD does not improve group macro-F1 for either model (LR .5050, RF .3722 vs .5320/.4149), though ball RF recall improves from 7/13 to 10/13. Correlation does not prove dropping a feature improves prediction.
- R12 vs same-dimensional envelope: mixed group LR raw .4750, low .5267, high .7252; RF raw .4223, low .7773, high .7109. Both envelope channels outperform raw at equal feature dimension; no universal best band. Combining them (E24) is inferior to high alone for LR and low alone for RF in mixed policy. H1 supported within this dataset. H2: relative power is mathematically gain invariant and spectral models can improve despite amplitude shift, but no direct controlled model experiment isolates normalization from spectral content; cannot infer acquisition robustness.
- E32 vs E24 mixed: LR +5 correct and RF +2 correct, no regressions in either. LR fixed 107,108,121,211,212 (four inner, one ball); RF fixed 119,222 (two ball). Ball recall rises LR 7 to 8 of 13, RF 8 to 10 of 13. H3 partially supported; not ball-exclusive mechanism, no claim individual sideband causal importance. Under nominal, LR +1 correct; RF +1 correct. Cross-load RF loses one correct under either policy.
- O24 vs E24: mixed LR .6021 vs .5852 (one fewer correct), RF .5740 vs .7517; NTN LR 0/8 vs 4/8, RF 2/8 vs 4/8. Geometry-agnostic order bins did not solve cross-manufacturer cases; H4 not supported as general transfer improvement.
- R36 vs E24 mixed: LR .6684 vs .5852, RF .6976 vs .7517. T28 vs E24: LR .4689 vs .5852, RF .7773 vs .7517. Complementarity depends on model; more features not guaranteed better. Rank limitations from S2.5.3 remain. Cannot attribute lower scores solely to overfitting without a controlled experiment.

## 5. Condition groups and NTN

Group mixed correct counts for T5/E24/E32 (LR then RF, each entry = correct out of n):

| Group | n | T5 LR/RF | E24 LR/RF | E32 LR/RF |
|---|---:|---:|---:|---:|
| Inner .007 | 4 | 0/0 | 2/4 | 4/4 |
| Inner .014 | 1 | 0/0 | 1/1 | 1/1 |
| Inner .021 | 4 | 4/0 | 1/4 | 3/4 |
| Inner .028 NTN | 4 | 4/4 | 0/0 | 0/0 |
| Ball .007 | 4 | 4/4 | 0/3 | 1/4 |
| Ball .014 | 1 | 0/0 | 1/1 | 1/1 |
| Ball .021 | 4 | 3/3 | 2/0 | 2/1 |
| Ball .028 NTN | 4 | 0/0 | 4/4 | 4/4 |
| Outer 3 .007 | 1 | 0/0 | 1/1 | 1/1 |
| Outer 3 .021 | 4 | 0/2 | 4/4 | 4/4 |
| Outer 6 .007 | 4 | 0/0 | 4/4 | 4/4 |
| Outer 6 .014 | 1 | 0/0 | 0/0 | 0/0 |
| Outer 6 .021 | 4 | 4/0 | 4/4 | 4/4 |
| Outer 12 .007 | 1 | 0/1 | 1/1 | 1/1 |
| Outer 12 .021 | 4 | 4/3 | 4/4 | 4/4 |

NTN totals unchanged at 4/8 for T5, E24 and E32 for both models, but all four correct labels switch from inner to ball. E24/E32 predict all eight NTN records as ball under mixed; no claim of improved NTN overall accuracy or manufacturer generalization. SKF E24 LR 25/37 vs 19/37, RF 31/37 vs 13/37; E32 LR 30/37, RF 33/37. Manufacturer, diameter, depth and class coverage confounded; fold 2 all NTN absent from training. No NTN outer records. T4 RF achieves 6/8 NTN yet only 16/45 overall, illustrating subgroup tradeoffs. Hard record 197 outer .014 is correct in only 2/36 group model/configuration combinations; E24 RF and E32 both models predict ball. E32 RF remaining errors: 197, ball 223–225, inner NTN 3001–3004. E24 LR predicts 210 incorrectly as ball with uncalibrated probability .988936; do not equate high confidence to reliability.

## 6. RPM model sensitivity

1440 matched mixed/nominal label comparisons (8 spectral sets x 2 models x 2 strategies x 45). 39 change (2.71%): 31 SKF, 8 NTN. 21 become correct moving to nominal, 11 become incorrect, seven switch between wrong classes. Group changes 34/720, load changes 5/720. Although NTN input vectors are identical under both policies, trained models differ because SKF training features differ; NTN predictions can change. This distinguishes feature-level invariance from model-level invariance.

| Set | Load LR/RF changed | Group LR/RF changed |
|---|---:|---:|
| R12 | 0/1 | 2/2 |
| E_low12 | 1/0 | 2/0 |
| E_high12 | 1/0 | 0/1 |
| E24 | 0/0 | 4/0 |
| E32 | 0/0 | 4/1 |
| O24 | 1/0 | 4/4 |
| R36 | 0/0 | 2/2 |
| T28 | 0/1 | 5/1 |

Largest pooled macro-F1 policy shift: group E24 LR .585243 mixed to .702381 nominal (+.117138), four corrected labels; group T28 LR .468906 to .568889. E24 RF unchanged predictions; E32 RF nominal decreases from .802420 to .777316. Preserve both RPM policies and do not choose nominal just because it wins a particular comparison. No inference of true NTN RPM from these results.

## 7. Conclusion and next step

The primary comparison supports physics-informed normalized envelope features within the selected CWRU data, particularly RF and outer-race diagnosis. Additional sidebands improve the observed group E32 results but are not unique ball signatures. No consistent cross-manufacturer improvement, and more features are not uniformly better. The best observed E32 RF group score is a descriptive exploratory outcome rather than an independent performance estimate. All 45 recordings have been examined repeatedly; the group proxy is not a verified physical-bearing identifier. No field accuracy, end-to-end normal/abnormal-to-diagnosis performance, calibrated confidence, causal improvement or untouched holdout claim. No new feature/model selection or parameter tuning. Final S2.5.6 will synthesize evidence and lessons, retain the full comparison and hard cases, verify the pending pytest result, and qualify the project freeze; no further training required for the current scope.
