# Stage 2 — S2.5.4 Feature Ablation: Fixed Evaluation Implementation

**Date:** 2026-12-17  
**Status:** Implementation and data-free tests authored; full pytest, baseline replay and actual model execution pending in Codespaces.  
**Parent freeze:** S2.5.3 `37f9433b4c679f608476416bcfcd63eecdcc3dc3`.  
**Frozen design:** [S2.5.3.1 preregistration](stage2_s2_5_3_feature_design_preregistration.md), `835ac8b`.  
**Previous baseline:** S2.4 `97b4c3b`, [report](stage2_s2_4_final_research_report.md). No changes to previous code, splits, features, model settings or evidence. Stage 1 main/v1.0 remains `df392c6`.

## Scope and gates

Same 45 previously examined 12 kHz DE fault recordings, one prediction per recording per configuration/model/strategy. Three classes, no normal labels, no external data or new holdout. No new raw MAT processing. Input all five S2.5.3 frozen files, strict byte SHA-256 checks against final quality report, exact schema and feature allowlist, finite values and bounds, archived T5 Git blob and value checks, matching IDs and provenance. Verify every fold assignment against the archived original S2.4 membership. Use the existing build_splits and make_model unchanged. StandardScaler only inside each training fold. Recording IDs and audit metadata are never predictor columns.

First replay T5 with the two models and both strategies (14 fits, 180 predictions). Check all 180 original prediction labels, true classes and fold identities against the frozen S2.4 archive. Original predictions remain the reference. If any predicted label differs, save replay, predictions, metrics, metadata, warnings and summary with status baseline_mismatch, exit nonzero; no other configurations fitted. Investigate rounded archived values, runtime versions and other reproducibility differences, not tune to force matching labels. This exact-match gate is an additional conservative execution decision, not a change to feature/model design. Reproduction of archived predictions is not independent performance validation.

When all 180 match, retain those fits and run the remaining 238 fits. T5 and T4 are speed independent (not_applicable policy). All eight spectral sets use mixed and nominal policies separately. No extra fits for T5 after replay. No all-73-feature model, no automatic selection, log/PCA, altered hyperparameters, or best-band-by-class decisions.

| Feature set | Dimension | Policies |
|---|---:|---|
| T5 | 5 | not_applicable |
| T4 | 4 | not_applicable |
| R12 | 12 | mixed, nominal |
| E_low12 | 12 | mixed, nominal |
| E_high12 | 12 | mixed, nominal |
| E24 | 24 | mixed, nominal |
| E32 | 32 | mixed, nominal |
| O24 | 24 | mixed, nominal |
| R36 | 36 | mixed, nominal |
| T28 | 28 | mixed, nominal |

Models: original LR with fold-local StandardScaler (C=1, max_iter=2000, random_state=42) and RF (200 trees, max_depth=5, min_samples_leaf=2, random_state=42, n_jobs=1). Both original leave_one_load_out (4 folds) and condition_group_3fold (3 folds). Fixed 18 x 2 x 7 = 252 fits; 18 x 2 x 2 x 45 = 3240 OOF prediction rows. Primary endpoint mixed E24 versus frozen T5 pooled macro-F1 under condition_group_3fold, separately for each model. Pooled scores computed on all 45 OOF rows, not average of fold scores. Report all configurations including fold and pooled accuracy, macro-F1, class recall/support, confusion matrices (inner_race, ball, outer_race order). Retain uncalibrated probabilities for error analysis, not as calibrated confidence. Capture all fit/predict warnings and actual NumPy/SciPy/sklearn versions. Later review will include subgroup and paired error analysis, ablation contrasts, RPM sensitivity, hard NTN and ball cases, and overfitting limitations. No independent or causal claim; all recordings already examined. The more conservative split is a condition proxy, not proven bearing independence.

## Codespaces execution

Run from root:

```bash
cd /workspaces/industrial-health-ml
git pull --ff-only
git rev-parse --short HEAD
python -m pytest -q
```

If tests pass:

```bash
python -m src.stage2_feature_ablation \
  --feature-dir industrialsense-ai-private/evidence/stage2_s2_5_3_first_run \
  --output-dir industrialsense-ai-private/evidence/stage2_s2_5_4_first_run
```

Keep both existing evidence directories unchanged; do not use /tmp for important results. Output directory must be new. A hash or missing-file error is a blocker, not permission to skip validation. If replay mismatch, send saved evidence before any further execution. If a write fails and leaves a partial directory, preserve it and use a new output path for any approved rerun.

| File | Full-run count (excluding header) |
|---|---:|
| predictions.csv | 3240 |
| fold_metrics.csv | 252 |
| pooled_metrics.csv | 72 |
| baseline_replay.csv | 180 |
| audit_metadata.csv | 45 |
| fit_warnings.json | variable |
| run_summary.json | status, counts, versions, input and output hashes |

On baseline mismatch only: 180 predictions, 14 fold metrics, 4 pooled metrics, 180 replay rows, status baseline_mismatch. No additional models run. The first-run CLI has not yet been executed in Codespaces.

```bash
cat industrialsense-ai-private/evidence/stage2_s2_5_4_first_run/run_summary.json
wc -l industrialsense-ai-private/evidence/stage2_s2_5_4_first_run/*.csv
python -m zipfile -c s2_5_4_first_run_evidence.zip \
  industrialsense-ai-private/evidence/stage2_s2_5_4_first_run/*.csv \
  industrialsense-ai-private/evidence/stage2_s2_5_4_first_run/*.json
```

Download transfer ZIP and retain external backup; do not commit transfer ZIP/private folders. Share pytest output, CLI output and ZIP for independent evidence review. No new accuracy claims until actual execution and review.

## Gates

- [x] Fixed ablation implementation authored with strict evidence and replay gates.
- [x] Data-free tests authored (config count, allowlist, original model settings, fold coverage, class-probability order, overlap, replay mismatch and stop, hash guard, no overwrite).
- [ ] Full repository pytest.
- [ ] Actual T5 replay.
- [ ] All remaining preregistered fits, only on replay pass.
- [ ] S2.5.5 verify counts, outputs, metrics and subgroup comparisons.
- [ ] S2.5.6 final evidence review and qualified freeze.
