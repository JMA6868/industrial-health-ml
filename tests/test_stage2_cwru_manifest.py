"""Metadata-only tests for the Stage 2 CWRU manifest."""

from collections import Counter
from pathlib import Path

import pytest

from src.stage2_cwru_manifest import (
    FIELDS,
    audit_local_files,
    build_manifest,
    expected_de_signal_key,
    write_csv,
)


def test_manifest_has_expected_recordings_and_classes():
    rows = build_manifest()
    assert len(rows) == 49
    assert len({row["recording_id"] for row in rows}) == 49
    assert [row["recording_id"] for row in rows] == sorted(
        row["recording_id"] for row in rows
    )
    counts = Counter(row["stage2_class"] for row in rows)
    assert counts == {
        None: 4,
        "inner_race": 13,
        "ball": 13,
        "outer_race": 19,
    }


def test_manifest_fault_diameters_and_orientations():
    rows = build_manifest()
    faults = [row for row in rows if row["label"] == 1]
    assert Counter(row["fault_diameter_in"] for row in faults) == {
        0.007: 14,
        0.014: 3,
        0.021: 20,
        0.028: 8,
    }
    orientations = Counter(
        row["outer_race_position"]
        for row in faults if row["stage2_class"] == "outer_race"
    )
    assert orientations == {"6": 9, "3": 5, "12": 5}


def test_manifest_provenance_and_null_identity():
    rows = build_manifest()
    for row in rows:
        assert set(row) == set(FIELDS)
        assert row["bearing_id"] is None
        assert row["defect_instance_id"] is None
        assert row["source_url"].startswith("https://engineering.case.edu/")
        assert "stage1_" in row["stage1_data_exposure"]
        if row["stage2_class"] is None:
            assert row["source_rate_hz"] == 48000
            assert row["manufacturer"] is None
            assert row["condition_group_proxy"] is None
        else:
            assert row["source_rate_hz"] == 12000
            assert row["condition_group_proxy"] is not None
            if row["fault_diameter_in"] == 0.028:
                assert row["manufacturer"] == "NTN"
                assert row["fault_depth_in"] in (0.050, 0.150)
            else:
                assert row["manufacturer"] == "SKF"
                assert row["fault_depth_in"] == 0.011


def test_signal_name_exceptions_and_normal_99():
    assert expected_de_signal_key(99) == "X099_DE_time"
    assert expected_de_signal_key(3001) == "X056_DE_time"
    assert expected_de_signal_key(3004) == "X059_DE_time"
    assert expected_de_signal_key(3005) == "X048_DE_time"
    assert expected_de_signal_key(3008) == "X051_DE_time"


def test_local_audit_reports_missing_files(tmp_path):
    rows = [build_manifest()[0]]
    problems = audit_local_files(rows, tmp_path)
    assert len(problems) == 1
    assert "missing" in problems[0]


def test_local_audit_checks_expected_variable(tmp_path, monkeypatch):
    from scipy import io

    row = build_manifest()[0]
    path = tmp_path / row["relative_path"]
    path.parent.mkdir(parents=True)
    path.write_bytes(b"placeholder")

    monkeypatch.setattr(
        io,
        "whosmat",
        lambda _path: [("X999_DE_time", (10, 1), "double")],
    )
    problems = audit_local_files([row], tmp_path)
    assert len(problems) == 1
    assert row["expected_de_signal_key"] in problems[0]

    monkeypatch.setattr(
        io,
        "whosmat",
        lambda _path: [(row["expected_de_signal_key"], (10, 1), "double")],
    )
    assert audit_local_files([row], tmp_path) == []


def test_csv_output_is_explicit_and_non_overwriting(tmp_path):
    rows = build_manifest()
    output = tmp_path / "stage2_manifest.csv"
    write_csv(rows, output)
    assert output.is_file()
    text = output.read_text(encoding="utf-8")
    assert "recording_id,relative_path,stage2_class" in text
    assert text.count("\n") == 50  # header + 49 data rows
    with pytest.raises(FileExistsError):
        write_csv(rows, output)
