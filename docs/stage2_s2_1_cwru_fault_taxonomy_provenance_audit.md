# Stage 2 — S2.1 CWRU Fault Taxonomy, Experimental Conditions, and Independence Audit

**Status:** Initial source-and-repository audit completed; experimental design not yet approved.  
**Scope:** CWRU only, existing 12 kHz Drive-End (DE) fault subset and Normal baseline; no new model training or data processing.  
**Stage 1 reference:** `v1.0` → `df392c6d1993eb40a198e8c0944f2ee66d579cd3` (unchanged).

## 1. Research question and label boundary

Stage 1 answers **Normal vs Abnormal** using a frozen, harmonized RMS baseline. Stage 2 would **conditionally classify a recording already flagged Abnormal** into the supported seeded-fault categories:

- `inner_race` → Inner Race (IR)
- `ball` → Rolling Element / Ball (B)
- `outer_race_6`, `outer_race_3`, `outer_race_12` → Outer Race (OR), with the orientation retained as metadata.

**Proposed initial Stage 2 target:** three classes (IR / B / OR). This is a proposed task definition, **not a trained or validated classifier**. Outer-race orientation must not be discarded from provenance even if pooled into one target label. No evidence yet supports reliable identification of previously unknown fault types.

## 2. Official CWRU experiment and acquisition provenance

Official Case Western Reserve University Bearing Data Center materials state:

- Test stand: 2 HP motor, torque transducer/encoder, dynamometer.
- Artificial single-point faults seeded by electro-discharge machining (EDM); they do not represent naturally progressing industrial failures.
- Drive-End and Fan-End accelerometers attached to motor housings with magnetic mounts; recordings are MATLAB `.mat` files.
- Published DE fault data are available in 12 kHz and 48 kHz collections; sampling rate and source collection must be retained for each record.
- Motor loads are 0 / 1 / 2 / 3 HP, with approximate listed speeds 1797 / 1772 / 1750 / 1730 RPM.
- 12 kHz DE table distinguishes outer-race fault orientations at 6 / 3 / 12 o'clock relative to the load-zone reference, and explicitly marks missing combinations with `*`.

**Manufacturer, diameter, and defect-depth confounding:** official DE fault specifications list SKF for 0.007 / 0.014 / 0.021-inch faults (0.011-inch depth), but NTN for 0.028-inch IR (0.050-inch depth) and Ball (0.150-inch depth). The separate 0.040-inch outer-race NTN specification is **not** an available group in the official 12 kHz DE table. Thus, a diameter comparison involving 0.028 inch cannot isolate diameter from manufacturer and depth.

**Official sources:**
- https://engineering.case.edu/bearingdatacenter/apparatus-and-procedures
- https://engineering.case.edu/bearingdatacenter/fault-specifications
- https://engineering.case.edu/bearingdatacenter/12k-drive-end-bearing-fault-data
- https://engineering.case.edu/bearingdatacenter/normal-baseline-data
- https://engineering.case.edu/bearingdatacenter/download-data-file

## 3. Existing repository inventory (metadata- and report-derived)

The existing project identifies **49 local recordings: 4 Normal + 45 Fault**. This is derived from repository inventory/results, not a fresh filesystem or MAT-content audit in this step.

| Project condition | Recording coverage | Number |
|---|---|---:|
| Normal | 97, 98, 99, 100 | 4 |
| Inner Race | 105–108; 169; 209–212; 3001–3004 | 13 |
| Ball | 118–121; 185; 222–225; 3005–3008 | 13 |
| Outer Race @6 | 130–133; 197; 234–237 | 9 |
| Outer Race @3 | 144; 246–249 | 5 |
| Outer Race @12 | 156; 258–261 | 5 |
| **Total Fault** | | **45** |

**Proposed Stage 2 labels over available fault recordings:** Inner Race **13**, Ball **13**, Outer Race **19**. Counts represent **recordings, not distinct bearing units**, and do not indicate a balanced physical-experiment design.

| Fault diameter (in) | Local Fault recordings | Important coverage note |
|---|---:|---|
| 0.007 | 14 | Several classes have four loads, while OR@3 and OR@12 appear only at 0 HP in the local inventory. |
| 0.014 | 3 | Only IR, Ball, OR@6 at 0 HP are represented locally. This is a selected local subset, not proof that official 1–3 HP data do not exist. |
| 0.021 | 20 | IR, Ball, OR@6, OR@3 and OR@12 at four loads. |
| 0.028 | 8 | Only IR and Ball at four loads; NTN bearing/depth differs from smaller faults. |
| **Total** | **45** | |

Sources in repository:
- `src/cwru_metadata.py`
- `src/cwru_expansion_metadata.py`
- `src/cwru_additional_fault_metadata.py`
- `src/stage1_fault_attenuation_stress.py` (`FAULT_IDS`)
- `docs/step27_expanded_stage1_results.md`
- `docs/step27_additional_fault_results.md`

## 4. Independence and leakage audit

1. **Recording identity ≠ physical-bearing identity.** Project metadata explicitly leave `bearing_id` and `defect_instance_id` unknown; different motor-load recordings may share the same seeded fault and bearing. Do not infer independence from unique MAT file numbers.
2. **All 49 local records have been examined** during Stage 1 development and robustness research. Therefore no local file constitutes a newly untouched Stage 2 final holdout for model selection or reported generalization. Historical Stage 1 holdout claims remain tied to their original protocols.
3. **Window overlap is not sample independence.** With 1200-sample windows and 600-sample steps, adjacent windows share 50% of their samples. Random window-level train/test splits would leak recording-specific signatures.
4. **Class and condition confounding:** diameter, outer-race angular location, bearing manufacturer, defect depth, motor load/RPM, and capture conditions have unequal representation.
5. **Acquisition differences:** Stage 1 mixes 48 kHz Normal baseline harmonized to 12 kHz with 12 kHz DE faults. For a fault-only Stage 2 classifier, all selected fault records are documented as 12 kHz DE, but gain, sensor calibration and experimental identity still require caution.
6. **Previously exposed data:** Repeated model and hyperparameter trials on these recordings can estimate exploratory within-dataset behavior only. A post-hoc recording split is not a virgin independent test.
7. **Physical-validation gap:** Official pages do not establish unique bearing/defect-instance identifiers for every local MAT file. Treat independent-bearing generalization as **unverified**.

## 5. Decision and recommended Stage 2 protocol (not yet implemented)

**Decision: proceed only as an explicitly exploratory three-class CWRU fault-diagnosis study**, with the frozen Stage 1 v1.0 kept intact.

Before training:
- Generate a machine-readable manifest with **recording ID, official source URL/group, class, diameter, depth, manufacturer, outer-race orientation, load, approximate RPM, sample rate, data exposure, bearing/defect-instance ID (null when unknown)**.
- Cross-check local MAT filenames and available variables against the manifest; fail on missing, unexpected, or conflicting records.
- Group correlated windows by **recording** at minimum; define a conservative **fault-family / defect-condition group** sensitivity check and explicitly state that these groups are proxies, not verified physical identities.
- Predeclare train/validation partitions and fixed model-selection rules. Do not report a new untouched final test from the 49 already examined recordings.
- Start with a simple traditional feature-based model (e.g., RMS, variance, kurtosis, spectral/envelope features as appropriate); only then compare more complex models. Compute features/smoothing on training partitions only where fitting is required.
- Report **per-recording** class confusion and support, plus per-load, diameter, manufacturer, and orientation breakdowns where sample counts permit; report absent cells rather than filling them.
- Evaluate Stage 2's fault-class diagnosis separately from any two-stage Normal/Abnormal pipeline. Do not claim end-to-end field performance without an independent evaluation.
- If credible bearing-independent accuracy is the goal, require traceable, independently sourced CWRU physical experiments with identity evidence; otherwise label the results exploratory.

**Guardrails:** no Paderborn or NASA IMS; no unverified new physical data; no model tuning on the frozen Stage 1 release; no accuracy claims before Stage 2 code and evaluation exist.

## 6. Audit gaps / next engineering task

- Programmatically generate the 49-row manifest from existing metadata, preserving original mappings and adding explicit nullable provenance fields; **do not fabricate missing values**.
- Compare that manifest with actual local `.mat` files and the official 12 kHz fault table.
- Document any discovered label or ID mismatch before writing Stage 2 training/split code.
- Specify the limited claims supported by future exploratory cross-recording and held-condition validation.

**This document is an initial evidence audit and experimental-design recommendation, not an independently verified Stage 2 dataset or model result.**
