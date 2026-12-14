"""Deterministic, exploratory Stage 2 recording-level split protocols.

No Stage 2 split is an untouched holdout or a verified bearing-independent split.
Never divide overlapping windows across roles. Stage 1 v1.0 is unchanged.
"""

import argparse
import csv
from collections import Counter, defaultdict
from pathlib import Path

from src.stage2_cwru_manifest import build_manifest

STRATEGIES = ("leave_one_load_out", "condition_group_3fold")
CLASSES = ("inner_race", "ball", "outer_race")
FIELDS = ("strategy", "fold", "role", "recording_id", "stage2_class",
          "load_hp", "condition_group_proxy")


def _faults(records):
    """Reject ambiguous, duplicate, or missing-class input before splitting."""
    ids = [row["recording_id"] for row in records]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate recording IDs")
    faults = [row for row in records if row["stage2_class"] is not None]
    if len(faults) != 45 or set(row["stage2_class"] for row in faults) != set(CLASSES):
        raise ValueError("Expected 45 known three-class fault recordings")
    if any(not row["condition_group_proxy"] for row in faults):
        raise ValueError("Missing condition-group proxy")
    if any(row["load_hp"] not in (0, 1, 2, 3) for row in faults):
        raise ValueError("Unexpected motor load")
    return sorted(faults, key=lambda row: row["recording_id"])


def _proxy_fold_assignment(faults):
    """Balance each class across three folds without splitting proxy groups.

    This deterministic greedy assignment is fixed in advance. The proxy is
    class + fault condition/orientation + diameter, NOT physical bearing ID.
    """
    groups = defaultdict(list)
    for row in faults:
        key = row["condition_group_proxy"]
        groups[key].append(row)
    fold_by_group = {}
    for cls in CLASSES:
        cls_groups = [(key, members) for key, members in groups.items()
                      if members[0]["stage2_class"] == cls]
        if len(cls_groups) < 3:
            raise ValueError(f"Not enough condition groups for {cls}")
        sizes = [0, 0, 0]
        for key, members in sorted(cls_groups, key=lambda x: (-len(x[1]), x[0])):
            if any(m["stage2_class"] != cls for m in members):
                raise ValueError(f"Proxy group mixes classes: {key}")
            fold = min(range(3), key=lambda index: (sizes[index], index))
            fold_by_group[key] = fold
            sizes[fold] += len(members)
    return fold_by_group


def build_splits(strategy, records=None):
    """Generate every training/validation membership, in stable order."""
    if strategy not in STRATEGIES:
        raise ValueError(f"Unsupported split strategy: {strategy}")
    faults = _faults(build_manifest() if records is None else records)
    groups = _proxy_fold_assignment(faults) if strategy == "condition_group_3fold" else {}
    folds = range(4) if strategy == "leave_one_load_out" else range(3)
    membership = []
    for fold in folds:
        for row in faults:
            validation = (
                row["load_hp"] == fold
                if strategy == "leave_one_load_out"
                else groups[row["condition_group_proxy"]] == fold
            )
            membership.append({
                "strategy": strategy,
                "fold": fold,
                "role": "validation" if validation else "train",
                "recording_id": row["recording_id"],
                "stage2_class": row["stage2_class"],
                "load_hp": row["load_hp"],
                "condition_group_proxy": row["condition_group_proxy"],
            })
    validate_splits(membership, faults, strategy)
    return membership


def validate_splits(membership, faults, strategy):
    """Enforce exact membership, all classes, and held-out group isolation."""
    total = 4 if strategy == "leave_one_load_out" else 3
    ids = {r["recording_id"] for r in faults}
    validations = Counter()
    for fold in range(total):
        fold_rows = [r for r in membership if r["fold"] == fold]
        if len(fold_rows) != len(faults):
            raise ValueError(f"Missing fold memberships: {fold}")
        if {r["recording_id"] for r in fold_rows} != ids:
            raise ValueError(f"Incorrect recording IDs: {fold}")
        if len({r["recording_id"] for r in fold_rows}) != len(faults):
            raise ValueError(f"Duplicate recording in fold: {fold}")
        train = [r for r in fold_rows if r["role"] == "train"]
        val = [r for r in fold_rows if r["role"] == "validation"]
        if {r["stage2_class"] for r in train} != set(CLASSES):
            raise ValueError(f"Train is missing a diagnosis class: {fold}")
        if {r["stage2_class"] for r in val} != set(CLASSES):
            raise ValueError(f"Validation is missing a diagnosis class: {fold}")
        if {r["recording_id"] for r in train} & {r["recording_id"] for r in val}:
            raise ValueError(f"Recording leaked across roles: {fold}")
        if strategy == "condition_group_3fold":
            train_groups = {r["condition_group_proxy"] for r in train}
            val_groups = {r["condition_group_proxy"] for r in val}
            if train_groups & val_groups:
                raise ValueError(f"Condition proxy leaked across roles: {fold}")
        for r in val:
            validations[r["recording_id"]] += 1
    if set(validations) != ids or any(n != 1 for n in validations.values()):
        raise ValueError("Every fault recording must be validated exactly once")
    if len(membership) != total * len(faults):
        raise ValueError("Unexpected total membership count")


def write_splits(membership, path):
    """Refuse to overwrite results or change the source data in place."""
    with Path(path).open("x", encoding="utf-8", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(membership)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--strategy", required=True, choices=STRATEGIES)
    parser.add_argument("--output", type=Path, help="Optional NEW output CSV path")
    args = parser.parse_args(argv)
    rows = build_splits(args.strategy)
    for fold in sorted({r["fold"] for r in rows}):
        train = [r for r in rows if r["fold"] == fold and r["role"] == "train"]
        val = [r for r in rows if r["fold"] == fold and r["role"] == "validation"]
        supports = {cls: sum(r["stage2_class"] == cls for r in val) for cls in CLASSES}
        print(f"Fold {fold}: train={len(train)} validation={len(val)} validation_support={supports}")
    print("EXPLORATORY ONLY: no untouched holdout or proven bearing independence.")
    if args.output:
        write_splits(rows, args.output)
        print(f"Wrote {len(rows)} membership rows to {args.output}")


if __name__ == "__main__":
    main()
