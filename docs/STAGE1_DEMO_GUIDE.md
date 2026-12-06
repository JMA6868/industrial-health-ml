# IndustrialSense AI — Stage 1 Demo Guide

## Purpose
Research demo for CWRU Normal vs Abnormal detection.
Not independently validated for industrial deployment.

## Setup
Run commands from the repository root.
Install dependencies: `python -m pip install -r requirements.txt`
Place CWRU `.mat` files in `data/raw/cwru/`.
The demo does not download data automatically.

## Quick Start
Fault example: `python demo_stage1.py --recording 108`
Normal example: `python demo_stage1.py --recording 100`
Run tests: `python -m pytest -q`
Latest verified full suite: 331 passed.

## Frozen Detector
- Sampling rate: 12000 Hz
- Window size: 1200 samples
- Step: 600 samples
- Calibration: RMS P99 from Normal recordings 97 and 98
- Frozen RMS threshold: 0.07467624803042527
- Anomalous window: RMS strictly greater than threshold
- Abnormal recording: anomalous-window fraction > 0.05

## Verified Demo Results
| Recording | Total windows | Anomalous | Decision |
|---|---:|---:|---|
| 100 (Normal) | 201 | 0 | NORMAL |
| 108 (Fault) | 203 | 203 | ABNORMAL |

## Scientific Limitations
Both example recordings were previously examined.
Results are demonstrations, not new independent tests.
Physical-bearing generalization remains unverified.
Normal and Fault acquisition conditions differ.
Overlapping windows are correlated observations.

## Research Evidence
- `docs/step27_x_evaluation_readiness_assessment.md`
- `docs/step27_x_data_exposure_inventory.md`
- `docs/step27_x_claim_to_evidence_matrix.md`

Stage 1 Normal vs Abnormal is the required deliverable.
Fault-type classification remains optional future work.
