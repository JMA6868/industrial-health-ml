"""Tests for the Stage 1 command-line demonstration."""

import sys
from unittest.mock import patch

import pytest

import demo_stage1


def run_demo(monkeypatch, capsys, recording_id, detected):
    monkeypatch.setattr(
        sys,
        "argv",
        ["demo_stage1.py", "--recording", str(recording_id)],
    )

    result = {
        "recording_id": recording_id,
        "total_windows": 100,
        "anomalous_windows": 100 if detected else 0,
        "anomaly_rate": 1.0 if detected else 0.0,
        "detected": detected,
    }

    with patch.object(
        demo_stage1,
        "calibrate_harmonized_rms_threshold",
        return_value=demo_stage1.FROZEN_RMS_THRESHOLD,
    ), patch.object(
        demo_stage1,
        "evaluate_rms_recording",
        return_value=result,
    ) as evaluation:
        demo_stage1.main()

    evaluation.assert_called_once_with(
        recording_id,
        demo_stage1.FROZEN_RMS_THRESHOLD,
    )

    return capsys.readouterr().out


def test_fault_recording(monkeypatch, capsys):
    output = run_demo(monkeypatch, capsys, 108, True)
    assert "Stage 1 decision: ABNORMAL" in output
    assert "Anomaly rate: 100.0000%" in output


def test_normal_recording(monkeypatch, capsys):
    output = run_demo(monkeypatch, capsys, 100, False)
    assert "Stage 1 decision: NORMAL" in output
    assert "Anomaly rate: 0.0000%" in output


def test_frozen_threshold_mismatch(monkeypatch):
    monkeypatch.setattr(
        sys,
        "argv",
        ["demo_stage1.py", "--recording", "108"],
    )

    with patch.object(
        demo_stage1,
        "calibrate_harmonized_rms_threshold",
        return_value=0.20,
    ), patch.object(
        demo_stage1,
        "evaluate_rms_recording",
    ) as evaluation:
        with pytest.raises(RuntimeError, match="frozen"):
            demo_stage1.main()

    evaluation.assert_not_called()


def test_default_recording(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["demo_stage1.py"])

    result = {
        "recording_id": 108,
        "total_windows": 100,
        "anomalous_windows": 100,
        "anomaly_rate": 1.0,
        "detected": True,
    }

    with patch.object(
        demo_stage1,
        "calibrate_harmonized_rms_threshold",
        return_value=demo_stage1.FROZEN_RMS_THRESHOLD,
    ), patch.object(
        demo_stage1,
        "evaluate_rms_recording",
        return_value=result,
    ) as evaluation:
        demo_stage1.main()

    evaluation.assert_called_once_with(
        108,
        demo_stage1.FROZEN_RMS_THRESHOLD,
    )
    assert "Stage 1 decision: ABNORMAL" in capsys.readouterr().out


def test_research_disclaimer(monkeypatch, capsys):
    output = run_demo(monkeypatch, capsys, 108, True)
    assert "previously examined CWRU data" in output
    assert "Not an independent validation" in output
