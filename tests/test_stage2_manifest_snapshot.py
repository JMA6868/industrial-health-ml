"""Check that the committed Stage 2 manifest matches source metadata."""

import csv
from pathlib import Path

from src.stage2_cwru_manifest import FIELDS, build_manifest


def test_committed_stage2_manifest_matches_generator():
    root = Path(__file__).resolve().parents[1]
    source = root / "docs" / "stage2_s2_2_cwru_manifest.csv"
    with source.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        assert reader.fieldnames == list(FIELDS)
        committed = list(reader)

    expected = [
        {key: "" if row[key] is None else str(row[key]) for key in FIELDS}
        for row in build_manifest()
    ]
    assert committed == expected
