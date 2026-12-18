# IndustrialSense AI

**Industrial AI · Vibration Signal Processing · Machine Learning · Reliability Engineering**

IndustrialSense AI is a Python research and engineering portfolio project for bearing health monitoring using the public Case Western Reserve University (CWRU) vibration dataset. It investigates how signal processing, physical knowledge and careful evaluation can support equipment-health decisions.

- **Stage 1 — Anomaly detection:** frozen, healthy-calibrated RMS detector for Normal vs Abnormal recording classification.
- **Stage 2 — Fault diagnosis:** exploratory classification of inner-race, ball and outer-race faults using physics-informed features and fixed classical ML models.

Both stages are complete within the defined CWRU-only research scope. This is research software, not a deployed or independently field-validated predictive-maintenance system.

[Final project report](docs/INDUSTRIALSENSE_FINAL_PROJECT_REPORT.md) · [Quick start](#quick-start) · [Technical diagrams](docs/diagrams/README.md) · [Full Stage 2 results](docs/stage2_s2_5_5_comparative_model_evaluation.md)

## Key achievements

| Research outcome | Observed evidence |
|---|---|
| Stage 1 frozen RMS detector | 45/45 evaluated fault recordings detected; 0/2 evaluated Normal recordings alarmed |
| Stage 2 primary comparison (RF) | Macro-F1 **0.4149 → 0.7517**; accuracy 37.78% → 77.78% |
| Best observed secondary Stage 2 result | E32 RF: 37/45 correct (82.22%), macro-F1 0.8024 |
| Systematic experiment | 10 feature sets, 18 feature/RPM configurations, 252 fits, 3,240 out-of-fold predictions |
| Reproducibility and software verification | 180/180 original prediction labels replayed; 324 metric records independently recomputed; 398 automated tests passed in the final user-run suite |

Stage 1 counts are descriptive results on previously evaluated recordings. Stage 2 scores use the condition-group protocol on previously examined CWRU data; the primary comparison is mixed-RPM E24 versus T5. E32 is the best observed exploratory configuration, not a newly validated model. The 3,240 predictions are repeated evaluations of 45 recordings, not 3,240 independent assets.

## System architecture

![IndustrialSense AI architecture: shared CWRU inputs and separate anomaly detection and fault diagnosis workflows](docs/diagrams/D01_overall_architecture.svg)

The two workflows share input validation, recording identity, reproducible experiment definitions and software verification. An operational Stage 1-to-Stage 2 cascade has not been evaluated.

## Quick start

Use the research branch to access the complete Stage 1 and Stage 2 workflow. From a fresh clone:

```bash
git clone --branch stage2/data-provenance-audit https://github.com/JMA6868/industrial-health-ml.git
cd industrial-health-ml
python -m pip install -r requirements.txt
```

Obtain the CWRU drive-end MATLAB recordings from the [CWRU Bearing Data Center](https://engineering.case.edu/bearingdatacenter/download-data-file). Place files by numeric recording ID (for example, `97.mat`) in `data/raw/cwru/`. The Stage 1 demonstration requires Normal calibration files 97 and 98 in addition to the requested recording; the demo does not download data automatically.

```bash
python demo_stage1.py --recording 100
python demo_stage1.py --recording 108
python -m pytest -q
```

Recorded demonstration output:

| Recording | Total windows | Anomalous windows | Decision |
|---|---:|---:|---|
| 100 (Normal) | 201 | 0 | NORMAL |
| 108 (Fault) | 203 | 203 | ABNORMAL |

Both recordings have been examined previously. See the [demo guide](docs/STAGE1_DEMO_GUIDE.md) and [data exposure inventory](docs/step27_x_data_exposure_inventory.md).

For Stage 2, follow the [feature design](docs/stage2_s2_5_3_feature_design_preregistration.md) and [ablation protocol](docs/stage2_s2_5_4_ablation_protocol.md). The ablation command requires the frozen S2.5.3 feature artifacts with matching hashes and a new output directory; cloning alone does not supply the private first-run evidence archives. The historical protocol records its pre-execution status; actual completed results are in the [Stage 2 final review](docs/stage2_s2_5_6_final_research_report.md).

## Stage 1 — Normal vs Abnormal

The final detector harmonizes drive-end vibration signals to 12 kHz, extracts RMS over 1,200-sample windows with a 600-sample step, and compares each window to the Normal P99 threshold calibrated from recordings 97 and 98.

- Frozen threshold: `0.07467624803042527`.
- Anomalous window: RMS strictly above the threshold.
- Abnormal recording: more than 5% anomalous windows.

The frozen detector identified 45/45 previously evaluated faults and raised no recording alarms on two previously evaluated Normal recordings. Historical RMS 0.18 and supervised LR experiments are preserved separately; they are not the final detector.

Robustness studies tested simulated amplitude shifts, crest-factor augmentation and alarm persistence. At 0.25× simulated fault amplitude, RMS detected 32/45 faults and exploratory RMS OR crest factor detected 39/45, but the latter introduced a Normal alarm. The frozen baseline was retained rather than claiming a validated replacement.

[Detector diagram](docs/diagrams/D03_stage1_anomaly_detection.svg) · [Evaluation readiness](docs/step27_x_evaluation_readiness_assessment.md)

## Stage 2 — Physics-informed fault diagnosis

Stage 2 compares conventional statistical features with normalized raw and Hilbert-envelope spectral features. SKF reference bearing orders, two RPM policies, sidebands and common order bins inform feature construction. The actual models remain fixed: Logistic Regression (LR) with fold-local scaling and Random Forest (RF).

The selected 45 fault recordings contain 13 inner-race, 13 ball and 19 outer-race records. The feature archive contains 73 predictors per recording per policy, but no full-73-feature model was fitted. Ten predefined subsets test representation, feature count and complementarity.

**Pooled condition-group results** (mixed RPM for spectral features):

| Features | LR accuracy | LR macro-F1 | RF accuracy | RF macro-F1 |
|---|---:|---:|---:|---:|
| T5 — time statistics | 51.11% | 0.5320 | 37.78% | 0.4149 |
| E24 — envelope bands (primary) | 64.44% | 0.5852 | 77.78% | 0.7517 |
| E32 — E24 + sidebands | 75.56% | 0.7294 | 82.22% | 0.8024 |

The primary RF comparison improved macro-F1 by 0.3367 and accuracy by 40 percentage points, using the same model settings and data splits. Outer-race recall improved from 6/19 to 18/19. Equal-dimensional raw/envelope ablations also support the usefulness of the envelope representation.

Important negative results: removing highly correlated STD did not improve overall group scores; adding features was not universally beneficial; NTN accuracy remained 4/8 for T5, E24 and E32 despite a change in which fault classes were correctly predicted.

[Feature workflow](docs/diagrams/D04_stage2_physics_features.svg) · [All 72 pooled results and error analysis](docs/stage2_s2_5_5_comparative_model_evaluation.md)

## Research methodology

- **Provenance first:** audit manufacturer, defect geometry, sensor/acquisition metadata, sampling rate and speed; explicitly retain unknowns.
- **Leakage-aware evaluation:** recording-level splits and two fixed protocols (four leave-one-load-out folds and three condition-group folds); fit LR scaling only on training folds.
- **Controlled ablations:** keep the same LR/RF settings, predefine feature subsets and report all configurations, not only the best score.
- **Sensitivity analysis:** distinguish simulated amplitude changes, RPM-dependent feature changes and model-level prediction changes.
- **Failure analysis:** retain per-class recall, confusion matrices, paired errors and manufacturer/condition subgroup results.

For example, raw spectral LR achieved 43/45 correct under cross-load evaluation but only 22/45 under condition-group evaluation. The choice of evaluation protocol materially changes the interpretation.

[Provenance audit](docs/step27_official_acquisition_metadata_audit.md) · [Evaluation framework](docs/diagrams/D05_model_evaluation.svg)

## Software engineering and reproducibility

Python · NumPy · SciPy · scikit-learn · Matplotlib · pytest · Git · GitHub Codespaces

The project includes modular signal-loading and feature-extraction code, deterministic split construction, frozen model settings, automated regression tests, SHA-256 evidence guards, baseline replay, prediction-level metric verification and traceable research documentation.

Stage 1 v1.0 records 331 passing tests; the final Stage 2 suite records 398 passed. Test counts describe software verification, not generalization. The final model run used NumPy 2.5.4, SciPy 1.18.1 and scikit-learn 1.9.1.

Original research references remain unchanged:

| Milestone | Frozen reference |
|---|---|
| Stage 1 v1.0 | [df392c6](https://github.com/JMA6868/industrial-health-ml/tree/df392c6d1993eb40a198e8c0944f2ee66d579cd3) |
| Stage 2 research freeze | [6aec86b](https://github.com/JMA6868/industrial-health-ml/tree/6aec86ba91bc29f71bd16a8a60525654ec30ab34) |
| Consolidated final report | [ea88da1](https://github.com/JMA6868/industrial-health-ml/tree/ea88da17065e85bc3ac71e2ae6bf617b07617e23) |

Raw data and private first-run evidence archives are maintained separately from Git. The committed reports document their configuration, counts and hashes. See [evidence and reproducibility diagram](docs/diagrams/D06_evidence_reproducibility.svg).

## Research limitations

- The selected inventory contains only four Normal and 45 fault recordings; no untouched local holdout remains.
- Recording IDs and condition-group proxies do not prove independent physical bearings. Overlapping windows are correlated.
- Normal and fault acquisition conditions differ; resampling does not establish gain or calibration equivalence.
- Manufacturer, defect diameter/depth and class coverage are confounded. NTN geometry remains unverified.
- No independent field validation, calibrated confidence, measured fault-onset latency, remaining-useful-life prediction or end-to-end cascade accuracy has been established.

The principal conclusion is that physics-informed envelope features improve exploratory CWRU fault diagnosis under the defined condition-group protocol. The study does not establish performance on new industrial assets.

## Documentation

| Resource | What to read |
|---|---|
| Project overview | [Comprehensive final report](docs/INDUSTRIALSENSE_FINAL_PROJECT_REPORT.md) |
| Stage 1 | [Demo guide](docs/STAGE1_DEMO_GUIDE.md) · [Evaluation readiness](docs/step27_x_evaluation_readiness_assessment.md) |
| Stage 2 | [Final research review](docs/stage2_s2_5_6_final_research_report.md) · [Complete comparative evaluation](docs/stage2_s2_5_5_comparative_model_evaluation.md) |
| Experimental design | [Feature preregistration](docs/stage2_s2_5_3_feature_design_preregistration.md) · [Ablation protocol](docs/stage2_s2_5_4_ablation_protocol.md) |
| Visual assets | [Six editable technical diagrams](docs/diagrams/README.md) |
| Scientific interpretation | [Data exposure inventory](docs/step27_x_data_exposure_inventory.md) · [Stage 1 claim-to-evidence matrix](docs/step27_x_claim_to_evidence_matrix.md) |

**Research complete within the defined scope.** The project prioritizes engineering understanding, transparent evidence and qualified claims over inflated accuracy.
