"""S2.5.3 frozen feature extraction from the audited S2.5.2 evidence."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np

from src.stage2_spectral_audit import (
    BANDS, FS, INVENTORY, MODES, NSEG, ORDERS, OVERLAP, POLICIES, TRIM,
    band_summary, positive, read_inventory, sha256, write_csv,
)

TIME_ARCHIVE = "docs/evidence/stage2_s2_4_first_run_recordings.csv"
TIME_BLOB = "083041e39268520602d5977a5c5deae52a56b138"
FROZEN_HASHES = {
    "recordings.csv": "43a2ef3e4cf20094efdfd8e17c4ab0086264fa30b07e10713377bfd01d82b53e",
    "candidates.csv": "79b42656d05c43de4ea5188de92756e4cc01a922dfdd508ab56d15781d88e8e4",
    "spectra.npz": "18441d616a0f928243826dc4af446e2976f91bbdd07aa1216012f020b9b18955",
    "run_config.json": "088379b4eee652f46cf32b7fc8fbc78cb523214a22852e816791dfc145c560f5",
}
RPM_HASH = "4722d6305356eaa553e4cbfc350c1ac6cd96b32acdf7abfeff7f820cb0fa8600"
T5 = ("rms_median", "std_median", "kurtosis_median", "crest_median", "rms_iqr")
T4 = tuple(name for name in T5 if name != "std_median")
SIDE = {"BSF_minus_FTF": 1.95847, "BSF_plus_FTF": 2.75503,
        "BDF_minus_FTF": 4.31522, "BDF_plus_FTF": 5.11178}
ENV = MODES[1:]
GRID = np.arange(NSEG // 2 + 1) * (FS / NSEG)
REGION = (GRID >= .5) & (GRID <= 500)
RTOL, ATOL = 1e-10, 1e-15


def rbp_names(mode, orders):
    return tuple(f"{mode}__rbp__{name}" for name in orders)


def order_names(mode):
    return tuple(f"{mode}__order_power__{i:02d}_{i+1:02d}" for i in range(12))


R12 = rbp_names("raw", ORDERS)
E_LOW = rbp_names(ENV[0], ORDERS)
E_HIGH = rbp_names(ENV[1], ORDERS)
E24 = E_LOW + E_HIGH
S8 = tuple(name for mode in ENV for name in rbp_names(mode, SIDE))
O24 = tuple(name for mode in ENV for name in order_names(mode))
COLUMNS = T5 + R12 + E24 + S8 + O24
SETS = {"T5": T5, "T4": T4, "R12": R12, "E_low12": E_LOW,
        "E_high12": E_HIGH, "E24": E24, "E32": E24 + S8,
        "O24": O24, "R36": R12 + E24, "T28": T4 + E24}
TIME_FIELDS = ("recording_id", "stage2_class", "original_condition",
               "fault_diameter_in", "manufacturer", "load_hp",
               "condition_group_proxy", *T5, "cross_load_fold",
               "cross_load_lr_prediction", "cross_load_rf_prediction",
               "condition_group_fold", "condition_group_lr_prediction",
               "condition_group_rf_prediction")
RECORD_FIELDS = (
    "recording_id", "true_class", "condition_group", "manufacturer", "load_hp",
    "n_samples", "duration_s", "trimmed_samples", "welch_segments",
    "sample_rate_hz", "df_hz", "nominal_rpm", "file_rpm", "analysis_rpm",
    "rpm_source", "shaft_candidate_hz", "shaft_candidate_rpm",
    "shaft_candidate_psd", "shaft_band_power_fraction",
    "shaft_candidate_minus_reference_rpm", "raw_rms", "mat_sha256")
CANDIDATE_FIELDS = (
    "recording_id", "rpm_policy", "rpm_used", "mode", "target",
    "reference_kind", "target_order", "target_hz", "half_width_hz",
    "max_bin_hz", "max_bin_order", "max_bin_psd", "band_power_fraction")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def checked_power(p):
    p = np.asarray(p, dtype=float)
    require(p.shape == GRID.shape and np.isfinite(p).all() and (p >= 0).all(),
            "Invalid PSD")
    total = float(p[REGION].sum())
    require(np.isfinite(total) and total > 0, "Zero or invalid reference power")
    return p, total


def reference_power(p, rpm, orders):
    p, _ = checked_power(p)
    speed = positive(rpm) / 60
    return {name: band_summary(GRID, p, k * speed, max(1., .02*k*speed))[2]
            for name, k in orders.items()}


def common_order_power(p, rpm):
    p, total = checked_power(p)
    order = GRID / (positive(rpm) / 60)
    values = []
    for j in range(12):
        mask = REGION & (order >= j) & ((order < j+1) if j < 11 else (order <= 12))
        require(mask.any(), "Unsupported order bin")
        values.append(float(p[mask].sum() / total))
    require(sum(values) <= 1 + ATOL, "Order power exceeds total")
    return tuple(values)


def spectral_features(psd, rpm):
    """One recording, no class, manufacturer or across-record fit."""
    psd = np.asarray(psd)
    require(psd.shape == (3, len(GRID)), "Invalid recording PSD shape")
    result = {}
    for mode, p in zip(MODES, psd):
        for name, value in reference_power(p, rpm, ORDERS).items():
            result[f"{mode}__rbp__{name}"] = value
    for mode, p in zip(ENV, psd[1:]):
        for name, value in reference_power(p, rpm, SIDE).items():
            result[f"{mode}__rbp__{name}"] = value
    for mode, p in zip(ENV, psd[1:]):
        result.update(zip(order_names(mode), common_order_power(p, rpm)))
    require(tuple(result) == COLUMNS[len(T5):], "Feature schema mismatch")
    values = np.asarray(list(result.values()))
    require(np.isfinite(values).all() and (values >= -ATOL).all()
            and (values <= 1+ATOL).all(), "Invalid feature fraction")
    return result


def read_rows(path, fields):
    with path.open(newline="", encoding="utf-8") as stream:
        reader = csv.DictReader(stream)
        require(tuple(reader.fieldnames or ()) == fields, f"Schema mismatch: {path}")
        rows = list(reader)
    require(all(None not in r and all(v is not None for v in r.values()) for r in rows),
            f"Malformed row: {path}")
    return rows


def index_rows(rows, key, expected):
    indexed = {}
    for row in rows:
        k = key(row)
        require(k not in indexed, f"Duplicate key: {k}")
        indexed[k] = row
    require(set(indexed) == set(expected), "Missing or unexpected keys")
    return indexed


def check_hashes(root, evidence):
    hashes = {name: sha256(evidence / name) for name in FROZEN_HASHES}
    require(hashes == FROZEN_HASHES,
            "Spectral evidence hash mismatch; stop for lineage review")
    inventory_hash = sha256(root / INVENTORY)
    require(inventory_hash == RPM_HASH, "Frozen RPM inventory hash mismatch")
    data = (root / TIME_ARCHIVE).read_bytes()
    blob = hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()
    require(blob == TIME_BLOB, "Frozen S2.4 archive blob mismatch")
    return {**hashes, "rpm_inventory": inventory_hash,
            "time_archive": hashlib.sha256(data).hexdigest(),
            "time_archive_git_blob": blob}


def check_config(config):
    expected = dict(fs=FS, nperseg=NSEG, noverlap=OVERLAP, trim_each_end=TRIM,
                    bands={k: list(v) for k, v in BANDS.items()}, orders=ORDERS,
                    policies=list(POLICIES), rpm_inventory_sha256=RPM_HASH)
    require(all(config.get(k) == v for k, v in expected.items()),
            "Frozen spectral configuration mismatch")
    require(all(isinstance(config.get(k), str) and config[k]
                for k in ("numpy", "scipy")), "Missing version metadata")


def schema():
    specs = [dict(name=k, block="T5", unit="archived_native_statistic",
                  channel="time", bounds=None) for k in T5]
    for mode in MODES:
        for name, k in ORDERS.items():
            specs.append(dict(name=f"{mode}__rbp__{name}", block="R12" if mode == "raw" else "E24",
                              unit="fraction", channel=mode, center_order=k,
                              half_width_hz="max(1,0.02*center_hz)", bounds=[0,1]))
    for mode in ENV:
        for name, k in SIDE.items():
            specs.append(dict(name=f"{mode}__rbp__{name}", block="S8",
                              unit="fraction", channel=mode, center_order=k,
                              half_width_hz="max(1,0.02*center_hz)", bounds=[0,1]))
    for mode in ENV:
        for j, name in enumerate(order_names(mode)):
            specs.append(dict(name=name, block="O24", unit="fraction", channel=mode,
                              lower_order=j, upper_order=j+1, upper_inclusive=j==11,
                              bounds=[0,1]))
    require(tuple(s["name"] for s in specs) == COLUMNS, "Schema order mismatch")
    return dict(columns=specs, feature_sets=SETS, policies=POLICIES,
                rpm_policy="mixed=file scalar or nominal fallback; nominal=all load references",
                reference_hz=[.5,500], record_id_is_predictor=False)


def run(root, evidence, output):
    from src.stage2_cwru_manifest import build_manifest

    root, evidence, output = map(Path, (root, evidence, output))
    if output.exists():
        raise FileExistsError(output)
    hashes = check_hashes(root, evidence)
    config = json.loads((evidence / "run_config.json").read_text())
    check_config(config)
    manifest = sorted((r for r in build_manifest() if r["stage2_class"] is not None),
                      key=lambda r: r["recording_id"])
    ids = [r["recording_id"] for r in manifest]
    require(len(ids) == len(set(ids)) == 45, "Expected 45 fault recordings")
    speeds = read_inventory(root, manifest)
    require(sum(s[1] is not None for s in speeds.values()) == 37, "RPM count mismatch")
    time = index_rows(read_rows(root / TIME_ARCHIVE, TIME_FIELDS),
                      lambda r: int(r["recording_id"]), ids)
    records = index_rows(read_rows(evidence / "recordings.csv", RECORD_FIELDS),
                         lambda r: int(r["recording_id"]), ids)
    candidates = index_rows(read_rows(evidence / "candidates.csv", CANDIDATE_FIELDS),
        lambda r: (int(r["recording_id"]), r["rpm_policy"], r["mode"], r["target"]),
        ((i, policy, mode, target) for i in ids for policy in POLICIES
         for mode in MODES for target in ORDERS))
    with np.load(evidence / "spectra.npz", allow_pickle=False) as archive:
        require(set(archive.files) == {"frequency_hz","recording_id","mode","psd"},
                "NPZ keys mismatch")
        require(np.array_equal(archive["recording_id"], ids), "NPZ recording order mismatch")
        require(tuple(archive["mode"]) == MODES, "NPZ channel order mismatch")
        require(np.array_equal(archive["frequency_hz"], GRID), "NPZ frequency grid mismatch")
        psd = archive["psd"]
    require(psd.shape == (45,3,len(GRID)), "NPZ shape mismatch")
    tables = {policy: [] for policy in POLICIES}
    audit = []
    compared = 0
    for i, r in enumerate(manifest):
        rid = r["recording_id"]
        t, a = time[rid], records[rid]
        nom, obs, mixed, source = speeds[rid]
        require(t["stage2_class"] == a["true_class"] == r["stage2_class"]
                and t["condition_group_proxy"] == a["condition_group"] == r["condition_group_proxy"]
                and t["manufacturer"] == a["manufacturer"] == r["manufacturer"]
                and int(t["load_hp"]) == int(a["load_hp"]) == r["load_hp"]
                and t["original_condition"] == r["original_condition"]
                and float(t["fault_diameter_in"]) == r["fault_diameter_in"],
                f"Metadata mismatch: {rid}")
        require(float(a["nominal_rpm"]) == nom and float(a["analysis_rpm"]) == mixed
                and a["rpm_source"] == source
                and (float(a["file_rpm"]) if a["file_rpm"] else None) == obs,
                f"RPM mismatch: {rid}")
        require(float(a["sample_rate_hz"]) == FS and float(a["df_hz"]) == FS/NSEG,
                f"Sampling metadata mismatch: {rid}")
        tv = {k: float(t[k]) for k in T5}
        require(np.isfinite(list(tv.values())).all(), "Nonfinite archived time feature")
        for policy, speed in (("mixed", mixed), ("nominal", nom)):
            features = spectral_features(psd[i], speed)
            for mode in MODES:
                for target, order in ORDERS.items():
                    c = candidates[(rid,policy,mode,target)]
                    center = order * speed / 60
                    require(float(c["rpm_used"]) == speed and float(c["target_order"]) == order
                            and np.isclose(float(c["target_hz"]), center, rtol=RTOL, atol=ATOL)
                            and np.isclose(float(c["half_width_hz"]), max(1., .02*center), rtol=RTOL, atol=ATOL)
                            and np.isclose(features[f"{mode}__rbp__{target}"],
                                           float(c["band_power_fraction"]), rtol=RTOL, atol=ATOL),
                            f"Frozen candidate mismatch: {rid}/{policy}/{mode}/{target}")
                    compared += 1
            tables[policy].append(dict(recording_id=rid, **tv, **features))
        if mixed == nom:
            require(tables["mixed"][-1] == tables["nominal"][-1],
                    "Equal RPM produced unequal features")
        audit.append(dict(recording_id=rid, true_class=r["stage2_class"],
                          condition_group=r["condition_group_proxy"], manufacturer=r["manufacturer"],
                          original_condition=r["original_condition"],
                          fault_diameter_in=r["fault_diameter_in"], load_hp=r["load_hp"],
                          nominal_rpm=nom, file_rpm="" if obs is None else obs,
                          mixed_rpm=mixed, rpm_source=source, mat_sha256=a["mat_sha256"]))
    require(compared == 3240, "Incomplete reference validation")
    require(all(tuple(row) == ("recording_id", *COLUMNS)
                for rows in tables.values() for row in rows), "Output schema mismatch")
    output.mkdir(parents=True, exist_ok=False)
    for policy, rows in tables.items():
        write_csv(output / f"features_{policy}.csv", rows)
    write_csv(output / "audit_metadata.csv", audit)
    (output / "feature_schema.json").write_text(json.dumps(schema(), indent=2)+"\n")
    summary = dict(recordings=45, predictors=len(COLUMNS), reference_matches=compared,
                   file_rpm_count=37, fallback_count=8, input_hashes=hashes,
                   source_config=config, extraction_numpy=np.__version__,
                   output_hashes={p.name: sha256(p) for p in sorted(output.iterdir())})
    (output / "run_summary.json").write_text(json.dumps(summary, indent=2)+"\n")
    print(f"Wrote 45 recordings x {len(COLUMNS)} predictors for each RPM policy")
    print(f"Matched {compared}/3240 frozen reference-band fractions")
    print(f"Output directory: {output}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--evidence-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    run(args.repo_root, args.evidence_dir, args.output_dir)


if __name__ == "__main__":
    main()
