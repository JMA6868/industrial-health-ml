"""Synthetic checks for S2.5.3 feature definitions and failure paths."""
import json

import numpy as np
import pytest

from src.stage2_physics_features import (
    GRID, REGION, COLUMNS, SETS, T5, T4, MODES, ORDERS, SIDE,
    FROZEN_HASHES, RPM_HASH, checked_power, reference_power, common_order_power,
    spectral_features, index_rows, read_rows, check_config, check_hashes,
    schema, run,
)
from src.stage2_spectral_audit import FS, NSEG, OVERLAP, TRIM, BANDS, POLICIES


def test_schema_and_fixed_dimensions():
    assert len(COLUMNS) == len(set(COLUMNS)) == 73
    assert {k: len(v) for k, v in SETS.items()} == {
        "T5": 5, "T4": 4, "R12": 12, "E_low12": 12, "E_high12": 12,
        "E24": 24, "E32": 32, "O24": 24, "R36": 36, "T28": 28}
    assert T4 == tuple(k for k in T5 if k != "std_median")
    assert all(set(v) <= set(COLUMNS) for v in SETS.values())
    assert tuple(s["name"] for s in schema()["columns"]) == COLUMNS
    assert not schema()["record_id_is_predictor"]


def test_reference_inclusive_boundaries():
    p = np.zeros_like(GRID)
    # 1800 RPM = 30 Hz; 1x half-width=1 Hz, inclusive edges.
    p[np.isin(GRID, [28.5, 29, 30, 31, 31.5])] = 1
    p[0] = 100  # excluded DC
    p[GRID == 501] = 100  # outside reference denominator
    assert reference_power(p, 1800, {"shaft": 1})["shaft"] == pytest.approx(.6)


def test_sideband_centers():
    assert list(SIDE.values()) == pytest.approx([
        ORDERS["BSF"]-ORDERS["FTF"], ORDERS["BSF"]+ORDERS["FTF"],
        ORDERS["BDF_2BSF"]-ORDERS["FTF"], ORDERS["BDF_2BSF"]+ORDERS["FTF"]])
    p = np.zeros_like(GRID)
    p[GRID == 83] = 4  # BSF + FTF near 82.65 Hz at 1800 RPM
    vals = reference_power(p, 1800, SIDE)
    assert vals["BSF_plus_FTF"] == 1
    assert vals["BSF_minus_FTF"] == 0


def test_common_orders_no_double_count_and_tail_denominator():
    p = np.zeros_like(GRID)
    p[np.isin(GRID, [.5,30,60,330,360,400])] = 1
    p[0] = 100
    bins = common_order_power(p, 1800)
    assert bins[0] == pytest.approx(1/6)
    assert bins[1] == pytest.approx(1/6)
    assert bins[2] == pytest.approx(1/6)
    assert bins[11] == pytest.approx(2/6)
    assert sum(bins) == pytest.approx(5/6)


def test_feature_gain_invariance_and_equal_speed():
    rng = np.random.default_rng(42)
    p = rng.uniform(.1, 1, size=(3, len(GRID)))
    a = spectral_features(p, 1797)
    b = spectral_features(p * np.array([3, 25, .125])[:,None], 1797)
    assert tuple(a) == COLUMNS[5:]
    np.testing.assert_allclose(list(a.values()), list(b.values()), rtol=1e-12)
    assert spectral_features(p, 1797) == a
    assert spectral_features(p, 1730) != a


@pytest.mark.parametrize("bad", [np.zeros_like(GRID), -np.ones_like(GRID),
    np.full_like(GRID, np.nan), np.full_like(GRID, np.inf), np.ones(3)])
def test_bad_psd(bad):
    with pytest.raises(ValueError):
        checked_power(bad)


@pytest.mark.parametrize("speed", [0, -1, np.inf, np.nan])
def test_bad_speed(speed):
    with pytest.raises(ValueError):
        spectral_features(np.ones((3,len(GRID))), speed)


def test_bad_shape():
    with pytest.raises(ValueError):
        spectral_features(np.ones((2,len(GRID))), 1800)


def test_missing_and_duplicate_keys():
    rows = [{"id": 1}, {"id": 2}]
    assert set(index_rows(rows, lambda r: r["id"], [1,2])) == {1,2}
    with pytest.raises(ValueError, match="Duplicate"):
        index_rows(rows + rows[:1], lambda r: r["id"], [1,2])
    with pytest.raises(ValueError, match="Missing"):
        index_rows(rows[:1], lambda r: r["id"], [1,2])


def test_csv_schema_and_malformed_rows(tmp_path):
    path = tmp_path / "x.csv"
    path.write_text("id,value\n1,2\n")
    assert read_rows(path, ("id","value")) == [{"id":"1","value":"2"}]
    with pytest.raises(ValueError, match="Schema"):
        read_rows(path, ("value","id"))
    path.write_text("id,value\n1\n")
    with pytest.raises(ValueError, match="Malformed"):
        read_rows(path, ("id","value"))


def test_config_mismatch():
    cfg = dict(fs=FS, nperseg=NSEG, noverlap=OVERLAP, trim_each_end=TRIM,
        bands={k:list(v) for k,v in BANDS.items()}, orders=ORDERS,
        policies=list(POLICIES), rpm_inventory_sha256=RPM_HASH, numpy="test", scipy="test")
    check_config(cfg)
    with pytest.raises(ValueError):
        check_config(dict(cfg, nperseg=1200))


def test_unverified_evidence_refused(tmp_path):
    for name in FROZEN_HASHES:
        (tmp_path / name).write_bytes(b"not frozen evidence")
    with pytest.raises(ValueError, match="hash mismatch"):
        check_hashes(tmp_path, tmp_path)


def test_never_overwrite(tmp_path):
    with pytest.raises(FileExistsError):
        run(tmp_path, tmp_path, tmp_path)
