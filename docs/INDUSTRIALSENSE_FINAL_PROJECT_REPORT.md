# IndustrialSense AI — Comprehensive Project Final Report

**Date:** 2026-12-17  
**Project:** IndustrialSense AI | Python | CWRU vibration research  
**Status:** Defined research scope complete; project consolidation P1.  
**Repository:** JMA6868/industrial-health-ml  
**Research anchors:** Stage 1 v1.0 `df392c6d1993eb40a198e8c0944f2ee66d579cd3`; Stage 2 `6aec86ba91bc29f71bd16a8a60525654ec30ab34`.

## 1. Executive summary

IndustrialSense AI demonstrates a reproducible engineering workflow for bearing health monitoring using public Case Western Reserve University (CWRU) vibration recordings. The project addresses two distinct research tasks: detecting abnormal recordings and investigating fault-type classification. Stage 1 is the required deliverable; Stage 2 is an optional exploratory extension, now completed. Neither is a production-deployed system, and a combined detection-to-diagnosis pipeline has not been evaluated.

Stage 1 establishes a frozen, healthy-calibrated RMS recording-level detector. It identified all 45 previously evaluated fault recordings and raised no alarms on two previously evaluated Normal recordings. Robustness experiments expose sensitivity to amplitude, acquisition differences and alarm persistence; they do not establish field performance.

Stage 2 examines the value of physics-informed spectral features using unchanged Logistic Regression (LR) and Random Forest (RF) models, fixed recording-level splits and systematic feature ablation. The primary mixed-RPM E24 versus T5 comparison under condition-group evaluation improves RF macro-F1 from .414939 to .751687 and accuracy from 17/45 to 35/45. The best observed secondary configuration, E32 RF, reaches 37/45 and .802420 macro-F1; this is exploratory, not an independent performance estimate. Manufacturer-related transfer remains unresolved.

The engineering contribution is the complete research process: provenance, signal processing, calibrated detection, physical feature engineering, leakage-aware evaluation, robustness investigation, automated testing and traceable experiment evidence.

## 2. Scope and objectives

- Build and verify a CWRU-only recording-level Normal vs Abnormal research detector.
- Investigate three-way fault diagnosis (inner race, rolling element/ball, outer race) separately on the selected fault recordings.
- Compare fixed baseline and physics-informed features without changing the models or folds after inspecting results.
- Preserve negative findings and qualify all performance claims.
- Deliver reusable Python modules, automated tests, reproducible demonstration and technical research documentation.

No external datasets, remaining-life prediction, actual fault-progression forecasting, multimodal fusion, production integration or independently validated field diagnosis are part of the completed scope. Predictive maintenance is an application motivation, not a demonstrated prognostic capability.

## 3. Dataset and provenance

The local inventory comprises 49 CWRU drive-end recordings: four Normal recordings at 48 kHz and 45 fault recordings at 12 kHz. The documented apparatus uses a motor, torque transducer/encoder, dynamometer, magnetic-base accelerometers and DAT acquisition. Defects were introduced by EDM. Exact sensor calibration, gain equivalence and physical-bearing identities remain unverified.

| Selected subset | Count | Role |
|---|---:|---|
| Normal 97–100 | 4 | Stage 1 calibration and descriptive evaluation |
| Inner race fault | 13 | Stage 1 abnormal; Stage 2 diagnosis |
| Ball fault | 13 | Stage 1 abnormal; Stage 2 diagnosis |
| Outer race fault | 19 | Stage 1 abnormal; Stage 2 diagnosis |

The 37 SKF fault recordings include .007, .014 and .021-inch defects; eight NTN recordings contain .028-inch inner or ball defects. Fault depth also varies by subset. There are no NTN outer-race records in the selected data. Manufacturer, defect diameter/depth and class coverage are confounded. Outer-race orientations are preserved as recorded (3, 6 and 12 o'clock), rather than interpreted as an independently controlled severity axis. Normal and fault acquisition conditions differ; resampling cannot establish sensor/gain equivalence.

All local recordings have been examined. Original role assignments remain useful historical records but do not create a new untouched holdout. Recording IDs are not physical-bearing IDs.

Source: [acquisition metadata audit](step27_official_acquisition_metadata_audit.md), [data exposure inventory](step27_x_data_exposure_inventory.md), [Stage 2 final report](stage2_s2_5_6_final_research_report.md).

## 4. Implemented research architecture

Two separate workflows share validated CWRU inputs and recording identity:

- Stage 1: MAT loader -> sample-rate harmonization -> overlapping RMS windows -> fixed Normal P99 threshold -> recording-level anomaly fraction -> Normal/Abnormal.
- Stage 2: selected fault recordings -> metadata and RPM audit -> raw/envelope PSD -> frozen recording-level statistical and spectral features -> predeclared feature subsets -> fixed training/validation folds -> LR/RF -> out-of-fold predictions and error analysis.

Supporting layers: input validation, automated regression tests, configuration and file hashes, deterministic split definitions, version control, archived reports and external evidence. Stage 1 and Stage 2 are not an evaluated cascaded inference system. An architectural drawing should distinguish the implemented workflows from a possible future operational cascade.

## 5. Stage 1 — Normal vs Abnormal

### 5.1 Historical development

Original recording-disjoint split: training Normal 97/98 and Fault 105/106; validation 99/107; test 100/108. Step 24 used a previously explored RMS threshold of .18, frozen before that evaluation. Step 26 used StandardScaler + Logistic Regression with mean, STD and RMS features. Both reported TN=808, FP=0, FN=0, TP=203 on the same 1011 overlapping test windows from two recordings. These are historical window-level results, not independent replicate test sets. Step 26 reused the exposed Step 24 test IDs.

### 5.2 Final frozen detector

The final Stage 1 detector is different from both historical models. It harmonizes input to 12000 Hz, uses 1200-sample (100 ms) windows and 600-sample (50 ms) steps, and calibrates from Normal 97 and 98 only. A window is anomalous when RMS strictly exceeds the Normal P99 threshold .07467624803042527. A recording is Abnormal if its anomalous-window fraction is strictly greater than .05.

| Frozen detector evidence | Observed result |
|---|---|
| Fault recordings identified (descriptive) | 45/45 |
| Previously evaluated Normal recording alarms | 0/2 |
| Demo Normal 100 | 0/201 anomalous windows |
| Demo Fault 108 | 203/203 anomalous windows |
| Stage 1 frozen software suite | 331 passed |

No aggregate independent accuracy or field false-alarm rate is established. Four Normal recordings exist, two used for calibration. Do not add calibration records to an independent test denominator.

### 5.3 Robustness investigation

The historical project status records a narrow observed window RMS gap (.000032355) across the selected recordings; harmonizing Normal sample rates reduced RMS by 2.71–12.08%. Acquisition/preprocessing differences affect interpretation of the separation. A low-pass diagnostic experiment changed separation and detection margins; the original detector was preserved.

Under simulated uniform attenuation:

| Amplitude multiplier | Frozen RMS detected | Exploratory RMS OR crest factor |
|---|---:|---:|
| 1.00 | 45/45 | 45/45 |
| .75 | 45/45 | 45/45 |
| .50 | 41/45 | 42/45 |
| .25 | 32/45 | 39/45 |

The OR rule introduced a Normal alarm (100). Both evaluated Normal recordings alarmed at a simulated scale of 1.50, whereas neither alarmed at scales 1.00–1.20. A calibration recording (97) had a particularly small margin: amplitude increase slightly above .2744% triggered the recording rule in the simulation. Fixed affine standardization with consistently transformed threshold produced equivalent RMS decisions; it is not an improvement by itself.

Sequential-alarm studies investigated K-consecutive anomalous windows and synthetic transients. Longer persistence may suppress short runs while delaying or missing events. The observation-start experiments are not measured fault-onset latency; real onset timestamps are absent. No candidate rule was adopted as a validated replacement.

Sources: [Stage 1 README at freeze](https://github.com/JMA6868/industrial-health-ml/blob/df392c6d1993eb40a198e8c0944f2ee66d579cd3/README.md), [demo guide](STAGE1_DEMO_GUIDE.md), [evaluation readiness](step27_x_evaluation_readiness_assessment.md), [claim-to-evidence matrix](step27_x_claim_to_evidence_matrix.md), [historical project status](https://github.com/JMA6868/industrial-health-ml/blob/df392c6d1993eb40a198e8c0944f2ee66d579cd3/PROJECT_STATUS.md). The 326-test counts in earlier readiness documents are historical; the frozen Stage 1 demo/README records 331.

## 6. Stage 2 — Fault diagnosis

### 6.1 Evaluation design

45 fault recordings, 13/13/19 across inner/ball/outer classes, 15 condition-group proxies. One prediction per recording per model/configuration/strategy. Leave-one-load-out (four folds) tests held-out load; condition-group three-fold evaluation holds out entire proxy groups, with validation sizes 18/14/13. The latter is more conservative for unseen condition research but does not establish unseen physical-bearing generalization. No label or provenance metadata enters the predictor matrix.

### 6.2 Statistical baseline and physical feature engineering

T5 aggregates RMS median, population STD median, excess kurtosis median, crest factor median and RMS IQR across recording windows; T4 excludes STD. SKF reference orders BPFI 5.4152, BPFO 3.5848, BSF 2.35675, FTF .39828 and 2BSF 4.7135 guide spectral band definitions. NTN geometry is unknown. Mixed RPM uses 37 file-reported speeds plus eight nominal fallbacks; all-nominal is the sensitivity policy.

Raw PSD and Hilbert-envelope PSDs (1–3 and 3–5 kHz carrier bands) use a fixed Welch 0.5 Hz grid. Relative spectral power is computed within a fixed .5–500 Hz denominator and a target band with half-width max(1 Hz, 2% center). Additional sidebands and broad order bins capture complementary information. 135 PSDs and 73 predictors per recording per policy were archived. No full-73-feature model was fitted.

| Feature set | Dimensions | Purpose |
|---|---:|---|
| T5 / T4 | 5 / 4 | Statistical reference and redundancy |
| R12 | 12 | Raw reference-band power |
| E_low12 / E_high12 | 12 each | Matched-dimension envelope comparisons |
| E24 | 24 | Primary combined envelope set |
| E32 | 32 | E24 plus eight sidebands |
| O24 | 24 | Broad common order spectrum |
| R36 | 36 | Raw plus envelope |
| T28 | 28 | T4 plus E24 |

Fixed LR with fold-local StandardScaler and fixed RF reused the original S2.4 model settings. 18 feature-policy configurations x two models x seven folds = 252 fits. 3240 OOF predictions, 252 fold metrics and 72 pooled metrics. No tuning or automatic feature selection. T5 replay matched 180/180 historical prediction labels before proceeding. S2.5.3 documented independent spectral feature recomputation (6120/6120), S2.5.5 documented prediction-level metric recalculation (324/324 metric records); neither is a new physical validation or independent refit.

### 6.3 Key results

Pooled accuracy and macro-F1 for condition-group evaluation, mixed policy:

| Model | T5 accuracy / F1 | E24 accuracy / F1 | E32 accuracy / F1 |
|---|---|---|---|
| LR | 51.11% / .5320 | 64.44% / .5852 | 75.56% / .7294 |
| RF | 37.78% / .4149 | 77.78% / .7517 | 82.22% / .8024 |

Primary RF improvement: +40 percentage points and +.336748 macro-F1. E32 is the best observed configuration, not independently selected and validated. For RF, outer-race recall increases from 6/19 to 18/19, ball recall from 7/13 to 8/13 (E24) or 10/13 (E32), inner recall from 4/13 to 9/13.

At equal dimension, both envelope channels improve on raw spectral features under group evaluation for both models, but the preferred carrier band differs by model. T4 does not outperform T5 overall. Added sidebands improve E32 mixed relative to E24, but are not uniquely ball-specific. Higher dimensionality and feature combinations are not uniformly beneficial.

### 6.4 Limits and failure analysis

R12 mixed LR achieves 43/45 under load evaluation versus 22/45 under group evaluation. This illustrates evaluation-design sensitivity. E32/R36 have rank limitations in group training folds (27/31/32 training records). No causal overfitting claim follows solely from score differences.

For both models, NTN accuracy remains 4/8 for T5, E24 and E32 under mixed group evaluation: T5 correctly labels NTN inner and misses NTN ball; E24/E32 label all eight as ball. SKF RF improves from 13/37 to 31/37 or 33/37. The difference cannot be assigned uniquely to manufacturer. E32 RF retains eight errors: 197, 223–225, 3001–3004.

39/1440 paired predictions change between RPM policies. Identical NTN feature inputs can lead to changed predictions because training data differ. Geometry-independent order bins are not speed-independent. Relative PSD normalization is mathematically invariant to common multiplicative gain, but no controlled acquisition-robustness model experiment isolates this effect.

Sources: [original baseline](stage2_s2_4_final_research_report.md), [RPM audit](stage2_s2_5_1_final_rpm_evidence_review.md), [spectral audit](stage2_s2_5_2_final_spectral_evidence_review.md), [feature design](stage2_s2_5_3_feature_design_preregistration.md), [feature QC](stage2_s2_5_3_final_feature_quality_audit.md), [ablation protocol](stage2_s2_5_4_ablation_protocol.md), [all model comparisons](stage2_s2_5_5_comparative_model_evaluation.md), [Stage 2 final review](stage2_s2_5_6_final_research_report.md).

## 7. Engineering verification and reproducibility

| Milestone | Frozen commit | Evidence |
|---|---|---|
| Stage 1 v1.0 | df392c6 | 331 tests; detector/demo and qualified claims |
| S2.4 baseline | 97b4c3b | original prediction archive |
| S2.5.1 RPM | 715b91d | speed and geometry provenance |
| S2.5.2 spectra | 5ce3b9b | 135 PSDs; frozen member hashes |
| S2.5.3 design/QC | 835ac8b / 37f9433 | fixed feature sets and two matrices |
| S2.5.4 implementation | 6bec197 | 252 fits; 180-label replay gate |
| S2.5.5 comparison | ca891ab | full metric and error audit |
| Stage 2 freeze | 6aec86b | user-reported 398 passing tests |

Final Stage 2 model environment: NumPy 2.5.4, SciPy 1.18.1, sklearn 1.9.1; zero captured model warnings. Passing tests establish specified software behavior, not field reliability. Stage 2 test count is user-reported; this consolidation does not rerun tests, recompute models or independently re-audit earlier archives.

The Stage 1 demo and setup are documented in its frozen README. The Stage 2 protocol documents exact input/output directories, archived hashes and command sequence. Retain the three original evidence directories (S2.5.2/3/4) and their external ZIP backups. Private evidence is excluded from Git, and a clean Git status does not establish its presence. Git source and reports alone are not a complete evidence archive. Preserve original frozen references; no merge or tag is created by this report.

## 8. Claim-to-evidence guide for portfolio materials

| Supported statement | Required qualification |
|---|---|
| Built a reproducible CWRU vibration research workflow | Research software, not deployed monitoring |
| Frozen Stage 1 detected 45/45 evaluated faults, 0/2 Normal alarms | Previously evaluated recordings, limited Normal sample |
| Historical window-level perfect metrics | Two reused recording IDs; overlapping windows; not current independent performance |
| RF primary macro-F1 .4149 to .7517 | Fixed condition-group protocol, mixed E24 vs T5, reused CWRU data |
| E32 RF 82.22% accuracy | Best observed exploratory configuration, 37/45; not a new holdout |
| 252 fits and 3240 OOF predictions | Repeated evaluations of 45 recordings, not 3240 independent assets |
| 398 passing automated tests | User-run final suite, software verification |
| Robustness investigation | Simulated attenuation and persistence; not field false alarms or fault-onset latency |

Do not claim 100% real-world accuracy, manufacturer-independent transfer, predictive remaining life, calibrated confidence, proven causal mechanisms, industrial deployment readiness, or end-to-end detection-to-diagnosis accuracy.

## 9. Lessons learned

1. **Data provenance before modeling (LL01).** Early format/loader checks were insufficient. Later investigation exposed acquisition, geometry, defect depth and manufacturer confounds. Future projects must audit rig, sensor calibration/placement, acquisition gain and units, sampling, labeling, fault creation, speed and independent asset identity before feature or split design. The Middle-Level presentation must include this lesson with the initial approach, oversight, discovery, impact and improved process.
2. **Evaluation design before model optimization.** Split by the unit of intended generalization, not correlated windows. Distinguish historical holdouts, descriptive evaluation and independent validation.
3. **Physics-informed representation before model complexity.** Fixed classical models can improve through feature engineering. Matched-dimensional contrasts strengthen interpretation without proving a single causal mechanism.
4. **Correlation is not predictive redundancy.** Validate removal through controlled, predeclared comparisons.
5. **Numerical robustness is not predictive robustness.** Evaluate the entire pipeline under acquisition and RPM assumptions; keep synthetic and measured evidence separate.
6. **Respect sample size and dimensionality.** Full-matrix diversity does not remove training-fold rank constraints or overfitting risk.
7. **Evidence persistence and traceability.** Preserve input/output hashes, versions, raw predictions, test evidence and external backups; transient /tmp is not durable.
8. **Negative results are research results.** Preserve regressions, hard cases and failed hypotheses; distinguish predeclared primary evidence from retrospective best performance.

## 10. Project completion and portfolio handoff

Research development is complete within the defined scope. No new experiments or model changes are proposed for this consolidation. Future independent research would require new, well-characterized physical bearings, richer Normal coverage, calibrated acquisition, genuinely untouched data and operational evaluation, subject to a separate approved scope.

This report is the shared factual basis for P2 architecture/research workflow diagrams, P3 GitHub README and navigation, P4 three presentation versions (High-Level for managers, Middle-Level for technical interviewers, Detailed Technical for reviewers), and P5 resume/interview materials. Preserve the existing [presentation plan](INDUSTRIALSENSE_PRESENTATION_PLAN.md), especially mandatory Middle-Level LL01. Visuals and claims must be traced to the frozen sources rather than invented or conflated. The consolidation report is written in English for a professional technical audience; the frozen source documents and their qualifications remain authoritative.

This P1 documentation commit on the existing research branch is not a new research freeze, model release or merge to main.
