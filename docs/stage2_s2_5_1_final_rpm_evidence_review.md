# Stage 2 — S2.5.1 Final RPM Evidence Review and Qualified Freeze

**Date:** 2026-12-17  
**Status:** Documentary geometry and local RPM inventory reviewed; S2.5.1 frozen with explicitly unresolved NTN geometry and RPM. This is not a certification of measured speed or geometry for every recording.  
**Prior frozen S2.4:** `97b4c3b7ec58549fb70d8b16a3dc4ae8609c9d01`  
**Audit procedure and source references:** [initial S2.5.1 provenance audit](stage2_s2_5_1_geometry_rpm_provenance_audit.md), original commit `24c9b063f3dad1fdfb2db10d80601fa1a0a499d5`.  
**Observed evidence:** [45-record RPM inventory](evidence/stage2_s2_5_1_rpm_inventory.csv), archived from user-executed Codespaces terminal output at 24c9b06, commit `0173a8ff3ac5c9916cb226918fdd660a5116a59b`. Original MAT files were not accessed by the connector. The initial audit remains unchanged as the historical procedure.

## 1. Inventory integrity

All 45 expected recording IDs are present once, and all 45 expected DE variable names are present. All 37 SKF files contain exactly one matching RPM-named scalar variable with a finite positive value, with matching prefix and the recorded status file_reported_scalar. All eight NTN files (3001–3008) have the expected special DE keys (X056–X059 and X048–X051) but no RPM-named variable, status missing_rpm. No invalid, ambiguous, unmatched, unreadable or missing-DE status was reported. This does not establish that the files contain no other possible speed-related information or tachometer channel, nor that every file-reported scalar is independently calibrated. No raw MAT hash or tachometer trace was captured.

| Manufacturer | Records | DE present | File-reported RPM | Missing RPM |
|---|---:|---:|---:|---:|
| SKF | 37 | 37 | 37 | 0 |
| NTN | 8 | 8 | 0 | 8 |
| Total | 45 | 45 | 37 | 8 |

The evidence CSV retains missing file_rpm and delta_rpm as empty cells. Missing values are not zero. The source table's approximate values are retained separately, including for NTN.

## 2. File-reported versus nominal speed

Delta = file_rpm - approx_rpm. Compute only on the 37 observed SKF values, not on nominal substitutions.

| Load HP | Nominal RPM | n | Observed range | Delta range | Mean signed delta | Mean absolute delta |
|---:|---:|---:|---|---|---:|---:|
| 0 | 1797 | 13 | 1796–1797 | -1 to 0 | -0.6923 | 0.6923 |
| 1 | 1772 | 8 | 1771–1774 | -1 to +2 | +0.2500 | 1.0000 |
| 2 | 1750 | 8 | 1746–1754 | -4 to +4 | -0.8750 | 2.3750 |
| 3 | 1730 | 8 | 1718–1729 | -12 to -1 | -7.1250 | 7.1250 |
| All | — | 37 | 1718–1797 | -12 to +4 | -1.9189 | 2.5135 |

Seven match nominal exactly, 25 are below and five above. Largest absolute delta is -12 RPM (recording 261; SKF outer race 12:00 .021, 3 HP, X261RPM=1718). All eight 3 HP SKF files are below nominal. These are plausible scalar values relative to the load table but have not been independently validated with spectra or tachometer measurements. No confidence interval for NTN speed error follows from SKF deltas.

For a characteristic order k, using nominal instead of file-reported RPM introduces predicted-frequency displacement of k*(nominal-file_rpm)/60 Hz, assuming the order model holds. For 261, SKF BPFI order 5.4152 gives 1.08304 Hz, BPFO 3.5848 gives .71696 Hz, and 2BSF 4.7135 gives .94270 Hz. The nominal vs reported difference is 12/1730 = .6936% relative to nominal; the order axis for an ideal line is displaced by that fraction when normalized by nominal. These are reference calculations, not observed peaks. A 1200-sample window at 12 kHz has a 10 Hz DFT bin spacing; an illustrative 12000-sample window has 1 Hz spacing. Zero padding alone cannot create true resolution. S2.5.2 must select segment lengths and tolerances with actual signal duration and speed uncertainty in mind.

## 3. Geometry conclusion and missingness

The prior documentary audit established SKF 6205-2RS JEM published geometry and reference characteristic orders (BPFI 5.4152, BPFO 3.5848, BSF 2.35675, twice BSF 4.7135, FTF .39828); nominal contact angle is an assumption. NTN exact internal geometry remains unverified. No transfer of SKF parameters to NTN as verified geometry is permitted. Preserve both spin and twice-spin conventions and outer-race orientation labels; the primary-source load-zone discrepancy remains unresolved as documented previously.

RPM missingness is perfectly associated with manufacturer within this selected dataset; manufacturer is itself confounded with .028-inch fault diameter, seeded depth, and class coverage (no NTN outer-race faults). In S2.4 condition-group fold 2 all eight NTN records are held out. Missingness is therefore systematic, not safely assumed missing completely at random. Neither missing RPM, manufacturer, seeded defect size/depth, recording ID nor group identity may be provided as a shortcut predictor. A scalar speed used in signal normalization is preprocessing metadata, not a direct classifier feature.

## 4. Frozen downstream RPM policy

For S2.5.2 exploratory inspection and subsequent proposed features:

1. Retain all 45 records in the primary scope and both original S2.3 splits. Do not discard the eight NTN recordings or substitute metadata silently.
2. For the preferred mixed-source reference use valid matched file-reported RPM when available (37 SKF); otherwise use the official nominal load-level RPM (8 NTN) explicitly as an approximation. Preserve raw observed RPM and nominal RPM separately, and label the chosen analysis speed and source (file_reported_scalar or nominal_load_fallback) in audit outputs only. Never present fallback as measured. Select by availability/validity, not by class or fault peaks. No evidence-based numeric error bound for NTN is currently available.
3. Include a uniform nominal-RPM sensitivity comparison for all 45 records, to test dependence on mixed source preprocessing. Keep spectra, transforms, splits and model configuration otherwise fixed when comparing. Neither source label nor missingness mask is a predictor. Any SKF-only comparison is a separate restricted-scope diagnostic, not a replacement for the primary 45-record evaluation.
4. S2.5.2 may examine independent shaft 1x and harmonics as an RPM plausibility check, using predeclared class-blind methods. Do not choose shaft speed by matching a known fault label to BPFI/BPFO/BSF. Do not automatically override a file value or nominal fallback from an uncertain spectral peak. A new speed estimator would require separate predeclared validation/sensitivity study before adoption.
5. Report frequency in Hz and dimensionless order f/(RPM/60). Scalar-RPM normalization is not tachometer-based angular resampling/order tracking. For unknown NTN geometry, use a common fixed order-spectrum representation or common candidate reference bands as exploratory features, not claimed NTN characteristic frequencies. Apply the same feature definitions to all records regardless of true class. Defer exact spectral parameters and feature design to subsequent predeclared steps. Do not select features on held-out outcomes as if independent.
6. Retain S2.4 as frozen. No raw data change, model refit, new split, external vibration dataset, or end-to-end accuracy claim is part of this audit.

## 5. Completion and handoff

- [x] Available geometry and characteristic-frequency conventions documented.
- [x] NTN geometry, physical bearing IDs and orientation interpretation uncertainties documented.
- [x] All 45 local MAT inventory rows reviewed; 37 scalar RPMs and eight missing cases archived.
- [x] Nominal deviations calculated and source-aware analysis policy documented.
- [x] Qualified audit freeze: unknowns retained, no invented measurements.

**Next: S2.5.2 FFT and Envelope Spectrum Analysis (not started).** Establish recording lengths, sampling/segment resolution, amplitude normalization, common filter candidates and spectral QC. Inspect shaft-speed plausibility and expected SKF fault orders and harmonics without assuming NTN geometry. Treat any observed signals and subsequent reused-fold results as exploratory. Do not claim reliable generalization or a new independent holdout.

The freeze reference is the commit adding this report. It is a documentation/evidence checkpoint, not a Git tag. Source code and S2.4 results are unchanged.
