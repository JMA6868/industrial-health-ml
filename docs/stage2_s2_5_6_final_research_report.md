# IndustrialSense AI — Stage 2 Final Research Review and Qualified Freeze

**Date:** 2026-12-17  
**Status:** COMPLETE — frozen for the defined CWRU-only exploratory research scope.  
**Branch:** stage2/data-provenance-audit  
**Final test gate:** user reported `398 passed` for S2.5.4; duration and full terminal log not supplied. This records the user-run result, not an independently executed test run.  
**Scope:** Stage 1 normal/abnormal remains the required project deliverable; Stage 2 is a separate exploratory three-class diagnosis investigation.

## 1. Executive summary

Stage 2 investigated whether physical knowledge of rolling-element bearings can improve fault diagnosis relative to traditional time-domain statistics under more conservative condition-group evaluation within the selected CWRU dataset. The primary predeclared comparison, mixed-RPM E24 against T5, improved pooled macro-F1 for both fixed models, particularly RF (.414939 to .751687; accuracy 17/45 to 35/45). The best observed exploratory configuration was mixed E32 RF (37/45, .802420 macro-F1). This is not an independent test of a selected model. NTN performance did not improve overall for the primary comparison, even though the specific correct and incorrect labels changed. These results support the feature-engineering approach within the dataset, not industrial or manufacturer-independent diagnosis claims.

## 2. Research scope and methods

Use only CWRU data. Stage 2 contains 45 faulty drive-end 12 kHz recordings (13 inner, 13 ball, 19 outer), 37 SKF and eight NTN; 15 condition-group proxies. No normals in Stage 2, no external data, no deployment or end-to-end Stage 1-to-Stage 2 evaluation. A recording, not an overlapping window, is the prediction and split unit. Physical bearing identifiers are not verified; condition groups are proxies. Both fixed split strategies are retained: leave_one_load_out (4 folds) and condition_group_3fold (3 folds, validation sizes 18/14/13). All recordings have been examined, so neither is an untouched holdout.

S2.4 statistical features use 1200-sample windows and 600-sample step, aggregated per recording. T5: RMS median, population STD median, excess kurtosis median, crest-factor median, RMS IQR. T4 excludes STD. The archived eight-decimal T5 feature values reproduce all 180 original prediction labels in the final runtime.

S2.5.1: SKF DE geometry reference orders BPFI 5.4152, BPFO 3.5848, BSF 2.35675, FTF .39828, 2BSF 4.7135. SKF geometry is not verified for NTN. 37 file-reported RPM and eight nominal fallbacks; file-reported speed is not independently calibrated. Mixed policy uses file RPM when available, nominal policy uses nominal speed for all. Preserve both.

S2.5.2: raw and two Hilbert envelope PSDs (carrier bands 1–3 kHz and 3–5 kHz), fixed filtering and Welch 2-second windows, 0.5 Hz frequency grid. 135 spectra. S2.5.3: relative power against fixed 0.5–500 Hz denominator, center frequency from reference order and RPM, half-width max(1 Hz, 2% center); sidebands and common order bins with hard boundaries. 73 predictors archived per recording per policy, not a 73-feature fitted model. Independent numerical audit in S2.5.3 report records 6120/6120 spectral values matched and 3240/3240 reference fractions matched. Metadata remains outside model predictors.

S2.5.4: ten feature sets, 18 feature-policy configurations, two unchanged model families (LR with fold-local StandardScaler, C=1, max_iter=2000, seed42; RF 200 trees, depth5, min leaf2, seed42, n_jobs1), seven folds, 252 fits, 3240 OOF predictions. No hyperparameter search, no global fitted scaling, no automatic feature selection. Baseline replay gate passed before additional configurations executed.

## 3. Primary and secondary results

Pooled condition-group results, all using the same 45 recordings. Mixed RPM for spectral sets.

| Model | T5 correct / macro-F1 | E24 correct / macro-F1 | E32 correct / macro-F1 |
|---|---|---|---|
| LR | 23/45 / .531987 | 29/45 / .585243 | 34/45 / .729415 |
| RF | 17/45 / .414939 | 35/45 / .751687 | 37/45 / .802420 |

Primary E24 improvement: LR +13.33 percentage points accuracy and +.053256 macro-F1; RF +40 percentage points and +.336748 macro-F1. E32 is a predeclared secondary ablation, but identifying it as the best observed result is retrospective, not independent validation. Full 72 pooled metrics, 252 fold metrics, comparisons, and all 15 condition-group counts are preserved in the S2.5.5 report and original evidence.

RF condition-group recall by class:

| Class | T5 | E24 | E32 |
|---|---|---|---|
| Inner | 4/13 | 9/13 | 9/13 |
| Ball | 7/13 | 8/13 | 10/13 |
| Outer | 6/19 | 18/19 | 18/19 |

Equal-dimensional envelope vs raw PSD comparisons support the envelope representation: mixed group LR raw .4750, low .5267, high .7252; RF raw .4223, low .7773, high .7109. No universal best envelope band. Removing nearly redundant STD (T4) did not improve group macro-F1. Adding sidebands improved mixed E32 over E24 in both models, but four of five LR corrections were inner faults, so sideband features are not ball-exclusive. Adding raw or time statistics gave model-dependent effects. Common order bins did not resolve NTN diagnosis. Do not infer causal importance of a specific band, or that a higher-dimensional feature set necessarily generalizes better.

## 4. Negative evidence and boundaries

- **Cross-load is not cross-condition.** R12 mixed LR gets 43/45 under cross-load but 22/45 under condition-group. Shared condition groups across loads can make the easier evaluation optimistic for the stricter goal. Neither split proves physical-bearing independence.
- **NTN remains unresolved.** T5, E24 and E32 each get 4/8 NTN in mixed group evaluation, for both models. T5 gets four NTN inner correct and four ball wrong; E24/E32 label all eight as ball. RF SKF performance improves from 13/37 to 31/37 (E24) or 33/37 (E32). The NTN manufacturer, fault size/depth, and class coverage are confounded; no NTN outer recordings exist. Geometry uncertainty and distribution shift cannot be separately identified.
- **Persistent errors:** E32 mixed RF misses outer 197, ball 223–225, NTN inner 3001–3004. Do not omit these cases. No calibrated confidence claim; high predicted probability can accompany an incorrect label.
- **RPM sensitivity:** 39/1440 paired predictions changed between mixed and nominal policies; 34/720 group, 5/720 load. E24 LR group macro-F1 .585243 to .702381, while E32 RF decreases .802420 to .777316. NTN inputs can be unchanged yet predictions change because training data change. Geometry-independent order representation is not RPM-independent.
- **Small sample size:** 45 recordings and 15 condition proxies, group training counts 27/31/32. Centered E32/R36 ranks 26/30/31. No feature deletion or tuning based on all-record QC. Overfitting risk persists, and changes in scores cannot be uniquely attributed to overfitting.
- **Normalization:** relative PSD power cancels common multiplicative gain mathematically under the fixed transform; no independently controlled acquisition/gain robustness experiment was performed. No physical-bearing independence, field diagnostic accuracy, independent external validation, causal mechanism proof, or end-to-end system accuracy claim.

## 5. Evidence chain and reproducibility

| Milestone | Reference |
|---|---|
| Stage 1 stable main and v1.0 | df392c6d1993eb40a198e8c0944f2ee66d579cd3 |
| S2.4 original baseline | 97b4c3b7ec58549fb70d8b16a3dc4ae8609c9d01 |
| S2.5.1 geometry/RPM freeze | 715b91d3ee4479ecf69190468c185dfe26e6315f |
| S2.5.2 spectral freeze | 5ce3b9b7605d8794c18769a4209df71a71ca6368 |
| S2.5.3 preregistration | 835ac8b25fb79bae0851c636eb430366e7b40439 |
| S2.5.3 feature freeze | 37f9433b4c679f608476416bcfcd63eecdcc3dc3 |
| S2.5.4 implementation | 6bec197f132047968f63bd6ee83296d6b434284c |
| S2.5.5 comparative audit | ca891abe3709257bf66354db931f5afd435611d5 |

Detailed reports: [S2.4](stage2_s2_4_final_research_report.md), [S2.5.1](stage2_s2_5_1_final_rpm_evidence_review.md), [S2.5.2](stage2_s2_5_2_final_spectral_evidence_review.md), [S2.5.3 design](stage2_s2_5_3_feature_design_preregistration.md), [S2.5.3 QC](stage2_s2_5_3_final_feature_quality_audit.md), [S2.5.4 protocol](stage2_s2_5_4_ablation_protocol.md), [S2.5.5 comparison](stage2_s2_5_5_comparative_model_evaluation.md).

Evidence retained outside Git under industrialsense-ai-private/evidence/:

| Directory | Contents |
|---|---|
| stage2_s2_5_2_first_run | recordings.csv, candidates.csv, spectra.npz, run_config.json |
| stage2_s2_5_3_first_run | both feature tables, metadata, schema, summary |
| stage2_s2_5_4_first_run | predictions, fold/pooled metrics, replay, metadata, warnings, summary |

Original transfer archive SHA-256 references from prior audits:

- S2.5.2: b319003c77819a9c8752f57410b4250658fc58ee18eae33b3261be9245c607b4
- S2.5.3: 1a65bd606f213bdfa6ee42e9d8659240bebef05c2999c52f0cd1c0f3d781b119
- S2.5.4: 621ce79e19d61cc43c3808e290309d247c0050e51a5bbe5009d6199e1dbf7174

Individual member hashes and exact configuration appear in the respective frozen reports and run summaries. Final model runtime NumPy 2.5.4, SciPy 1.18.1, sklearn 1.9.1. S2.5.5 records 180/180 baseline labels, 252/252 fold metrics and 72/72 pooled metrics independently verified from predictions, zero recorded model warnings. These are prediction/arithmetic audits rather than independent refitting of all models. The final user-reported 398 passed closes the test gate without rerunning unchanged code. This final synthesis references prior audited results; it does not perform a new archive or fit audit.

Keep an external copy of the three original evidence archives; Codespaces workspace alone is not a durable backup. The original temporary-directory loss required restoring evidence from ZIP; do not rely on /tmp. Transfer ZIP copies at root can be removed only after backup and extraction are verified. Keep the private evidence excluded from Git. Do not delete the original evidence folders. Git stores source and reports, not all binary evidence; repository alone is not the complete research archive.

## 6. Lessons Learned for project presentation

1. **Data provenance before modeling:** inventory source, experiment rig, bearing manufacturer/geometry, sensor placement/calibration, gain, sampling, fault creation, units, load/speed and uncertainty before defining features or splits. Unknown metadata must remain explicitly unknown. A nominal value or reference geometry is not an observation.
2. **Evaluation design precedes model optimization:** overlapping windows are not independent. Group at the recording level, choose proxies carefully and distinguish load transfer from unseen conditions and unseen physical assets. Strong metrics under weak evaluation can be misleading.
3. **Physical insight can matter more than algorithm complexity:** fixed conventional LR/RF improved with envelope features; matched-dimension ablations help separate representation effects from feature count. Do not claim all observed improvements come from a single physical mechanism.
4. **Correlation is not predictive redundancy:** RMS/STD near-perfect correlation did not make T4 better. Use predeclared ablations instead of deleting features after reviewing all records.
5. **Numerical and predictive robustness differ:** hard frequency masks amplify small RPM shifts, and unchanged test features do not ensure unchanged predictions when training changes. Evaluate the complete pipeline under both policies.
6. **Sample size constrains dimensionality and claims:** full-dataset rank does not imply training-fold rank. Correctness of implementation and 398 passing tests do not establish predictive generalization.
7. **Evidence persistence and traceability are research requirements:** hash inputs/outputs, record versions, retain intermediate artifacts, use replay gates, preserve failures and external backups. A clean Git status is not proof private evidence is backed up.
8. **Negative results are research results:** manufacturer shifts, difficult fault conditions, failed ablations and error regressions remain in the final narrative. Report every planned configuration; distinguish predeclared primary evidence from retrospective best performance.

## 7. Freeze decision

The defined Stage 2 investigation is complete. Preserve the two models, feature definitions, fixed folds, existing evidence and all reported outcomes. No additional fits, parameter adjustment, data-driven feature selection or external data are needed for this scope. E32 RF is an exploratory candidate for future independent research, not a production model or a newly validated release. A future extension would require separately approved scope and independent bearings with verified geometry and acquisition metadata; no such extension is initiated here.

This documentation-only commit is the Stage 2 freeze reference on the existing research branch, not a Git tag, merge, or replacement of Stage 1 v1.0. The next project-level task, if requested, is to synthesize Stage 1 and Stage 2 into a research/engineering portfolio and presentation with the limitations intact.
