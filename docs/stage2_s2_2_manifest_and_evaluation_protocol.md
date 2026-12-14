# Stage 2 — S2.2 Manifest and Leakage-Aware Evaluation Protocol

**Status:** Manifest source and 49-record snapshot committed; tests and local MAT verification not yet executed.
**Frozen Stage 1:** Release v1.0 at df392c6d1993eb40a198e8c0944f2ee66d579cd3 (unchanged).

## Artifacts and provenance

- `src/stage2_cwru_manifest.py`: deterministic manifest generator and optional local MAT-variable audit.
- `docs/stage2_s2_2_cwru_manifest.csv`: versioned metadata snapshot assembled from the existing metadata modules.
- `tests/test_stage2_cwru_manifest.py`: metadata consistency, special MAT keys, local audit and non-overwrite tests.
- Prior review: `docs/stage2_s2_1_cwru_fault_taxonomy_provenance_audit.md`.

The inventory contains 4 Normal recordings plus 45 previously examined Fault recordings:
Inner Race 13; Ball 13; Outer Race 19. The class distribution counts recordings, not independent bearing units.

Each row records source collection and URL, original condition, proposed Stage 2 class,
diameter, depth, manufacturer, outer-race orientation, motor load, approximate RPM,
sampling rate, metadata origin, expected MAT variable, data-exposure history, and nullable
bearing and defect-instance IDs. Unknown identities remain null rather than fabricated.
The condition-and-diameter group is a **proxy**, not a verified fault-instance identifier.

## Commands (run from repository root on the Stage 2 branch)

```bash
python -m src.stage2_cwru_manifest
python -m pytest tests/test_stage2_cwru_manifest.py -q
python -m pytest -q
python -m src.stage2_cwru_manifest --check-files
python -m src.stage2_cwru_manifest --output /tmp/stage2_manifest_check.csv
```

The default command reads project metadata only. The --check-files command checks all 49
local MAT file paths and their Drive-End signal variable names with scipy.io.whosmat.
The script knows the unusual internal signal numbers in 3001–3008 and the proper X099 key.
It does not validate physical bearing identity, sensor gain, fault authenticity, or
independence. --output requires a nonexistent destination and never silently overwrites.
Compare the generated CSV with the tracked snapshot before approving an experiment.

## Stage 2 target

Proposed conditional diagnosis of a recording already flagged Abnormal:
inner_race, ball, or outer_race. Retain 3/6/12 o'clock outer-race orientation as metadata.
This is an **exploratory CWRU-only study**, not an independently validated classifier.
No model has been trained or evaluated as part of S2.2.

## Leakage and independence constraints

1. Never random-split overlapping windows; enforce recording-ID isolation at minimum.
2. Four motor loads may correspond to one physical fault instance; recording IDs alone
   do not prove cross-bearing independence. Bearing_id and defect_instance_id are unknown.
3. Test a conservative condition+diameter group-holdout sensitivity analysis when class
   support permits; this is a proxy grouping and cannot guarantee bearing independence.
4. The 0.014-inch local subset is sparse; 0.028-inch faults lack Outer Race and differ
   in manufacturer/depth; outer-race orientation and motor load coverage are uneven.
5. Stage 1 used or examined all local recordings. No newly untouched Stage 2 final holdout
   can be created by re-splitting them. Report exploratory cross-recording performance only.
6. Publish an immutable split manifest before training. Require all target classes to
   appear in the training portion. Record validation roles and class supports explicitly.
7. Fit transformations, scaling, feature selection and model tuning only on training
   partitions. Do not tune on an evaluation fold then call it untouched.

## Future reporting requirements

Report recording-level confusion matrix and macro-F1, class-specific support/precision/
recall, and supported breakdowns by load, diameter, manufacturer, and outer-race location.
Window-level scores must not be treated as independent physical experiments.
Separate Stage 1 alarm performance from Stage 2 conditional fault typing.
Do not claim industrial generalization without externally defensible identity evidence.

## S2.2 completion gates

- [x] Metadata-only generator and CSV snapshot.
- [x] Tests authored for class counts, provenance and expected MAT keys.
- [ ] New tests and full regression suite executed in Codespaces.
- [ ] Local .mat presence / expected variable audit executed in Codespaces.
- [ ] Tracked CSV compared to regenerated CSV.
- [ ] Exploratory split policy and supported folds approved before Stage 2 model training.

## Official sources

- https://engineering.case.edu/bearingdatacenter/12k-drive-end-bearing-fault-data
- https://engineering.case.edu/bearingdatacenter/fault-specifications
- https://engineering.case.edu/bearingdatacenter/normal-baseline-data
- https://engineering.case.edu/bearingdatacenter/apparatus-and-procedures
