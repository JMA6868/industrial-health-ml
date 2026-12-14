"""S2.4 tests: one vote per recording, predeclared folds and no fit leakage."""

from collections import Counter

import numpy as np
import pytest

from src.stage2_cwru_manifest import build_manifest
from src.stage2_ml_baseline import (
    FEATURE_NAMES, WINDOW_SIZE, WINDOW_STEP, evaluate,
    extract_recording_features, make_model, write_csv,
)
from src.stage2_split_protocol import CLASSES, STRATEGIES


def synthetic_recording_features():
    """Small data-free fixtures, not empirical CWRU performance."""
    rows = [r for r in build_manifest() if r["stage2_class"] is not None]
    offsets = {"inner_race": 0., "ball": 1., "outer_race": 2.}
    return {
        r["recording_id"]: np.array([
            offsets[r["stage2_class"]] + r["load_hp"] / 50,
            offsets[r["stage2_class"]] * 0.7 + .1,
            offsets[r["stage2_class"]] + .4,
            1 + offsets[r["stage2_class"]] / 4,
            .01 + r["load_hp"] / 1000,
        ])
        for r in rows
    }


def test_fixed_feature_window_size_and_valid_zero_signal():
    values = np.zeros(WINDOW_SIZE + WINDOW_STEP, dtype=float)
    result = extract_recording_features(values)
    assert result.shape == (len(FEATURE_NAMES),)
    assert np.isfinite(result).all()
    assert result.tolist() == [0.0] * len(FEATURE_NAMES)


def test_rms_and_std_are_per_recording_not_per_window_samples():
    values = np.full(WINDOW_SIZE + WINDOW_STEP, 2.0)
    actual = extract_recording_features(values)
    assert actual[0] == pytest.approx(2.0)
    assert actual[1] == pytest.approx(0.0)
    assert actual[2] == pytest.approx(0.0)
    assert actual[3] == pytest.approx(1.0)


@pytest.mark.parametrize("bad", [[], [1.0] * 1199, [float("nan")] * 1200])
def test_reject_invalid_signals(bad):
    with pytest.raises(ValueError):
        extract_recording_features(bad)


def test_models_are_distinct_fixed_estimators():
    assert "LogisticRegression" in repr(make_model("logistic_regression"))
    assert "RandomForestClassifier" in repr(make_model("random_forest"))
    with pytest.raises(ValueError):
        make_model("unapproved_model")


@pytest.mark.parametrize("strategy,folds", [
    ("leave_one_load_out", 4), ("condition_group_3fold", 3),
])
def test_cv_records_once_per_model_and_keeps_three_classes(strategy, folds):
    data = synthetic_recording_features()
    predictions, metrics = evaluate(data, strategy)
    assert len(predictions) == 45 * 2
    assert len(metrics) == folds * 2
    for model in ("logistic_regression", "random_forest"):
        subset = [r for r in predictions if r["model"] == model]
        assert len({r["recording_id"] for r in subset}) == 45
        assert set(Counter(r["recording_id"] for r in subset).values()) == {1}
        assert {r["true_class"] for r in subset} == set(CLASSES)
        assert {r["predicted_class"] for r in subset} <= set(CLASSES)
    assert all(0 <= r["macro_f1"] <= 1 for r in metrics)
    assert all(0 <= r["accuracy"] <= 1 for r in metrics)


def test_missing_or_nonfinite_recording_is_rejected():
    data = synthetic_recording_features()
    del data[next(iter(data))]
    with pytest.raises(ValueError, match="do not match"):
        evaluate(data, STRATEGIES[0])
    data = synthetic_recording_features()
    data[next(iter(data))][0] = float("inf")
    with pytest.raises(ValueError, match="Invalid feature"):
        evaluate(data, STRATEGIES[0])


def test_predictions_writer_does_not_overwrite(tmp_path):
    destination = tmp_path / "recordings.csv"
    write_csv([{"x": 1}], destination, ("x",))
    assert destination.read_text(encoding="utf-8") == "x\n1\n"
    with pytest.raises(FileExistsError):
        write_csv([{"x": 2}], destination, ("x",))

