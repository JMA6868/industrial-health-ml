# Stage 2 — S2.5.2 FFT and Envelope Spectrum Analysis: First-Run Protocol

**Status:** Implementation and synthetic tests authored; Codespaces tests and actual MAT analysis pending.  
**Date:** 2026-12-17  
**Parent freeze:** S2.5.1 `715b91d3ee4479ecf69190468c185dfe26e6315f`; S2.4 `97b4c3b`.  
**Scope:** Same 45 previously examined CWRU 12 kHz DE fault recordings. No classifier fitting, feature selection or split changes. No external vibration data. No raw MAT files committed.

## Research question

Inspect shaft components, repeating impact modulation, theoretical SKF reference orders and harmonics/sidebands in actual spectra. Determine which evidence is present or absent without treating a nearby spectral maximum as a confirmed fault. This is exploratory and uses previously examined records. Keep class labels for post-hoc reporting only.

## Fixed first-run processing

Use the canonical DE loader and frozen RPM inventory, cross-checking IDs, manufacturer, load, nominal RPM, DE key and statuses against the manifest. Record raw MAT SHA256 for traceability (no earlier hashes for comparison). The frozen inventory is not re-extracted during this run. Reject nonfinite, constant, non-1D, or too-short input; require all 45 records and at least 26,400 samples before trimming. Fail rather than silently omit or shorten. The sampling rate is source metadata, not independently measured.

- Remove recording mean. Raw PSD plus two fixed envelope channels.
- Envelope channels: 1000–3000 Hz and 3000–5000 Hz; Butterworth bandpass, order-4 prototype (bandpass transformation doubles single-pass order), SOS forward/backward zero-phase filtering; absolute Hilbert analytic signal. Bands are exploratory common candidates, not optimized resonance bands. No per-class or per-record band selection.
- Trim 1200 samples (0.1 s) from each end in every channel to mitigate, not guarantee removal of, filter/Hilbert edge effects.
- Welch mean one-sided PSD, periodic Hann window, 24000 samples (2 s), 12000 overlap, 24000 FFT, constant detrend per segment, density scaling. Bin spacing .5 Hz, not effective resolving power; no zero padding. Trailing incomplete segments are not used by Welch. Report full recording length, trimmed length, segment count and raw RMS (uncalibrated native units).
- Preserve absolute PSD; relative band power divides discrete-bin summed power by total PSD power in 0.5–500 Hz, excluding DC. This is invariant to uniform amplitude scaling when the signal and filtering remain linear; it does not correct unknown frequency-dependent gain or noise. Absolute PSD is in squared native units per Hz, not necessarily calibrated g^2/Hz.
- Reference: [SciPy Welch documentation](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.welch.html), [Hilbert](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.hilbert.html), [SOS filtering](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.sosfiltfilt.html).

## RPM and candidate bands

Per S2.5.1, mixed policy uses 37 archived file scalars and 8 nominal fallbacks; nominal policy uses all 45 approximate values. Both reuse identical PSDs. Convert frequency to dimensionless order using the policy RPM / 60; not true angle-resampled order tracking. Raw shaft plausibility candidate is the maximum PSD bin within +/-2 Hz of nominal 1x (no automatic RPM override; may be noise, another component or boundary maximum). Grid quantization alone is 30 RPM per .5 Hz bin; this is not a precise speed estimator.

For each recording, each of three channels and each speed policy, compute all 12 fixed target orders irrespective of true class: 1x, 2x, FTF .39828, BSF 2.35675, BDF=2BSF 4.7135, BPFO 3.5848, BPFI 5.4152, 2BPFO 7.1696, 2BPFI 10.8304, 2BDF 9.427, BPFI-1x 4.4152, BPFI+1x 6.4152. Candidate band half-width = max(1 Hz, 2% of target frequency). This tolerance is an exploratory convention, not a proven NTN speed error bound or slip model. Record maximum bin frequency/order/PSD and relative integrated power. Bands may overlap and are not independent. No peak-presence threshold, diagnostic decision, confidence or accuracy is defined. For NTN, SKF orders are explicitly unverified reference candidates, not true NTN characteristic frequencies; shaft orders are geometry-independent.

## Expected outputs

Run from repository root:

```bash
python -m pytest -q
python -m src.stage2_spectral_audit --output-dir /tmp/stage2_s2_5_2_first_run
```

Use a fresh unused directory. Outputs are created after all 45 signals pass QC; partial files may remain if an output write itself fails, so do not reuse that directory.

| File | Expected content |
|---|---|
| recordings.csv | 45 rows, length, speed provenance, candidate 1x, raw RMS and SHA256 |
| candidates.csv | 3240 rows = 45 x 3 x 2 x 12 |
| spectra.npz | frequency_hz (12001,), recording_id (45,), mode (3,), psd (45,3,12001); full one-sided spectra, no raw waveforms |
| run_config.json | NumPy/SciPy versions, parameters, inventory SHA256 |

Full PSD permits actual spectrum plots in Hz or order domain and examination of other components without rerunning MAT loading. Metadata labels, RPM source and hashes are audit-only, not predictors. The outputs remain local under /tmp; do not commit raw MATs or large binary spectra. Share output CSVs and optionally spectra.npz in the chat for evidence review. Record the commit and full pytest result. No claim of execution before user run.

## Completion gates

- [x] Predeclare fixed spectra, candidate bands and RPM sensitivity rules.
- [x] Author script and synthetic-only tests for modulation recovery, gain scaling, rejection of bad input and explicit RPM fallback.
- [ ] Run all tests in Codespaces and fix issues transparently if needed.
- [ ] Run all 45 actual recordings; verify sample lengths, counts, spectrum grid, speed policy and hashes.
- [ ] Review actual PSD/envelope plots, shaft candidates, band power distributions and reference-line alignment across all records including NTN and both RPM policies.
- [ ] Document evidence, unresolved limitations, then freeze S2.5.2. Any future tuning or feature choice is a separately documented exploratory step.

S2.5.3 must predeclare feature definitions and retain both frozen S2.3 evaluations; the reused data cannot be an independent holdout. Stage 1 and S2.4 unchanged.
