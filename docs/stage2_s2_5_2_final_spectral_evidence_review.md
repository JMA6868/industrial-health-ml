# Stage 2 — S2.5.2 Detailed Spectral Evidence Review and Freeze

**Date:** 2026-12-17  
**Status:** Completed and frozen as an exploratory spectral audit, not a validated classifier.  
**Implementation:** `9b46e75200190c5c96ea558b929cbb48f08d1342` ([protocol](stage2_s2_5_2_spectral_audit_protocol.md)).  
**Reference freezes:** S2.5.1 `715b91d`, S2.4 `97b4c3b`, Stage 1 `df392c6` (main and v1.0).

## 1. Execution and evidence

User reported 370 pytest tests passed in 45.55 s; first real run produced 45 recording summaries, 3240 candidate rows and 135 PSDs. The supplied s2_5_2_first_run_evidence.zip was read and its CRC check passed. All 45 IDs and hashes are unique, frequency grid is exactly 0:0.5:6000 Hz (12001 bins), PSD array shape (45,3,12001), all finite and nonnegative. Every recording has 72 distinct policy/mode/target combinations. Independently recomputed every candidate band center, half-width, maximum bin, maximum order, maximum PSD and integrated relative power; all 3240 match reported values (rtol 1e-10, atol 1e-15). All 45 shaft candidates and summary values recalculated from raw PSD match. Reconstructed archived inventory from recording metadata matches run_config inventory SHA256. NumPy 2.5.4, SciPy 1.18.1, fs 12000, segment 24000, overlap 12000, trim 1200 per end; both predeclared bands and all 12 targets match protocol.

Raw sample counts 120801–122917 (10.066750–10.243083 s; mean 10.155626 s). 38 recordings have eight Welch segments, seven have nine; 0.5 Hz bin spacing is not actual resolving power. All meet minimum length. Raw MAT SHA256 strings are unique and well formed, not independently verified against raw MAT bytes. No raw-signal-to-PSD recomputation was performed during this review. No new fit, feature selection, split change or external vibration dataset.

Source evidence SHA256 (original uploaded ZIP is retained outside GitHub; do not commit large binaries):

| File | SHA256 |
|---|---|
| s2_5_2_first_run_evidence.zip | b319003c77819a9c8752f57410b4250658fc58ee18eae33b3261be9245c607b4 |
| recordings.csv | 43a2ef3e4cf20094efdfd8e17c4ab0086264fa30b07e10713377bfd01d82b53e |
| candidates.csv | 79b42656d05c43de4ea5188de92756e4cc01a922dfdd508ab56d15781d88e8e4 |
| spectra.npz | 18441d616a0f928243826dc4af446e2976f91bbdd07aa1216012f020b9b18955 |
| run_config.json | 088379b4eee652f46cf32b7fc8fbc78cb523214a22852e816791dfc145c560f5 |
| RPM inventory | 4722d6305356eaa553e4cbfc350c1ac6cd96b32acdf7abfeff7f820cb0fa8600 |

## 2. Shaft plausibility

All 37 SKF use file scalars; all eight NTN use nominal fallback. Raw PSD candidate maximum within +/-2 Hz of nominal 1x: 30 Hz at 0 HP, 29.5 at 1 HP, 29 at 2 HP, 28.5–29 at 3 HP. SKF candidate minus file RPM: -15 to +12 RPM, mean absolute 6.1622 RPM. NTN candidates versus nominal: +3, -2, -10, -20 RPM at 0–3 HP respectively for both groups; mean absolute 8.75 RPM. This is consistent with nominal trend, not independent speed measurement. Bin spacing corresponds to 30 RPM. Shaft band fractions span about 0.000413% (121) to 0.409404% (3007) of raw 0.5–500 Hz power, illustrating weak components in some records. Do not replace the frozen RPM policy or infer precise NTN speed.

## 3. Spectral comparison

All power values below are percentages of the respective channel's 0.5–500 Hz power, mixed RPM policy. No absolute amplitude comparison across normalized channels is implied. For SKF (9 inner, 9 ball, 19 outer):

| True class | Reference | Raw median | Envelope 1–3 kHz | Envelope 3–5 kHz |
|---|---|---:|---:|---:|
| Inner | BPFI | 8.8217 | 31.5186 | 21.6524 |
| Inner | 2BPFI | 2.3224 | 6.9744 | 5.1579 |
| Outer | BPFO | .0795 | 16.9351 | 20.4912 |
| Outer | 2BPFO | .5927 | 3.4014 | 5.1589 |
| Ball | BSF | .0005 | .5923 | 1.2286 |
| Ball | 2BSF | .0233 | 1.1976 | 1.2190 |
| Ball | 4BSF | .2830 | 1.3260 | .5708 |

The ratio of outer BPFO medians (high envelope vs raw) is about 258, not a gain in absolute energy or a classifier accuracy. Median absolute deviation of candidate max-bin order from target for SKF inner BPFI is .00902 in both envelope bands; outer BPFO .00651 in both; ball 2BSF .05767 and .07770. The search window forces proximity, so these deviations alone are not evidence of a real line. Harmonic power and spectrum shape add corroboration, but no peak-prominence threshold or calibrated detection test was predeclared.

SKF inner BPFI minus/plus 1x median powers: raw .0270/2.1082%, low envelope 1.5151/3.9277%, high envelope 2.0549/1.7454%. These are candidate sidebands, not proof of modulation; overlapping bands may share power. For SKF ball, raw BPFI median 18.6154% exceeds inner raw BPFI median. Raw BPFI is largest among BPFI, BPFO, BSF and 2BSF in every one of 45 recordings, so a naive strongest raw reference is not a diagnostic rule.

## 4. Every condition group: reference band median percentages

The table gives four candidate bands in fixed order BPFI/BPFO/BSF/2BSF, each evaluated without label-dependent processing. All values are rounded to 3 decimals. NTN reference locations are unverified SKF candidates, not validated NTN fault orders.

| Group (diameter inches) | n | Raw | Envelope 1–3 kHz | Envelope 3–5 kHz |
|---|---:|---|---|---|
| Inner .007 | 4 | 19.326/.022/.000/.057 | 54.692/.044/.274/.095 | 38.837/.115/.630/.386 |
| Inner .014 | 1 | 9.398/.015/.000/.003 | 9.605/.059/.201/.036 | 15.486/.776/.274/.186 |
| Inner .021 | 4 | 3.178/.003/.002/.014 | 30.317/.192/4.150/.088 | 17.504/.178/4.541/.140 |
| Inner .028 (NTN) | 4 | 5.206/.067/.000/.008 | 1.524/.706/.399/1.165 | 3.189/1.283/.979/1.082 |
| Ball .007 | 4 | 18.184/.025/.001/.023 | 1.184/4.104/.636/1.053 | 3.817/3.025/1.300/1.190 |
| Ball .014 | 1 | 5.864/.014/.000/.023 | .973/1.190/.550/3.095 | .754/1.278/.712/2.270 |
| Ball .021 | 4 | 18.878/.028/.000/.021 | 2.766/1.459/.846/2.858 | 4.424/1.229/1.332/2.746 |
| Ball .028 (NTN) | 4 | 7.123/.586/.331/1.176 | .870/2.189/1.279/6.577 | .886/3.092/1.255/5.186 |
| Outer 3 .007 | 1 | 19.994/.373/.000/.008 | .100/27.265/.067/.071 | .053/46.832/.126/.104 |
| Outer 3 .021 | 4 | .494/.006/.000/.002 | .090/15.920/.147/.102 | .529/16.203/.352/.402 |
| Outer 6 .007 | 4 | 14.840/.825/.001/.032 | .035/56.118/.128/.116 | .041/56.208/.145/.117 |
| Outer 6 .014 | 1 | 21.956/.049/.000/.065 | .765/1.882/.691/1.087 | 4.354/1.198/.852/1.298 |
| Outer 6 .021 | 4 | 1.800/.179/.002/.008 | .094/18.515/.082/.167 | .292/21.487/.225/.252 |
| Outer 12 .007 | 1 | 29.469/.030/.000/.047 | .434/15.563/.392/.436 | .354/21.732/.225/.233 |
| Outer 12 .021 | 4 | 5.414/.065/.001/.018 | .095/9.096/.103/.139 | .179/9.977/.107/.110 |

Actual log-relative-PSD order plots were generated and inspected for representative cases 105,234,118,197,3001,3005 and all 15 condition groups (all 135 curves, 0–12 order display). Curves were normalized by channel power in 0.5–500 Hz and multiplied by shaft Hz to preserve density area in order coordinates. Reference lines were BSF, BPFO, 2BSF, BPFI. The full frequency grid remains in the archived NPZ. Actual figures and a 45-record selected band-power CSV were provided to the user as separate downloadable files, not committed binaries.

Cases from S2.4:
- 105–108 (inner .007), both group models wrong as outer: low-envelope BPFI 34.944–57.558%; e.g. 105 BPFI target 162.185 Hz, max 161.5 Hz, second harmonic target 324.370 Hz, max 323.5 Hz. Prominent aligned peaks and harmonics motivate frequency features.
- 234–237 (outer 6 .021), group RF wrong as inner: low-envelope BPFO 18.139–19.112%, BPFI .085–.104%; for 234 BPFO target 107.305 Hz, max 107.5 Hz, second harmonic target 214.610 Hz, max 215 Hz.
- 3005–3008 (NTN ball .028), both group models wrong as inner: low-envelope 2BSF reference power 6.358–6.691%, high envelope 4.078–5.346%. Consistency merits exploration, not proof of NTN geometry or successful classification.
- Counterexamples: SKF 118 ball .007 low-envelope BPFO 7.282% exceeds BPFI 1.253%, BSF .690%, 2BSF 1.435%. SKF 197 outer 6 .014 high-envelope BPFI 4.354% exceeds BPFO 1.198%; singleton group. NTN inner .028 much weaker BPFI reference than SKF inner. Ball signatures and NTN transfer remain unresolved. Preserve all records.

A descriptive post-hoc comparison, NOT a validated classifier: largest of BPFI, BPFO and max(BSF,2BSF) in SKF low envelope corresponds to the labeled family for 9/9 inner, 19/19 outer, 3/9 ball; high envelope 9/9 inner, 18/19 outer, 3/9 ball. Raw 9/9 inner, 0/19 outer, 0/9 ball. Counts compare candidate band powers without learned fitting, rejection, peak thresholds or independent holdout; widths differ, and ball has two candidate bands, so this is not a fair classifier performance benchmark. Do not optimize a threshold on these counts.

## 5. RPM sensitivity

1620 paired comparisons (45 x 3 x 12) from identical spectra under mixed versus all-nominal RPM. Absolute relative-power change in percentage points: median 0, mean .016334, 90th percentile .010466, 95th .044190, 99th .206549, maximum 6.145844. Max bin frequency changes in 45/1620. For SKF only (1332 pairs): mean .019865 pp, 95th .055026 pp. NTN 288 pairs identical by construction, NOT evidence of accurate NTN speeds.

Largest exceptions: recording 210 BSF candidate high envelope 7.283853% mixed versus 1.138009% nominal (6.145844 pp); low envelope 6.480153% vs about 1.00466% (5.475490 pp); recording 108 high-envelope BSF difference 1.196791 pp. Small changes to center/tolerance can add or remove a discrete high-power bin near the boundary. Retain both policies; do not widen or shift bands retrospectively to improve results. These results concern these bands and policies only, not arbitrary speed errors.

## 6. Conclusions, limitations and handoff

Physical evidence motivates S2.5.3: retain both envelope bands, all candidate orders, normalized band power and a common order-spectrum representation as candidate feature families. Raw-spectrum comparator and S2.4 amplitude baseline remain relevant; no new feature set has yet been frozen. Do not select the better band by true fault label or manufacturer, or use metadata as direct classifier predictors. Include hard ball, outer .014 and NTN cases. Test fixed LR/RF and both original splits later. Ablation must separate normalized raw, envelope and statistical features; exact definitions and comparisons are to be predeclared before fitting. Retain nominal sensitivity analysis.

The experiment supplies plausible fault-frequency signatures, especially SKF inner/outer, but does not establish causality, independently measured RPM, calibrated amplitude, verified NTN geometry, physical bearing independence, unseen industrial data, new untouched holdout or field diagnostic accuracy. All 45 recordings previously examined; descriptive review is exploratory. Spectral peaks may arise from other mechanisms, unknown transfer paths, or spectral leakage. A matched candidate maximum is not peak confirmation; harmonics and sidebands alone are not unique proof of fault location. No classifier was trained in S2.5.2.

Lessons learned: envelope demodulation can expose fault-related periodicity obscured in raw PSD; raw reference frequencies may be nonspecific; normalized spectral evidence can expose information not captured by time-domain amplitude statistics; discrete candidate-band edges and speed metadata affect some features; retain difficult counterexamples rather than optimizing them away.

Completion gates: user-run 370 tests; all 45 signals; validated 135 PSD arrays and 3240 candidate rows; recording lengths, shaft, RPM policy, hashes and configuration reviewed; actual group and representative plots inspected; group and exception analysis and sensitivity review documented. **Freeze S2.5.2 as the first exploratory spectral audit.** The original protocol is preserved as historical preregistration. This documentation-only commit is the freeze reference, not a Git tag. Stage 1, S2.4 and S2.5.1 unchanged.

To reproduce, run the frozen CLI in a new output directory with original MAT files, compare archived hashes and parameters, and recompute band fractions from each PSD using the fixed discrete masks specified in the protocol. To recreate group medians, join candidates.csv to recordings.csv by recording_id, select rpm_policy=mixed, group by condition_group or manufacturer/true_class, mode and target; median(band_power_fraction)*100. For RPM sensitivity pivot by recording_id/mode/target on policy and compute absolute percentage-point differences; report all pairs and SKF separately. Preserve the supplied evidence ZIP locally; no large binary spectra or raw MAT data are added to GitHub.
