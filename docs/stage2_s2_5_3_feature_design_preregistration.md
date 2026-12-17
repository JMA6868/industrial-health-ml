# Stage 2 — S2.5.3.1 Feature Design and Preregistration

**Date:** 2026-12-17  
**Status:** Feature design frozen before implementation and new model fitting; exploratory, informed by prior labeled spectral review.  
**Parent freeze:** S2.5.2 `5ce3b9b7605d8794c18769a4209df71a71ca6368` ([spectral evidence review](stage2_s2_5_2_final_spectral_evidence_review.md)).  
**Other references:** S2.5.1 `715b91d`, S2.4 `97b4c3b`, Stage 1 `df392c6` (main/v1.0).  
**Scope:** Same 45 CWRU 12 kHz DE fault recordings (13 inner, 13 ball, 19 outer). No normal samples in conditional diagnosis, no external dataset, no altered splits, no new classifier fitting in S2.5.3.

## 1. Hypotheses and evidence

H1: fixed normalized physical reference-band features may improve condition-group transfer over the frozen S2.4 time-domain baseline. H2: relative spectral power may reduce sensitivity to overall amplitude scaling (not arbitrary frequency-dependent acquisition differences). H3: fixed ball-related modulation sidebands may add information beyond existing reference bands. H4: common order-spectrum bins that do not assume internal bearing geometry may be useful for cross-manufacturer cases.

S2.5.2 reported strong SKF inner/outer envelope reference-band power but inconsistent ball signatures and weaker NTN inner references. Both envelope channels must be retained, including difficult cases. S2.4 documented RMS/STD correlation .999998. These observations motivate the design; they are not independent confirmatory evidence. The entire selected dataset and its labels have already been examined. Preregistration here means fixed rules before new model fitting, not a prospective untouched holdout. No improvement is guaranteed.

## 2. Input contract and speed policy

Reuse the exact S2.5.2 frozen PSD outputs (recordings.csv, candidates.csv, spectra.npz, run_config.json) and S2.4 archived five-feature recording table, plus frozen manifest and splits. Do not recompute Welch/Hilbert with new parameters. Compare actual input SHA256 against the respective frozen reports where available; verify 45 unique aligned recording IDs, exact channel order raw/env_1k_3k/env_3k_5k, frequency grid 0:0.5:6000 Hz, shape (45,3,12001), finite nonnegative PSD, positive reference power, 3240 unique candidate rows and declared config. Verify metadata and RPM sources against S2.5.1 inventory; validate 37 observed and eight fallback. Recompute original 12 band fractions from PSD and compare to candidate CSV at rtol=1e-10, atol=1e-15. Reject mismatch rather than silently accept alternate evidence. If original outputs unavailable or hashes differ after reproducible regeneration, stop and document lineage and review a new input checkpoint before proceeding; do not claim identical bytes. Do not rely on a temporary directory as durable backup.

For time features reuse full-precision available values from the S2.4 archived table (rounded archive, not raw full precision), verify schema and IDs. Preserve original T5 results as the comparison anchor; later replay on the archived values and compare predictions with original frozen outputs. Report any mismatch; do not replace the original anchor or tune to recover labels.

Two policies for every spectral block: mixed = valid file scalar else explicit nominal fallback; nominal = official load-level RPM for all 45. Time features identical under both. Speeds selected by provenance, never by class or candidate fault peak. No NTN geometry inferred; SKF reference-band centers are common candidates, not confirmed NTN physics. No direct predictor fields for recording ID, true label, RPM, load, manufacturer, fault diameter/depth, group, orientation, missingness, hashes, length or source. Label and identity only for joining, splitting and audit. One recording = one supervised sample. No across-record preprocessing during feature extraction.

## 3. Fixed feature blocks

### T5 and T4: statistical baseline

T5 ordered columns: rms_median, std_median, kurtosis_median, crest_median, rms_iqr. T4 omits std_median only. No other changes or feature selection. Use the archived S2.4 table; confirm exact header before implementing. Neither set is a new extraction from the spectral archive.

### R12 and E24: reference-band power

Let f be the frozen Hz grid, p be the channel's nonnegative PSD, s=RPM/60, and P=sum(p[f>=0.5 and f<=500])*0.5. For every target order k use center c=k*s, half-width w=max(1 Hz, .02*c). Relative band power B(k)=sum(p[0.5<=f<=500 and abs(f-c)<=w])*0.5/P. Use fractions in [0,1], not percentages, and untransformed linear values. No log, clipping, adaptive bands or peak-presence threshold. This is the exact S2.5.2 convention. Candidate maximum location and PSD remain audit-only, not additional predictors.

Fixed target ordering and names (identical to spectral audit):

| Target | Order |
|---|---:|
| shaft_1x | 1 |
| shaft_2x | 2 |
| FTF | .39828 |
| BSF | 2.35675 |
| BDF_2BSF | 4.7135 |
| BPFO | 3.5848 |
| BPFI | 5.4152 |
| BPFO_2 | 7.1696 |
| BPFI_2 | 10.8304 |
| BDF_2 | 9.427 |
| BPFI_minus_1x | 4.4152 |
| BPFI_plus_1x | 6.4152 |

R12 = all 12 on raw. E_low12 = all 12 on env_1k_3k; E_high12 = all 12 on env_3k_5k. E24 concatenates low then high. Feature names: `<mode>__rbp__<target>`. Each channel has its own reference denominator. Bands can overlap; summed band powers need not equal one. A target maximum or power is not proof of a fault line.

### S8: additional fixed FTF sideband candidates

A localized ball defect may be amplitude-modulated by cage rotation; explore BSF and 2BSF reference sidebands at +/-FTF, not a confirmed modulation mechanism or known NTN order. Use the same band-power equation, both envelope channels, no raw sideband extension. Four targets in fixed order:

| Name | Center order |
|---|---:|
| BSF_minus_FTF | 1.95847 |
| BSF_plus_FTF | 2.75503 |
| BDF_minus_FTF | 4.31522 |
| BDF_plus_FTF | 5.11178 |

Concatenate four low then four high. Names use same rbp convention. Existing E24 includes BPFI sidebands and harmonics. E32 = E24 + S8. No ratios with unstable denominators, additional harmonics or feature search. Some sidebands overlap shaft or other reference bands; not independent evidence. Test the block as an incremental exploratory hypothesis rather than interpreting it as measured ball modulation.

### O24: common order-spectrum power

A geometry-independent grid (not speed-independent) avoids using specific SKF bearing reference centers. For each envelope channel calculate 12 contiguous order bins j=0,...,11, covering [j,j+1) for j<11 and [11,12] for j=11. Convert each existing Hz grid center to order f/s. Intersect each bin with the same 0.5–500 Hz reference region. Feature = sum of PSD bins times df divided by P above. Use half-open masks, no interpolation, zero-padding, overlap or fitting; last bin includes exact order 12. Frequencies above order 12 are excluded from numerator, retained in denominator up to 500 Hz, so sums per channel can be less than one. Require support in all bins for this dataset; no data-dependent grid changes. Names `<mode>__order_power__00_01` through `11_12`. Concatenate low then high (24 features). One-order bins deliberately coarse to limit dimensions; not a fine-resolution order tracking method. This representation can still reflect acquisition, RPM and condition confounding.

## 4. Frozen feature sets and downstream comparison plan

Keep the complete block columns in fixed order T5, R12, E24, S8, O24 (73 distinct predictors per policy). T4 is a view of T5. The two feature tables have identical schemas and ordered 45 rows. CSVs carry only recording_id plus allowlisted predictors; separate labels/metadata audit table and schema describing feature family, units, channel, bounds and RPM policy. The complete table is an archive, NOT a 73-feature model. No all-features model, automatic selection, global scaler, PCA, imputation or log transform in this first study.

| Set | Columns | Dimension | Contrast |
|---|---|---:|---|
| T5 | original T5 | 5 | original baseline replay |
| T4 | reduced T4 | 4 | redundant STD removal |
| R12 | raw references | 12 | raw comparator |
| E_low12 | low envelope references | 12 | same-dimensional raw vs envelope |
| E_high12 | high envelope references | 12 | same-dimensional channel comparison |
| E24 | both envelope references | 24 | primary new model, vs T5 and single channels |
| E32 | E24 + S8 | 32 | incremental ball-related sidebands |
| O24 | common envelope orders | 24 | geometry-independent comparator vs E24 |
| R36 | R12 + E24 | 36 | incremental envelope vs raw; raw vs envelope complement |
| T28 | T4 + E24 | 28 | complementary statistics vs E24 and T4 |

Run each set with unchanged S2.4 LR and RF on both original S2.3 split strategies. T5/T4 fit once each because speed policy irrelevant; other eight sets run both policies. Total 18 feature-policy configurations x 2 models x 7 folds = 252 fold fits, 18 x 2 x 2 x 45 = 3240 validation prediction rows. This budget is a fixed comparison, not a hyperparameter search. No additional models or feature combinations without an explicitly new protocol. Main contrast: mixed E24 versus frozen T5, pooled macro-F1 under condition_group_3fold, with accuracy, per-class recall, confusion matrix and all other predefined comparisons reported. More features may overfit: only 27–32 training recordings in the primary split. No statistical significance or causal claim from reused correlated folds; no winner-only reporting. No selecting the best channel per record/class/manufacturer or treating a best set as independently validated.

Models unchanged: LR StandardScaler fit only on training fold then LogisticRegression(C=1.0,max_iter=2000,random_state=42); RF RandomForestClassifier(n_estimators=200,max_depth=5,min_samples_leaf=2,random_state=42,n_jobs=1). Same library versions where practical, record actual versions, convergence warnings, and any replay discrepancy. No class weighting/tuning unless separately preregistered. Use build_splits without changing assignment; class order inner_race,ball,outer_race. Report per fold and pooled OOF once per recording, subgroup manufacturer/condition/size/load and all failures including NTN and singleton outer .014. Condition-group proxy is not physical bearing ID. No training or model scoring in S2.5.3; execution is deferred to S2.5.4–S2.5.5.

## 5. Implementation and quality gates

Before writing actual feature outputs: check input evidence lineage; exact schemas/IDs, finite values, nonnegative PSD, positive denominator, valid speeds, known channel and target definitions. Unit tests on synthetic spectra: known peak and exact band boundary, zero-power/nonfinite rejection, gain invariance, order-grid mapping and no double count at shared boundaries, feature count/order, metadata independence, same-RPM policies identical, explicit rejection of duplicates, incomplete data or changed schema/config, never overwrite outputs. Check exact R/E agreement with frozen candidate rows, all 45 rows present in both policies, S/O recomputed from PSD, no NaN/inf, fractions in [0,1] with roundoff tolerance, O per-channel sum <=1, mixed vs nominal identical for NTN by construction, T block identical across policies. Reject empty band support. No silent zero imputation (a genuinely zero-power supported band is valid). 

Quality audit after extraction: ranges, zeros, constant/near-constant columns, pairwise correlations, repeated columns, dimension vs training sample size, per-record and per-group distributions, mixed/nominal deviations, S2.4 replay-ready feature agreement. Do not delete features based on all-record QC or labels; record issues and version any protocol change before model fitting. Train-only scaling later. Archive feature schema, audit metadata, feature CSVs or their hashes, config/input hashes and reproducible command; no raw MAT or large PSD binaries in GitHub.

## 6. Completion and handoff

- [x] S2.5.3.1: predeclare feature blocks, dimensions, exact equations, and comparison plan.
- [ ] S2.5.3.2–4: implement reference, modulation and common order blocks.
- [ ] S2.5.3.5: tests and first feature extraction from verified inputs.
- [ ] S2.5.3.6: feature quality audit and qualified freeze before any new classifier fitting.
- [ ] S2.5.4–5: execute fixed ablation/comparative models, report every result.
- [ ] S2.5.6: final evidence review; no industrial generalization or new independent holdout claim.

This commit freezes a design, not validated features or new accuracy results. Stage 1, S2.4, S2.5.1, S2.5.2, existing code and split assignments remain unchanged.
