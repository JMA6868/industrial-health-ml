# Stage 2 — S2.5.1 Bearing Geometry and RPM Provenance Audit

**Status:** Initiated; documentary audit completed for available sources; local per-recording RPM inventory pending.  
**Date:** 2026-12-17  
**Frozen reference:** S2.4 `97b4c3b7ec58549fb70d8b16a3dc4ae8609c9d01`.  
**Scope:** The same 45 CWRU 12 kHz drive-end fault recordings, no external vibration data, no new model fitting, no changes to Stage 1 or S2.4.

## 1. Sources and evidence hierarchy

Primary sources (accessed 2026-12-17):

- [CWRU Bearing Information](https://engineering.case.edu/bearingdatacenter/bearing-information): published SKF drive-end model, dimensions and characteristic orders.
- [CWRU Apparatus & Procedures](https://engineering.case.edu/bearingdatacenter/apparatus-and-procedures): SKF/NTN substitution by fault diameter, transducer/encoder, hand-recorded speed and horsepower, acquisition method.
- [CWRU Fault Specifications](https://engineering.case.edu/bearingdatacenter/fault-specifications): manufacturer, seeded fault diameter and depth by location.
- [CWRU 12k Drive End Bearing Fault Data](https://engineering.case.edu/bearingdatacenter/12k-drive-end-bearing-fault-data): approximate speed by load, condition labels.
- [CWRU Download a Data File](https://engineering.case.edu/bearingdatacenter/download-data-file): MAT variable naming and RPM meaning.

Secondary checks:
- Smith and Randall (2015), *Rolling element bearing diagnostics using the Case Western Reserve University data: A benchmark study*, [DOI](https://doi.org/10.1016/j.ymssp.2015.04.021): SKF orders and equivalent NTN substitution; documented dataset diagnostic anomalies.
- [Sensors 2022, 22, 9954](https://doi.org/10.3390/s22249954), Table 1: SKF drive-end rolling element count and dimensions.
- [SKF bearing frequency calculator](https://productselect.skf.com/bearing-frequency-calculator/): distinction between ball spin and rolling-element defect frequency.

Primary CWRU data and experiment-specific documentation outrank generic bearing catalogs and secondary papers. Generic 6205 interchangeability does not verify internal geometry of the particular NTN test bearings.

## 2. Geometry provenance

| Parameter | SKF DE (37 recordings) | NTN DE (8 recordings) |
|---|---|---|
| Manufacturer | SKF, documented | NTN, documented equivalent |
| Model | 6205-2RS JEM, documented | Exact model/suffix unverified |
| Bore (in) | .9843 | Unverified |
| OD (in) | 2.0472 | Unverified |
| Width (in) | .5906 | Unverified |
| Ball diameter (in) | .3126 | Unverified |
| Pitch diameter (in) | 1.537 | Unverified |
| Number of balls | 9 (secondary table; corroborated by sum of CWRU race orders) | Unverified |
| Contact angle | 0 degrees nominal radial-contact assumption; not measured during individual runs | Unverified |
| Fault diameter (in) | .007/.014/.021 | .028 |
| Seeded depth (in) | .011 | .050 inner, .150 ball |
| Physical bearing ID / defect instance ID | Unknown | Unknown |

37 SKF and 8 NTN recordings are derived from the frozen project manifest and CWRU fault specifications. NTN comprises recordings 3001–3008. Do not infer an exact NTN model, copy SKF internals, or silently fill unknown values from a generic 6205 catalog.

## 3. Characteristic orders and conventions

Assume stationary outer ring, rotating inner ring, nominal pure rolling, n balls, ball diameter d, pitch diameter D, contact angle theta. Let q = (d/D) cos(theta), f_r = RPM/60 Hz.

- BPFI / f_r = n/2 (1 + q).
- BPFO / f_r = n/2 (1 - q).
- FTF / f_r = (1 - q)/2.
- BSF / f_r = D/(2d) (1 - q^2).
- BDF (rolling-element defect impact frequency) = 2 BSF.

| SKF quantity | Nominal order (CWRU published or derived) |
|---|---:|
| BPFI | 5.4152 |
| BPFO | 3.5848 |
| FTF | .39828 |
| BSF | 2.35675 (half of CWRU rolling-element order) |
| BDF / 2 BSF | 4.7135 |

CWRU labels 4.7135 as rolling-element frequency, not the once-per-ball-spin order. The rounded geometry values and nominal angle reproduce the published orders to rounding-level differences; use published orders as SKF reference. Verify units (dimensionless order vs Hz) and keep both BSF and 2 BSF in subsequent spectral inspection. Slippage, load and speed variation can shift or broaden observed lines. These frequencies are hypotheses, not observed peaks or proof of diagnosis.

## 4. RPM provenance and scope

The existing manifest stores `approx_rpm` using CWRU's 12 kHz DE download table:

| Load (HP) | Approximate RPM |
|---:|---:|
| 0 | 1797 |
| 1 | 1772 |
| 2 | 1750 |
| 3 | 1730 |

These four values are load-level references, not measured per-recording speed. CWRU documents RPM fields in the MAT files and manually recorded speed/HP from the transducer/encoder. A valid scalar MAT RPM is a file-reported test speed, not an instantaneous tachometer trace or a calibration guarantee.

Inventory all 45 files before selecting speed inputs. Match RPM key to the expected DE signal prefix, including 3001–3008 mapping to X056–X059 and X048–X051. List all RPM-like keys; accept exactly one matched scalar numeric finite positive field; leave missing, unmatched, ambiguous, invalid or unreadable cases unresolved. Preserve exact MAT variable names and values. Report nominal and file-reported speed separately and their signed difference. Never silently substitute nominal speed. Do not infer speed from true fault label or expected fault peaks. If needed, explicitly predeclare nominal-speed fallback or independent shaft-speed estimation in a future experiment.

## 5. Outer race orientation discrepancy

The 12 kHz DE table identifies the load-zone center as 6:00 and 3:00 as orthogonal; the apparatus narrative describes 3:00 as directly in the load zone and 6:00 as orthogonal. Preserve the published recording labels (3/6/12) and the existing frozen splits. Do not infer a definite loaded/unloaded geometry from the contradictory descriptions without further primary evidence.

## 6. Local read-only RPM inventory

From the repository root in Codespaces, run the following snippet. It reads only MAT metadata and RPM variables, verifies DE key presence, and prints a 45-row CSV to stdout. It does not change source, raw files, splits or model results.

```python
import csv
import sys
from pathlib import Path

import numpy as np
from scipy.io import whosmat, loadmat
from src.stage2_cwru_manifest import build_manifest

rows = [r for r in build_manifest() if r["stage2_class"] is not None]
assert len(rows) == 45
w = csv.writer(sys.stdout, lineterminator="\n")
w.writerow(["recording_id", "manufacturer", "load_hp", "approx_rpm",
            "de_key", "de_present", "rpm_candidates", "matched_rpm_key",
            "file_rpm", "delta_rpm", "status"])
for r in rows:
    path = Path(r["relative_path"])
    de = r["expected_de_signal_key"]
    prefix = de.removesuffix("_DE_time")
    keys, matched, rpm, delta = [], "", "", ""
    present = False
    status = "unreadable"
    try:
        names = {name for name, _, _ in whosmat(path)}
        present = de in names
        keys = sorted(k for k in names if "rpm" in k.lower())
        allowed = {prefix.lower() + "rpm", prefix.lower() + "_rpm"}
        matches = [k for k in keys if k.lower() in allowed]
        if not present:
            status = "missing_de"
        elif not keys:
            status = "missing_rpm"
        elif not matches:
            status = "unmatched_rpm_key"
        elif len(matches) != 1 or len(keys) != 1:
            status = "ambiguous_rpm"
        else:
            matched = matches[0]
            a = np.asarray(loadmat(path, variable_names=[matched])[matched])
            if a.size == 1 and a.dtype.kind in "iuf":
                value = float(a.item())
                if np.isfinite(value) and value > 0:
                    rpm = value
                    delta = rpm - r["approx_rpm"]
                    status = "file_reported_scalar"
                else:
                    status = "invalid_rpm"
            else:
                status = "invalid_rpm"
    except (OSError, ValueError, TypeError, KeyError, NotImplementedError):
        status = "unreadable"
    w.writerow([r["recording_id"], r["manufacturer"], r["load_hp"],
                r["approx_rpm"], de, int(present), ";".join(keys), matched,
                rpm, delta, status])
```

No local MAT inspection has yet been executed for this audit. Status flags indicate evidence quality, not classifier eligibility. A plausible but anomalous scalar must be reviewed against source and spectra rather than accepted as physically accurate without question.

## 7. Downstream safeguards and gates

- Use all 45 recordings for the unchanged primary comparison with S2.4. A separate SKF-only diagnostic sensitivity analysis may be proposed, with changed scope explicitly labeled; do not silently remove NTN or difficult examples.
- Geometry and speed must be obtained independently of the true class if used by a classifier. In CWRU manufacturer is confounded with seeded diameter and absence of NTN outer faults. Do not use label, fault diameter, depth, proxy, file ID or a manufacturer-specific missingness flag as a shortcut predictor.
- A common fixed order-spectrum representation for all recordings is a possible future baseline; SKF orders on NTN are exploratory candidate reference locations only, not verified NTN physics. No feature extraction decisions are frozen by this audit before inspecting RPM availability.
- Do not tune on a validation record or its label; retain both S2.3 split strategies, recording-level sample units, frozen S2.4 reference and exploratory claims. No external datasets.

Completion:
- [x] Audit primary SKF geometry and order conventions.
- [x] Record NTN unknowns, manufacturer/size/depth confounding and orientation discrepancy.
- [x] Establish local RPM inventory procedure.
- [ ] Execute inventory on all 45 MAT files and review every status, key, speed, and nominal deviation.
- [ ] Archive the observed RPM inventory and freeze a qualified S2.5.1 report with unresolved items and downstream speed policy.
- [ ] Proceed to S2.5.2 spectral inspection only after RPM evidence review.

No raw signal, training code, Stage 1 or S2.4 changes are authorized by this audit.
