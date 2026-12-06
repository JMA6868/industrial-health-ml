# IndustrialSense AI

**Industrial AI | Predictive Maintenance | Anomaly Detection**

IndustrialSense AI is a Python research project
for bearing-anomaly detection using vibration
signals from the Case Western Reserve University
(CWRU) bearing dataset.

The primary Stage 1 deliverable is binary
**Normal vs Abnormal** recording classification.

The project combines signal processing,
machine learning, reproducible experimentation,
and software verification.

## Quick Start

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Place CWRU Drive End `.mat` recordings in
`data/raw/cwru/`.

Run the Stage 1 demo:

```bash
python demo_stage1.py --recording 108
python demo_stage1.py --recording 100
```

Run automated tests:

```bash
python -m pytest -q
```

Latest verified test suite: **331 passed**.

See [Stage 1 Demo Guide](docs/STAGE1_DEMO_GUIDE.md)
for detailed instructions.

## Stage 1 Detection Pipeline

1. Load a CWRU Drive End vibration signal.
2. Harmonize sampling to 12 kHz.
3. Extract RMS using 1200-sample windows
   with a 600-sample step.
4. Compare RMS to the frozen Normal P99 threshold.
5. Mark a recording Abnormal when more than
   5% of its windows exceed the threshold.

Frozen RMS threshold: `0.07467624803042527`.

The demo verifies calibration consistency
without tuning the frozen detector.

## Verified Demo Results

| Recording | Windows | Anomalous | Decision |
|---|---:|---:|---|
| 100 (Normal) | 201 | 0 | NORMAL |
| 108 (Fault) | 203 | 203 | ABNORMAL |

Both recordings have been examined previously.
These outputs demonstrate functionality,
not new independent test performance.

## Engineering Components

- CWRU vibration-signal preprocessing
- Sampling-rate harmonization
- Time-domain feature extraction
- Recording-level anomaly detection
- Historical Logistic Regression ML baseline
- Simulated robustness and alarm research
- Automated regression tests
- Data provenance and evaluation-integrity audits

## Evaluation and Limitations

The local CWRU collection contains four Normal
and 45 Fault recordings.

The frozen RMS detector identified 45/45
previously evaluated Fault recordings and
raised no alarms on two previously evaluated
Normal recordings.

These are descriptive results, not estimates
from a new untouched independent holdout.

Recording-level separation does not establish
physical-bearing independence.
Normal and Fault acquisition conditions differ.
Overlapping windows are correlated observations.

Independent bearing-level and industrial
field validation remain outstanding.

## Documentation

- [Stage 1 Demo Guide](docs/STAGE1_DEMO_GUIDE.md)
- [Evaluation Readiness Assessment](docs/step27_x_evaluation_readiness_assessment.md)
- [Data Exposure Inventory](docs/step27_x_data_exposure_inventory.md)
- [Claim-to-Evidence Matrix](docs/step27_x_claim_to_evidence_matrix.md)

## Project Scope

**Stage 1: Normal vs Abnormal** is the
required project deliverable.

Fault-type classification is optional future work.

This repository is a research demonstration,
not a production-ready industrial monitoring system.
