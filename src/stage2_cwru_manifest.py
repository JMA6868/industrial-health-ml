"""Stage 2 CWRU manifest: metadata audit, not model training.

The manifest is derived from existing, previously reviewed project mappings.
Unknown physical bearing and fault-instance IDs intentionally remain null.
"""

import argparse
import csv
from collections import Counter
from pathlib import Path

from src.cwru_metadata import APPROX_RPM_BY_LOAD, CWRU_RECORDING_METADATA
from src.cwru_expansion_metadata import CWRU_EXPANSION_METADATA
from src.cwru_additional_fault_metadata import CWRU_ADDITIONAL_FAULT_METADATA

NORMAL_SOURCE = "https://engineering.case.edu/bearingdatacenter/normal-baseline-data"
FAULT_SOURCE = "https://engineering.case.edu/bearingdatacenter/12k-drive-end-bearing-fault-data"

SPECIAL_SIGNAL_NUMBERS = {
    3001: 56, 3002: 57, 3003: 58, 3004: 59,
    3005: 48, 3006: 49, 3007: 50, 3008: 51,
}

FIELDS = (
    "recording_id", "relative_path", "stage2_class", "original_condition",
    "label", "fault_diameter_in", "fault_depth_in", "manufacturer",
    "outer_race_position", "load_hp", "approx_rpm", "source_rate_hz",
    "source_collection", "source_url", "metadata_origin",
    "expected_de_signal_key", "bearing_id", "defect_instance_id",
    "condition_group_proxy", "stage1_data_exposure",
)


def expected_de_signal_key(recording_id):
    """Match the canonical loader, including the 3001-3008 exceptions."""
    signal_number = SPECIAL_SIGNAL_NUMBERS.get(recording_id, recording_id)
    return f"X{signal_number:03d}_DE_time"


def _merge_metadata():
    """Reject overlaps rather than silently replacing metadata."""
    sources = (
        ("cwru_metadata", CWRU_RECORDING_METADATA),
        ("cwru_expansion_metadata", CWRU_EXPANSION_METADATA),
        ("cwru_additional_fault_metadata", CWRU_ADDITIONAL_FAULT_METADATA),
    )
    merged = {}
    for origin, mapping in sources:
        for recording_id, metadata in mapping.items():
            if recording_id in merged:
                raise ValueError(f"Duplicate recording ID {recording_id}")
            merged[recording_id] = (origin, metadata)
    return merged


def build_manifest():
    """Return a deterministic, validated 49-row list of dictionaries."""
    records = []
    for recording_id, (origin, metadata) in sorted(_merge_metadata().items()):
        condition = metadata["condition"]
        label = metadata["label"]
        diameter = metadata["fault_diameter_in"]
        load = metadata["load_hp"]
        if load not in APPROX_RPM_BY_LOAD:
            raise ValueError(f"Unsupported load: {recording_id}")
        if label not in (0, 1):
            raise ValueError(f"Invalid label: {recording_id}")

        if label == 0:
            if condition != "normal" or diameter is not None:
                raise ValueError(f"Invalid Normal metadata: {recording_id}")
            diagnosis_class = None  # Stage 2 only diagnoses abnormal recordings
            manufacturer = None
            depth = None
            orientation = None
            rate = 48000
            collection = "normal_baseline_48khz"
            url = NORMAL_SOURCE
            group = None
            exposure = (
                "stage1_calibration_and_later_analysis"
                if recording_id in (97, 98)
                else "stage1_validation_or_test_and_later_analysis"
            )
        else:
            if condition not in {
                "inner_race", "ball", "outer_race_6",
                "outer_race_3", "outer_race_12",
            }:
                raise ValueError(f"Unknown fault condition: {recording_id}")
            if diameter not in (0.007, 0.014, 0.021, 0.028):
                raise ValueError(f"Unknown fault diameter: {recording_id}")
            if diameter == 0.028 and condition not in ("inner_race", "ball"):
                raise ValueError(f"Unsupported 0.028 fault category: {recording_id}")
            diagnosis_class = (
                "outer_race" if condition.startswith("outer_race") else condition
            )
            orientation = (
                condition.rsplit("_", 1)[1]
                if condition.startswith("outer_race") else None
            )
            manufacturer = "NTN" if diameter == 0.028 else "SKF"
            depth = (
                (0.050 if condition == "inner_race" else 0.150)
                if diameter == 0.028 else 0.011
            )
            rate = 12000
            collection = "12k_drive_end_fault"
            url = FAULT_SOURCE
            # Proxy denotes a condition combination, NOT a unique bearing.
            group = f"{condition}|{diameter:.3f}"
            exposure = "stage1_previously_examined_fault"

        records.append({
            "recording_id": recording_id,
            "relative_path": f"data/raw/cwru/{recording_id}.mat",
            "stage2_class": diagnosis_class,
            "original_condition": condition,
            "label": label,
            "fault_diameter_in": diameter,
            "fault_depth_in": depth,
            "manufacturer": manufacturer,
            "outer_race_position": orientation,
            "load_hp": load,
            "approx_rpm": APPROX_RPM_BY_LOAD[load],
            "source_rate_hz": rate,
            "source_collection": collection,
            "source_url": url,
            "metadata_origin": origin,
            "expected_de_signal_key": expected_de_signal_key(recording_id),
            "bearing_id": None,
            "defect_instance_id": None,
            "condition_group_proxy": group,
            "stage1_data_exposure": exposure,
        })

    ids = [row["recording_id"] for row in records]
    if len(records) != 49 or len(set(ids)) != 49:
        raise ValueError("Expected 49 distinct CWRU recordings")
    counts = Counter(row["stage2_class"] for row in records)
    if counts != {None: 4, "inner_race": 13, "ball": 13, "outer_race": 19}:
        raise ValueError(f"Unexpected Stage 2 class distribution: {counts}")
    return records


def audit_local_files(records, repo_root):
    """Check existence and DE variables without loading vibration arrays."""
    from scipy.io import whosmat

    root = Path(repo_root)
    problems = []
    for row in records:
        path = root / row["relative_path"]
        if not path.is_file():
            problems.append(f"{row['recording_id']}: missing {path}")
            continue
        try:
            variables = {name for name, _shape, _kind in whosmat(path)}
        except (OSError, ValueError, NotImplementedError) as error:
            problems.append(f"{row['recording_id']}: unreadable MAT: {error}")
            continue
        key = row["expected_de_signal_key"]
        if key not in variables:
            problems.append(f"{row['recording_id']}: expected {key}; found {sorted(variables)}")
    return problems


def write_csv(records, destination):
    """Write only to an explicit output path. Never overwrite an existing file."""
    destination = Path(destination)
    with destination.open("x", encoding="utf-8", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-files", action="store_true",
                        help="Check each local MAT file and expected DE variable")
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--output", type=Path, help="Optional new CSV output path (no overwrite)")
    args = parser.parse_args(argv)
    records = build_manifest()
    counts = Counter(row["stage2_class"] for row in records)
    print(f"Metadata inventory: {len(records)} recordings")
    print(f"Stage 2 class counts: {dict(counts)}")
    print("Bearing and defect-instance identities: unknown (null)")
    print("No untouched Stage 2 holdout is claimed.")
    if args.check_files:
        problems = audit_local_files(records, args.repo_root)
        for problem in problems:
            print(f"ERROR: {problem}")
        if problems:
            raise SystemExit(f"FAIL: {len(problems)} local file issue(s)")
        print("PASS: 49 MAT files and expected Drive-End variables found")
    if args.output:
        write_csv(records, args.output)
        print(f"Wrote metadata CSV: {args.output}")


if __name__ == "__main__":
    main()
