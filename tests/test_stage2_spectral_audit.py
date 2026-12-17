"""Synthetic-only checks of S2.5.2 spectrum and RPM handling."""
import csv

import numpy as np
import pytest

from src.stage2_spectral_audit import (
    FS, NSEG, TRIM, MODES, INVENTORY, spectra, band_summary,
    read_inventory, positive,
)


def test_raw_shaft_and_envelope_modulation():
    t = np.arange(3 * FS) / FS
    x = np.sin(2 * np.pi * 30 * t)
    x += (1 + .5 * np.cos(2 * np.pi * 120 * t)) * np.cos(2 * np.pi * 2000 * t)
    x += (1 + .3 * np.cos(2 * np.pi * 150 * t)) * np.cos(2 * np.pi * 4000 * t)
    f, p = spectra(x)
    assert tuple(p) == MODES
    assert len(f) == NSEG // 2 + 1
    assert f[1] - f[0] == .5
    assert f[-1] == FS / 2
    for mode, target in (("raw", 30), ("env_1k_3k", 120), ("env_3k_5k", 150)):
        peak, height, fraction = band_summary(f, p[mode], target, 2.)
        assert peak == pytest.approx(target, abs=.5)
        assert height > 0
        assert .8 < fraction <= 1.


def test_scale_changes_psd_not_relative_band_power():
    t = np.arange(3 * FS) / FS
    x = (1 + .4 * np.cos(2*np.pi*100*t)) * np.cos(2*np.pi*2000*t)
    x += np.sin(2*np.pi*30*t)
    x += (1 + .3 * np.cos(2*np.pi*150*t)) * np.cos(2*np.pi*4000*t)
    f, a = spectra(x)
    _, b = spectra(5*x)
    for mode in MODES:
        np.testing.assert_allclose(b[mode], 25*a[mode], rtol=1e-7, atol=1e-12)
        target = {"raw": 30, "env_1k_3k": 100, "env_3k_5k": 150}[mode]
        assert band_summary(f, a[mode], target, 2)[2] == pytest.approx(
            band_summary(f, b[mode], target, 2)[2], abs=1e-8)


@pytest.mark.parametrize("x", [
    np.zeros(NSEG + 2*TRIM),
    np.ones(NSEG + 2*TRIM),
    np.zeros(NSEG),
    np.full(NSEG + 2*TRIM, np.nan),
    np.zeros((NSEG + 2*TRIM, 1)),
])
def test_invalid_signal(x):
    with pytest.raises(ValueError):
        spectra(x)


@pytest.mark.parametrize("value", [0, -1, "nan", "inf", ""])
def test_invalid_rpm(value):
    with pytest.raises(ValueError):
        positive(value)


def test_inventory_keeps_missing_value_and_explicit_fallback(tmp_path):
    path = tmp_path / INVENTORY
    path.parent.mkdir(parents=True)
    fields = ("recording_id", "manufacturer", "load_hp", "approx_rpm",
              "de_key", "de_present", "rpm_candidates", "matched_rpm_key",
              "file_rpm", "delta_rpm", "status")
    rows = [
        (105, "SKF", 0, 1797, "X105_DE_time", 1, "X105RPM", "X105RPM",
         1796, -1, "file_reported_scalar"),
        (3001, "NTN", 0, 1797, "X056_DE_time", 1, "", "", "", "", "missing_rpm"),
    ]
    with path.open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(fields)
        writer.writerows(rows)
    manifest = [dict(recording_id=row[0], manufacturer=row[1], load_hp=row[2],
                     approx_rpm=row[3], expected_de_signal_key=row[4]) for row in rows]
    speeds = read_inventory(tmp_path, manifest)
    assert speeds[105] == (1797., 1796., 1796., "file_reported_scalar")
    assert speeds[3001] == (1797., None, 1797., "nominal_load_fallback")
    with pytest.raises(ValueError):
        read_inventory(tmp_path, manifest[:1])
