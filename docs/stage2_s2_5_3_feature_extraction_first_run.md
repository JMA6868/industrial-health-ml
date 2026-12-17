# Stage 2 — S2.5.3 Feature Extraction Implementation and First-Run Instructions

**Date:** 2026-12-17  
**Status:** S2.5.3.2–4 implemented; S2.5.3.5 tests authored, full repository test execution and CLI evidence pending.  
**Frozen design:** `835ac8b25fb79bae0851c636eb430366e7b40439` ([preregistration](stage2_s2_5_3_feature_design_preregistration.md)).  
**Prior spectral freeze:** `5ce3b9b`. No feature definition, model setting, split or previous result changed.

## Implementation

- `src/stage2_physics_features.py`: deterministic recording-level extraction; fixed T5/R12/E24/S8/O24 column schema and ten allowlisted future model subsets; strict input hash, metadata, RPM, config, ID and grid checks. Reads all four S2.5.2 outputs and frozen S2.4 table. Recomputes existing 3240 reference fractions from PSD; adds fixed eight sideband and 24 common order features. No model import or fitting.
- `tests/test_stage2_physics_features.py`: data-free tests for dimensions, boundaries, sideband centers, order partition, scale invariance, invalid spectra/speeds, duplicate IDs, CSV schema, configuration, evidence hashes and refusal to overwrite.
- Time archive identity is checked using the frozen Git blob SHA-1 (Git blob header plus content); output summary also records its SHA-256. The original four spectral evidence byte hashes and RPM inventory SHA-256 are required. No automatic bypass on mismatch.

Independent numerical check on the previously uploaded original ZIP in the assistant runtime: ZIP CRC passed, four member SHA-256 values match the frozen report, all 90 recording-policy spectral vectors (68 features each) computed with an independent short NumPy calculation. 3240 original band fractions matched exactly (maximum absolute difference 0.0); new sidebands and all common order bins had support, all fractions finite/in range, common order sums <=1 within roundoff, and NTN vectors equal between policies. This check does not execute the committed CLI or verify local S2.4 time-feature archive bytes; the full tests and CLI still need to run in Codespaces. No raw-signal recalculation.

## Codespaces

```bash
cd /workspaces/industrial-health-ml
git pull --ff-only
git rev-parse --short HEAD
python -m pytest -q
```

After tests pass:

```bash
python -m src.stage2_physics_features \
  --evidence-dir /tmp/stage2_s2_5_2_first_run \
  --output-dir /tmp/stage2_s2_5_3_first_run
```

Use a fresh output directory; preserve the previous spectra. If the input is missing or fails the hash check, stop and restore the exact four files from the original evidence ZIP or report the mismatch. Do not regenerate and claim byte-identical evidence without checking. A partial directory after write failure must not be reused.

Expected files:

| Output | Contents |
|---|---|
| features_mixed.csv | 45 rows; recording_id + 73 predictors |
| features_nominal.csv | same schema and count |
| audit_metadata.csv | 45 rows, labels/provenance only, never predictors |
| feature_schema.json | column definitions, blocks, units, 10 allowed subsets |
| run_summary.json | input/output hashes, config, versions, verified counts |

Expected messages: 45 recordings x 73 predictors for each RPM policy; matched 3240/3240 frozen reference-band fractions. Check file counts and share the test result and summary. Zip the five new outputs for transfer if needed; do not commit transfer ZIP or raw data.

## Completion gates

S2.5.3.1 design frozen; S2.5.3.2–4 implementation authored; S2.5.3.5 repository tests and CLI first run pending; S2.5.3.6 feature-quality audit (ranges, zero/constant/redundant columns, distributions, RPM sensitivity, dimensionality and replay-ready time baseline) pending. Do not start ablation fitting before quality review and freeze. No independent holdout claim.
