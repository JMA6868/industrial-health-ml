"""S2.5.2 exploratory CWRU spectrum audit; no classification or tuning."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np
import scipy
from scipy.signal import butter, get_window, hilbert, sosfiltfilt, welch

FS = 12000
NSEG = 24000
OVERLAP = 12000
TRIM = 1200
BANDS = {"env_1k_3k": (1000, 3000), "env_3k_5k": (3000, 5000)}
MODES = ("raw", *BANDS)
ORDERS = {
    "shaft_1x": 1., "shaft_2x": 2., "FTF": .39828,
    "BSF": 2.35675, "BDF_2BSF": 4.7135, "BPFO": 3.5848,
    "BPFI": 5.4152, "BPFO_2": 7.1696, "BPFI_2": 10.8304,
    "BDF_2": 9.427, "BPFI_minus_1x": 4.4152, "BPFI_plus_1x": 6.4152,
}
POLICIES = ("mixed", "nominal")
INVENTORY = "docs/evidence/stage2_s2_5_1_rpm_inventory.csv"


def spectra(values):
    """Fixed Welch PSDs; same edge trim and grid for every recording and mode."""
    x = np.asarray(values, dtype=np.float64)
    if x.ndim != 1 or len(x) < NSEG + 2 * TRIM:
        raise ValueError("Need a 1-D signal with >=26400 samples; no adaptive shortening")
    if not np.isfinite(x).all():
        raise ValueError("Nonfinite signal")
    x = x - x.mean()
    if not np.any(x):
        raise ValueError("Constant signal")
    signals = {"raw": x}
    for name, band in BANDS.items():
        sos = butter(4, band, btype="bandpass", fs=FS, output="sos")
        signals[name] = np.abs(hilbert(sosfiltfilt(sos, x)))
    powers = {}
    for name, signal in signals.items():
        f, p = welch(signal[TRIM:-TRIM], fs=FS,
                     window=get_window("hann", NSEG, fftbins=True),
                     nperseg=NSEG, noverlap=OVERLAP, nfft=NSEG,
                     detrend="constant", scaling="density", average="mean")
        if not np.isfinite(p).all() or np.any(p < 0):
            raise ValueError("Invalid PSD")
        powers[name] = p
    return f, powers


def positive(value):
    result = float(value)
    if not np.isfinite(result) or result <= 0:
        raise ValueError("Invalid RPM")
    return result


def read_inventory(root, manifest):
    """Check frozen inventory against manifest; no inferred speed from labels."""
    with (root / INVENTORY).open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    ids = {int(r["recording_id"]) for r in manifest}
    if len(rows) != len(ids) or {int(r["recording_id"]) for r in rows} != ids:
        raise ValueError("RPM inventory IDs mismatch")
    by_id = {int(r["recording_id"]): r for r in rows}
    out = {}
    for r in manifest:
        a = by_id[int(r["recording_id"])]
        if (a["manufacturer"] != r["manufacturer"]
            or int(a["load_hp"]) != r["load_hp"]
            or positive(a["approx_rpm"]) != r["approx_rpm"]
            or a["de_key"] != r["expected_de_signal_key"]
            or a["de_present"] != "1"):
            raise ValueError("Inventory/manifest metadata mismatch")
        nominal = positive(a["approx_rpm"])
        if a["status"] == "file_reported_scalar":
            key = r["expected_de_signal_key"].removesuffix("_DE_time") + "RPM"
            if a["matched_rpm_key"] != key or a["rpm_candidates"] != key:
                raise ValueError("Inventory RPM key mismatch")
            observed = positive(a["file_rpm"])
            if float(a["delta_rpm"]) != observed - nominal:
                raise ValueError("Inventory RPM delta mismatch")
            mixed, source = observed, "file_reported_scalar"
        elif a["status"] == "missing_rpm" and all(not a[k] for k in
                ("file_rpm", "delta_rpm", "rpm_candidates", "matched_rpm_key")):
            observed = None
            mixed, source = nominal, "nominal_load_fallback"
        else:
            raise ValueError("Unresolved RPM status")
        out[int(r["recording_id"])] = (nominal, observed, mixed, source)
    return out


def band_summary(f, p, target, half_width):
    """Discrete-bin power fraction in 0.5–500 Hz; no peak detection claim."""
    df = f[1] - f[0]
    region = (f >= .5) & (f <= 500)
    inside = region & (np.abs(f - target) <= half_width)
    total = float(p[region].sum() * df)
    if not inside.any() or total <= 0:
        raise ValueError("Empty candidate band or zero reference power")
    bins = np.flatnonzero(inside)
    idx = bins[np.argmax(p[bins])]
    return float(f[idx]), float(p[idx]), float(p[inside].sum() * df / total)


def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def write_csv(path, rows):
    with path.open("x", newline="", encoding="utf-8") as stream:
        w = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def run(root, output):
    from src.cwru_loader import load_cwru_de_signal
    from src.stage2_cwru_manifest import build_manifest

    root, output = Path(root), Path(output)
    if output.exists():
        raise FileExistsError(output)
    manifest = [r for r in build_manifest() if r["stage2_class"] is not None]
    if len(manifest) != 45 or len({r["recording_id"] for r in manifest}) != 45:
        raise ValueError("Expected 45 distinct fault recordings")
    if any(r["source_rate_hz"] != FS for r in manifest):
        raise ValueError("Expected 12 kHz DE source")
    rpm = read_inventory(root, manifest)
    summaries, targets, arrays = [], [], []
    for r in manifest:
        rid = r["recording_id"]
        nominal, observed, mixed, source = rpm[rid]
        path = root / r["relative_path"]
        x = load_cwru_de_signal(path)
        f, ps = spectra(x)
        arrays.append(np.stack([ps[m] for m in MODES]))
        # Class-blind candidate near nominal shaft frequency; not a speed estimator.
        shaft_hz, shaft_psd, shaft_fraction = band_summary(
            f, ps["raw"], nominal / 60, 2.)
        summaries.append(dict(
            recording_id=rid, true_class=r["stage2_class"],
            condition_group=r["condition_group_proxy"], manufacturer=r["manufacturer"],
            load_hp=r["load_hp"], n_samples=len(x), duration_s=len(x)/FS,
            trimmed_samples=len(x)-2*TRIM,
            welch_segments=1+(len(x)-2*TRIM-NSEG)//(NSEG-OVERLAP),
            sample_rate_hz=FS, df_hz=FS/NSEG, nominal_rpm=nominal,
            file_rpm="" if observed is None else observed,
            analysis_rpm=mixed, rpm_source=source,
            shaft_candidate_hz=shaft_hz, shaft_candidate_rpm=shaft_hz*60,
            shaft_candidate_psd=shaft_psd, shaft_band_power_fraction=shaft_fraction,
            shaft_candidate_minus_reference_rpm=shaft_hz*60-mixed,
            raw_rms=float(np.sqrt(np.mean(x.astype(np.float64)**2))),
            mat_sha256=sha256(path)))
        for policy, speed in (("mixed", mixed), ("nominal", nominal)):
            for mode, p in ps.items():
                for name, order in ORDERS.items():
                    target = order * speed / 60
                    width = max(1., .02 * target)
                    peak, height, frac = band_summary(f, p, target, width)
                    targets.append(dict(recording_id=rid, rpm_policy=policy,
                        rpm_used=speed, mode=mode, target=name,
                        reference_kind=("shaft" if name.startswith("shaft_") else
                            "SKF_reference" if r["manufacturer"] == "SKF" else
                            "unverified_SKF_candidate_for_NTN"),
                        target_order=order, target_hz=target, half_width_hz=width,
                        max_bin_hz=peak, max_bin_order=peak/(speed/60),
                        max_bin_psd=height, band_power_fraction=frac))
    if len(targets) != 45 * 2 * 3 * len(ORDERS):
        raise AssertionError("Unexpected candidate count")
    # Create output only after all recordings pass QC, never overwrite.
    output.mkdir(parents=True, exist_ok=False)
    write_csv(output / "recordings.csv", summaries)
    write_csv(output / "candidates.csv", targets)
    np.savez_compressed(output / "spectra.npz", frequency_hz=f,
        recording_id=np.asarray([r["recording_id"] for r in manifest]),
        mode=np.asarray(MODES), psd=np.stack(arrays))
    with (output / "run_config.json").open("x") as stream:
        json.dump(dict(numpy=np.__version__, scipy=scipy.__version__,
            fs=FS, nperseg=NSEG, noverlap=OVERLAP, trim_each_end=TRIM,
            bands=BANDS, orders=ORDERS, policies=POLICIES,
            rpm_inventory_sha256=sha256(root / INVENTORY)), stream, indent=2)
    print(f"Wrote {len(summaries)} recordings, {len(targets)} candidate rows")
    print(f"PSD array shape: {np.stack(arrays).shape}")
    print(f"Output directory: {output}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path,
                        default=Path(__file__).resolve().parents[1])
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    run(args.repo_root, args.output_dir)


if __name__ == "__main__":
    main()
