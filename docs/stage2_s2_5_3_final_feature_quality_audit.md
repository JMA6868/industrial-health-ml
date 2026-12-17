# Stage 2 — S2.5.3 Final Feature Quality Audit and Qualified Freeze

**Date:** 2026-12-17  
**Status:** Completed and frozen for the predeclared exploratory model comparisons; no new classifier fitted.  
**Design:** `835ac8b25fb79bae0851c636eb430366e7b40439` ([preregistration](stage2_s2_5_3_feature_design_preregistration.md)).  
**Implementation:** `a8f344e18be172f466cbf67d1a7101761eabca00` ([first-run instructions](stage2_s2_5_3_feature_extraction_first_run.md)).  
**Previous freezes:** S2.5.2 `5ce3b9b`, S2.5.1 `715b91d`, S2.4 `97b4c3b`, Stage 1 `df392c6`.

## 1. Actual execution and lineage

User reported 390 pytest tests passed in 9.98 s. Initial CLI attempt failed before extraction because the prior evidence in /tmp was missing. Restore the original evidence ZIP into industrialsense-ai-private/evidence/stage2_s2_5_2_first_run, then run the unchanged CLI with output industrialsense-ai-private/evidence/stage2_s2_5_3_first_run. The successful user terminal output reported 45 recordings x 73 predictors per policy, 3240/3240 reference-band fractions matched. No hash bypass, changed parameters, data omission or raw waveform regeneration. User transferred five files in s2_5_3_first_run_evidence.zip.

The audit runtime read both original ZIPs directly; CRC checks passed. New output hashes matched all four self-reported output hashes. Four original spectral member hashes matched the new run summary and S2.5.2 freeze. Original source configuration matches; NumPy 2.5.4 and source SciPy 1.18.1. Time archive Git blob 083041e39268520602d5977a5c5deae52a56b138 checked via repository fetch; all 45 canonical eight-decimal time rows agree with the archived table (225 values per policy); time columns identical between policies. The original time data are rounded archival values, not original full-precision raw extraction. Replay predictions will be checked later, not assumed. RPM inventory hash is reported by the successful CLI, not independently rehashed from repository bytes in this review.

| Evidence | SHA-256 |
|---|---|
| s2_5_3_first_run_evidence.zip | 1a65bd606f213bdfa6ee42e9d8659240bebef05c2999c52f0cd1c0f3d781b119 |
| audit_metadata.csv | 4659bd32ad7d1e04160fa52c64682884638a60e49023ebb7d98c13b2835edf19 |
| features_mixed.csv | 1ba1f49515006505a1d0600be6224ecc87150942ab75f4da16d66d22be0b9a9f |
| features_nominal.csv | 29ff197835f918695c401b172ccefc6502dbb053c778c8ed9d5498c2cdad4f53 |
| feature_schema.json | 7f7cac0351d0d6a2b682a8a9ca1ab568c1a3dbfb569e974fe31ecbab6a38b075 |
| run_summary.json | ebd5446318b13af67558c2b61f1ceabc4a029a81c11205a2b164132a04f5cafe |
| S2.4 time archive (CLI-reported) | 2c0bb67c0809954feca98a82c4b0c61ab667f5eeeaa854b08fdd62f81f1d40dd |
| Derived feature-quality inventory CSV | 60b09f8d4d83589d928bd09bff0b4015075c347f561051e3dc542070966410ce |

The source PSD evidence hash references remain in S2.5.2. New ZIP and derived quality inventory provided/retained outside GitHub. Keep both evidence directories and external backup; /tmp is transient, workspace persistence is not a backup guarantee. A transfer ZIP in repository root may be deleted after external backup is confirmed; do not remove either evidence directory or stage private material.

## 2. Independent numerical audit

Exact same 45 unique, ordered recording IDs in both tables, audit metadata and PSD archive; 13 inner, 13 ball, 19 outer, 15 condition proxies; 37 file-reported RPM and eight nominal fallback. Metadata matches prior recording table for label, condition group, manufacturer, load, nominal/file/mixed speed, RPM source and raw MAT hash; all hashes unique. Exact predictor column order T5/R12/E24/S8/O24 and ten feature subsets match the frozen protocol. Recording ID only a join key; audit metadata separate. No labels or provenance columns in predictors.

Independent NumPy calculation from original 135 PSDs, using fixed 0.5 Hz grid and masks, recomputed all 6120 spectral values (45 x 68 x 2), with max absolute difference 0.0 against round-trip-parsed CSVs; original 3240 reference fractions also match. All sideband and order bins had grid support. No NaN/inf, no zero cells, no constant columns, no exactly duplicate feature columns or duplicate full feature vectors. All spectral fractions within [0,1]; no spectral column range <=1e-8 (descriptive threshold only). Both 45x73 tables valid. The common-order sums are <=1: mixed low .741399–.990663, high .789076–.992748; nominal low .742882–.990663, high .789076–.992748. Tail above order 12 remains in denominator, so sums need not equal one. These checks validate PSD-to-feature calculation, not raw MAT-to-PSD or independently calibrated speed.

| Block | Dim | Mixed min | Mixed max | Nominal min | Nominal max |
|---|---:|---:|---:|---:|---:|
| T5 | 5 | -.18960896 | 28.87489829 | -.18960896 | 28.87489829 |
| R12 | 12 | 8.352604e-8 | .294693742 | 8.352604e-8 | .294693742 |
| E24 | 24 | 8.891595e-5 | .624099201 | 8.891595e-5 | .624113594 |
| S8 | 8 | .000150765 | .107744782 | .000090148 | .120955973 |
| O24 | 24 | .000988956 | .629792563 | .000988956 | .629792563 |

T5 negative minimum is valid excess kurtosis. Absolute numerical ranges do not imply relative feature importance.

## 3. Redundancy and dimension

Pearson correlation across all 45 rows, descriptive only: 2628 unique feature pairs; mixed 21 pairs with |r|>=.95, one >=.99; nominal 20 and one respectively. No exact duplicate columns. RMS/STD .999997591 in both. Other mixed examples: low BPFO vs high BPFO_2 .985076; low BPFI vs low order 5–6 .983365; high BPFI vs high order 5–6 .983086; low/high BPFO .981790; low/high 2BSF .970670. Broad order bins can capture the same energy as narrow physical reference bands, and both envelope channels can be correlated. No all-record feature dropping or fitted transformation; T4 versus T5 and the fixed ablations remain the tests of redundancy and complementarity.

Centered, column-standardized mixed training matrices for the original deterministic condition-group split (computed using existing class/group greedy assignment, no changes): validation sizes 18/14/13, training sizes 27/31/32. Numerical ranks (NumPy default SVD tolerance), no constant train columns:

| Set | Dim | Fold 0 rank | Fold 1 rank | Fold 2 rank |
|---|---:|---:|---:|---:|
| T5 | 5 | 5 | 5 | 5 |
| T4 | 4 | 4 | 4 | 4 |
| R12 | 12 | 12 | 12 | 12 |
| E_low12 | 12 | 12 | 12 | 12 |
| E_high12 | 12 | 12 | 12 | 12 |
| E24 | 24 | 24 | 24 | 24 |
| E32 | 32 | 26 | 30 | 31 |
| O24 | 24 | 24 | 24 | 24 |
| R36 | 36 | 26 | 30 | 31 |
| T28 | 28 | 26 | 28 | 28 |

All ten sets have full column rank across all 45 rows, but that does not remove the training-fold rank limitation (centered rank <=n_train-1). LR regularization and RF depth constraints remain unchanged. High-dimensional fits may overfit; retain planned comparisons and do not select the best on reused folds as independently validated.

## 4. RPM sensitivity (no model)

Absolute paired change in relative power, percentage points, over all 45 records:

| Block | Pairs | Nonzero changes | Mean | P95 | Maximum |
|---|---:|---:|---:|---:|---:|
| R12 | 540 | 155 | .000378 | .001295 | .040466 |
| E24 | 1080 | 310 | .024312 | .069680 | 6.145844 |
| S8 | 360 | 114 | .212692 | 1.077864 | 6.827230 |
| O24 | 1080 | 330 | .130664 | .385460 | 6.827230 |
| All spectral | 3060 | 909 | .079787 | .161884 | 6.827230 |

Median change zero in every block. 30 recordings show any spectral change. SKF-only mean .097038 pp and P95 .206274 pp (2516 pairs); NTN identical by construction, not evidence of accurate NTN RPM. T5 identical across policies.

Recording 108 (1721 file vs 1730 nominal RPM) low envelope BSF_minus_FTF 4.031230% vs 10.858461%; order 1–2 6.936539% vs 13.763770%, order 2–3 9.806460% vs 2.979230%. The complementary changes are consistent with the same PSD bin moving between neighboring order masks. Recording 210 high envelope BSF 7.283853% vs 1.138009% (previously observed); 261 low envelope order 1–2 24.184198% vs 30.561385%. The fixed narrow-band and hard order-bin boundaries can amplify small RPM differences. S8 and O24 are not proven robust; preserve both policies and do not alter bins retrospectively.

## 5. Descriptive class and condition distributions

Common-order dominant bin of the per-bin median profile (not median individual peak; not classifier). Mixed policy:

| Group | n | Low envelope | High envelope |
|---|---:|---|---|
| Inner .007 | 4 | 5–6 | 5–6 |
| Inner .014 | 1 | 1–2 | 2–3 |
| Inner .021 | 4 | 5–6 | 5–6 |
| Inner .028 NTN | 4 | 3–4 | 3–4 |
| Ball .007 | 4 | 2–3 | 2–3 |
| Ball .014 | 1 | 0–1 | 0–1 |
| Ball .021 | 4 | 0–1 | 0–1 |
| Ball .028 NTN | 4 | 0–1 | 1–2 |
| Outer 3 .007 | 1 | 3–4 | 3–4 |
| Outer 3 .021 | 4 | 0–1 | 3–4 |
| Outer 6 .007 | 4 | 3–4 | 3–4 |
| Outer 6 .014 | 1 | 1–2 | 5–6 |
| Outer 6 .021 | 4 | 3–4 | 3–4 |
| Outer 12 .007 | 1 | 3–4 | 3–4 |
| Outer 12 .021 | 4 | 1–2 | 1–2 |

Across SKF class medians the dominant bins are 5–6 inner, 3–4 outer, 0–1 ball in both channels. NTN inner median profile dominated by 3–4 both; NTN ball by 0–1 low and 1–2 high. Counterexamples and condition dependence remain. The S8 low-envelope BDF_minus_FTF median is 6.2631% NTN inner versus .8560% NTN ball, .6881% SKF ball, .6495% SKF inner, .0965% SKF outer. Low-envelope BSF_minus_FTF median 2.2481% SKF inner vs 1.4284% SKF ball. Sidebands are not uniquely ball-specific. No confirmed NTN geometry, no peak-detection claim, no preselection or threshold tuning on this labeled review.

## 6. Freeze and handoff

All S2.5.3 quality gates met for the fixed exploratory comparison, with rank, correlation, RPM-boundary, cross-condition and manufacturer limitations retained. Freeze the feature definitions and the original two matrices by their hashes above. Existing implementation, splits, all earlier reports and Stage 1 remain unchanged. No new model fit, test-based selection or claim of improved classification. No external data.

Next S2.5.4–S2.5.5 implement the predeclared 18 feature-policy configurations, unchanged LR and RF, 7 folds, 252 fits, 3240 validation predictions. T5/T4 once each; all eight spectral combinations both policies. Use strict feature allowlists, frozen input hashes and train-only scaling; replay T5 and compare to archived original predictions, report any discrepancies. Primary comparison mixed E24 vs original T5 pooled macro-F1 under condition_group_3fold; report every configuration including accuracy, per-class and subgroup failures. No full 73-feature model, no automatic feature selection, no altered splits, no independent holdout claim. Model execution is a separate step.

Lessons learned: preserve intermediate artifacts and their hashes outside transient /tmp; distinguish validated deterministic calculations from validated predictive performance; broad order normalization is geometry-independent but not speed-independent; hard bin boundaries can amplify small speed differences; numerical diversity across a full dataset does not guarantee full rank inside training folds. All 45 recordings and labels previously examined, so these are exploratory within-CWRU results only.

This documentation-only commit is the S2.5.3 freeze reference, not a Git tag.
