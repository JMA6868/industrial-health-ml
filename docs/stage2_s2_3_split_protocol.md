# Stage 2 — S2.3 Predeclared Exploratory Split Protocol

**Status:** Split algorithms, snapshot memberships, and tests committed. Codespaces regression suite still needs to be run after these changes.
**Scope:** Conditional fault diagnosis on 45 previously examined CWRU Drive-End fault recordings only (Inner Race 13 / Ball 13 / Outer Race 19).
**Frozen baseline:** Stage 1 GitHub release `v1.0` at `df392c6` is unchanged.

## 1. Two complementary designs

### A. Leave-One-Motor-Load-Out (`leave_one_load_out`)

Four folds: hold out *all* fault recordings at load 0, 1, 2, or 3 HP respectively; train on the other three loads.
An individual recording belongs only to one role per fold. All 45 fault recordings appear in validation exactly once across folds.

| Validation load | Inner Race | Ball | Outer Race | Validation total | Training total |
|---|---:|---:|---:|---:|---:|
| 0 HP | 4 | 4 | 7 | 15 | 30 |
| 1 HP | 3 | 3 | 4 | 10 | 35 |
| 2 HP | 3 | 3 | 4 | 10 | 35 |
| 3 HP | 3 | 3 | 4 | 10 | 35 |

**Caution:** this is an exploratory cross-load test, NOT bearing-independent evaluation. Motor-load recordings may share the *same physical bearing and seeded defect* between train and validation. It is an intentionally weaker reference protocol.

### B. Condition/Defect-Size Proxy Group 3-Fold (`condition_group_3fold`)

Group key: exact original fault condition (including 3/6/12-o'clock Outer Race orientation) plus defect diameter.
The deterministic algorithm sorts groups by descending number of recordings, then lexicographic group key, and places each group in the least populated of three folds **within its class** (fold ID breaks ties).
This prevents an identical documented condition + diameter from appearing on both sides of one fold; it does **not** establish true physical-bearing independence.

| Fold | Inner Race | Ball | Outer Race | Validation total | Training total |
|---|---:|---:|---:|---:|---:|
| 0 | 5 | 5 | 8 | 18 | 27 |
| 1 | 4 | 4 | 6 | 14 | 31 |
| 2 | 4 | 4 | 5 | 13 | 32 |

Every fold has all three diagnosis classes in train and validation. Each proxy group is assigned to exactly one validation fold. This stricter condition-shift study has substantial load, manufacturer, fault-size and fault-orientation confounding; report these limitations prominently.

**Selection rule:** Both strategies are predeclared as *complementary exploratory evaluations*. Do not select the best-looking strategy after seeing results; report both, including any difficult or failed folds. Treat the proxy-group strategy as the primary conservative stress test, and leave-one-load-out as an explicitly weaker cross-load reference.

## 2. Versioned artifacts

- `src/stage2_split_protocol.py`: deterministic membership builder, class checks, group-leakage checks and non-overwriting CSV writer.
- `tests/test_stage2_split_protocol.py`: deterministic fold membership, class coverage, train/validation isolation, corruption detection, and checked-in snapshot tests.
- `docs/stage2_s2_3_leave_one_load_out_splits.csv`: immutable proposed protocol membership, 180 rows (4 x 45).
- `docs/stage2_s2_3_condition_group_3fold_splits.csv`: immutable proposed protocol membership, 135 rows (3 x 45).
- Input metadata: `docs/stage2_s2_2_cwru_manifest.csv`, produced by `src/stage2_cwru_manifest.py`.

Each CSV row specifies strategy, fold, role, recording ID, proposed diagnosis class, motor load and condition-group proxy.
Only the 45 Fault recordings are included. Healthy recordings 97–100 are not a fault-type target. Window extraction, transformation fitting and learning are not performed at this stage.

## 3. Execution and verification

From the GitHub Codespace, after switching/pulling the Stage 2 branch:

```bash
python -m pytest -q
python -m src.stage2_split_protocol --strategy leave_one_load_out
python -m src.stage2_split_protocol --strategy condition_group_3fold
python -m src.stage2_split_protocol --strategy leave_one_load_out --output /tmp/stage2_load_check.csv
python -m src.stage2_split_protocol --strategy condition_group_3fold --output /tmp/stage2_group_check.csv
diff -u docs/stage2_s2_3_leave_one_load_out_splits.csv /tmp/stage2_load_check.csv
diff -u docs/stage2_s2_3_condition_group_3fold_splits.csv /tmp/stage2_group_check.csv
```

CSV writing is explicit and refuses to overwrite an existing file; choose different temporary filenames on repeated runs.

## 4. Leakage guardrails before S2.4

1. Allocate roles at the recording level **before** deriving signal windows. All windows (including overlapping windows) inherit the recording's role.
2. Fit any feature transformations, normalization/scaling, imputation, feature selection, calibration and hyperparameters on training data only, inside each fold. No global feature fitting.
3. Do not use validation data for threshold tuning and then call that same fold an independent final test.
4. Report fold-wise recording-level confusion matrices and macro-F1, not only aggregated window-level accuracy. Explain unequal fold support, and report class-specific failures.
5. All 49 local CWRU recordings were previously exposed in Stage 1; neither strategy creates a new untouched holdout. Bearing identities remain unknown.
6. The proxy group is only condition + diameter, not proof of independent fault instances. Shared machine/setup, manufacturer/depth and acquisition artifacts can still influence apparent performance.
7. Include every predeclared fold in reporting. Do not silently drop challenging folds or change split assignments after examining model results.

## 5. Completion gates

- [x] Predeclare both exploratory strategies and label supported claims.
- [x] Commit stable split snapshot CSVs and matching algorithm.
- [x] Add automated membership/class/group-leakage assertions.
- [ ] Run full automated test suite and snapshot diff in Codespaces.
- [ ] Confirm against prior S2.2 MAT audit (49/49 previously passed).
- [ ] Freeze split protocol before training S2.4 baseline models.

**No Stage 2 model has been trained and no classification accuracy has been measured here.**
