"""Tests for exploratory Stage 2 split membership and leakage guards."""

import csv
from collections import Counter
from pathlib import Path

import pytest

from src.stage2_cwru_manifest import build_manifest
from src.stage2_split_protocol import (
    CLASSES, FIELDS, STRATEGIES, build_splits, validate_splits, write_splits,
)


@pytest.mark.parametrize("strategy,fold_count", [
    ("leave_one_load_out", 4), ("condition_group_3fold", 3),
])
def test_split_is_deterministic_class_complete_and_recording_disjoint(strategy, fold_count):
    actual = build_splits(strategy)
    assert actual == build_splits(strategy)
    assert len(actual) == 45 * fold_count
    for fold in range(fold_count):
        sub = [r for r in actual if r["fold"] == fold]
        train = [r for r in sub if r["role"] == "train"]
        val = [r for r in sub if r["role"] == "validation"]
        assert {r["stage2_class"] for r in train} == set(CLASSES)
        assert {r["stage2_class"] for r in val} == set(CLASSES)
        assert {r["recording_id"] for r in train}.isdisjoint(
            {r["recording_id"] for r in val}
        )
        if strategy == "condition_group_3fold":
            assert {r["condition_group_proxy"] for r in train}.isdisjoint(
                {r["condition_group_proxy"] for r in val}
            )
        else:
            assert all(r["load_hp"] == fold for r in val)
            assert all(r["load_hp"] != fold for r in train)
    counts = Counter(r["recording_id"] for r in actual if r["role"] == "validation")
    assert len(counts) == 45
    assert set(counts.values()) == {1}


def test_normal_recordings_are_not_in_diagnosis_splits():
    for strategy in STRATEGIES:
        ids = {r["recording_id"] for r in build_splits(strategy)}
        assert ids.isdisjoint({97, 98, 99, 100})


def test_reject_duplicate_recording_ids_and_missing_groups():
    records = build_manifest()
    with pytest.raises(ValueError, match="Duplicate recording"):
        build_splits("leave_one_load_out", records=records + [records[-1]])
    corrupt = [dict(row) for row in records]
    next(row for row in corrupt if row["stage2_class"] is not None)[
        "condition_group_proxy"] = None
    with pytest.raises(ValueError, match="Missing condition-group proxy"):
        build_splits("condition_group_3fold", records=corrupt)


def test_reject_group_leakage_even_when_recordings_are_disjoint():
    rows = build_splits("condition_group_3fold")
    tampered = [dict(r) for r in rows]
    train = next(r for r in tampered if r["fold"] == 0 and r["role"] == "train")
    val = next(r for r in tampered if r["fold"] == 0 and r["role"] == "validation")
    train["condition_group_proxy"] = val["condition_group_proxy"]
    with pytest.raises(ValueError, match="Condition proxy leaked"):
        validate_splits(tampered, [r for r in build_manifest() if r["stage2_class"]], "condition_group_3fold")


@pytest.mark.parametrize("strategy", STRATEGIES)
def test_csv_snapshot_matches_generator(strategy):
    root = Path(__file__).resolve().parents[1]
    snapshot = root / "docs" / f"stage2_s2_3_{strategy}_splits.csv"
    with snapshot.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        assert reader.fieldnames == list(FIELDS)
        actual = list(reader)
    expected = [
        {name: str(row[name]) for name in FIELDS} for row in build_splits(strategy)
    ]
    assert actual == expected


def test_csv_writer_never_overwrites(tmp_path):
    output = tmp_path / "splits.csv"
    rows = build_splits("leave_one_load_out")
    write_splits(rows, output)
    assert len(output.read_text(encoding="utf-8").splitlines()) == len(rows) + 1
    with pytest.raises(FileExistsError):
        write_splits(rows, output)
