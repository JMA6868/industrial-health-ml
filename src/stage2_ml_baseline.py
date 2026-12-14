"""S2.4 exploratory, recording-level CWRU fault classification baselines.

Use only predeclared S2.3 folds; never train on validation recordings.
No independent physical-bearing or untouched-holdout claim is warranted.
"""

import argparse
import csv
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.stats import kurtosis
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, f1_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from src.cwru_loader import load_cwru_de_signal
from src.stage2_cwru_manifest import build_manifest
from src.stage2_split_protocol import CLASSES, STRATEGIES, build_splits

WINDOW_SIZE = 1200
WINDOW_STEP = 600
FEATURE_NAMES = ("rms_median", "std_median", "kurtosis_median",
                 "crest_median", "rms_iqr")
PREDICTION_FIELDS = ("strategy", "fold", "model", "recording_id",
                     "true_class", "predicted_class", "correct")
METRIC_FIELDS = ("strategy", "fold", "model", "n_train", "n_validation",
                 "macro_f1", "accuracy", "confusion_matrix")


def extract_recording_features(values):
    """Summarize fixed 1200/600 overlapping windows as ONE recording.

    All window summaries stay within their original recording.
    No learned transforms or normalization are fitted here.
    """
    values = np.asarray(values, dtype=np.float64)
    if values.ndim != 1 or len(values) < WINDOW_SIZE:
        raise ValueError("Expected a 1D vibration signal of >= 1200 samples")
    if not np.isfinite(values).all():
        raise ValueError("Nonfinite vibration values")
    rms, std, kurt, crest = [], [], [], []
    for start in range(0, len(values) - WINDOW_SIZE + 1, WINDOW_STEP):
        w = values[start:start + WINDOW_SIZE]
        wrms = float(np.sqrt(np.mean(w * w)))
        wstd = float(np.std(w))
        rms.append(wrms)
        std.append(wstd)
        # Constant windows have undefined standardized moments; explicitly
        # use zero for their excess kurtosis, instead of introducing NaN.
        kurt.append(float(kurtosis(w, fisher=True, bias=True))
                    if wstd > 1e-12 else 0.0)
        crest.append(float(np.max(np.abs(w)) / wrms)
                     if wrms > 1e-12 else 0.0)
    a = np.asarray(rms)
    features = np.asarray((
        np.median(a), np.median(std), np.median(kurt),
        np.median(crest), np.percentile(a, 75) - np.percentile(a, 25),
    ), dtype=np.float64)
    if not np.isfinite(features).all():
        raise ValueError("Nonfinite recording feature")
    return features


def make_model(name):
    """Fixed choices; no tuning against validation folds."""
    if name == "logistic_regression":
        return make_pipeline(
            StandardScaler(),
            LogisticRegression(C=1.0, max_iter=2000, random_state=42),
        )
    if name == "random_forest":
        return RandomForestClassifier(
            n_estimators=200, max_depth=5, min_samples_leaf=2,
            random_state=42, n_jobs=1,
        )
    raise ValueError(f"Unknown model: {name}")


def load_features(repo_root):
    """Only 45 faulty CWRU DE recordings; do not touch Normal samples."""
    rows = [r for r in build_manifest() if r["stage2_class"] is not None]
    root = Path(repo_root)
    output = {}
    for r in rows:
        path = root / r["relative_path"]
        signal = load_cwru_de_signal(path)
        output[r["recording_id"]] = extract_recording_features(signal)
    if len(output) != 45:
        raise ValueError("Expected 45 distinct fault feature vectors")
    return output


def evaluate(features, strategy):
    """Evaluate deterministic S2.3 folds, one vote per recording."""
    if strategy not in STRATEGIES:
        raise ValueError(f"Unknown strategy: {strategy}")
    assignments = build_splits(strategy)
    known_ids = {r["recording_id"] for r in assignments}
    if set(features) != known_ids:
        raise ValueError("Recording features do not match frozen split IDs")
    if any(np.asarray(v).shape != (len(FEATURE_NAMES),)
           or not np.isfinite(v).all() for v in features.values()):
        raise ValueError("Invalid feature dimensions or values")
    predictions, metrics = [], []
    for fold in sorted({r["fold"] for r in assignments}):
        fold_rows = [r for r in assignments if r["fold"] == fold]
        train = [r for r in fold_rows if r["role"] == "train"]
        val = [r for r in fold_rows if r["role"] == "validation"]
        assert not ({r["recording_id"] for r in train} &
                    {r["recording_id"] for r in val})
        x_train = np.stack([features[r["recording_id"]] for r in train])
        y_train = [r["stage2_class"] for r in train]
        x_val = np.stack([features[r["recording_id"]] for r in val])
        y_val = [r["stage2_class"] for r in val]
        for model_name in ("logistic_regression", "random_forest"):
            model = make_model(model_name)
            model.fit(x_train, y_train)
            predicted = model.predict(x_val)
            for r, label in zip(val, predicted):
                predictions.append({
                    "strategy": strategy, "fold": fold, "model": model_name,
                    "recording_id": r["recording_id"],
                    "true_class": r["stage2_class"],
                    "predicted_class": str(label),
                    "correct": int(label == r["stage2_class"]),
                })
            cm = confusion_matrix(y_val, predicted, labels=CLASSES)
            metrics.append({
                "strategy": strategy, "fold": fold, "model": model_name,
                "n_train": len(train), "n_validation": len(val),
                "macro_f1": float(f1_score(y_val, predicted, labels=CLASSES,
                                            average="macro", zero_division=0)),
                "accuracy": float(np.mean(np.asarray(predicted) == y_val)),
                "confusion_matrix": ";".join(",".join(map(str, row)) for row in cm),
            })
    for model_name in ("logistic_regression", "random_forest"):
        counts = Counter(r["recording_id"] for r in predictions
                         if r["model"] == model_name)
        if len(counts) != 45 or set(counts.values()) != {1}:
            raise ValueError("Validation must occur exactly once per recording")
    return predictions, metrics


def write_csv(rows, path, columns):
    """Explicit new output only, never silently overwrite research results."""
    with Path(path).open("x", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path,
                        default=Path(__file__).resolve().parents[1])
    parser.add_argument("--strategy", choices=STRATEGIES + ("both",),
                        default="both")
    parser.add_argument("--output-prefix", type=Path,
                        help="Optional prefix for NEW predictions/metrics CSV files")
    args = parser.parse_args(argv)
    data = load_features(args.repo_root)
    predictions, metrics = [], []
    strategies = STRATEGIES if args.strategy == "both" else (args.strategy,)
    for strategy in strategies:
        p, m = evaluate(data, strategy)
        predictions.extend(p)
        metrics.extend(m)
    for row in metrics:
        print(f"{row['strategy']} fold={row['fold']} {row['model']}: "
              f"n={row['n_validation']} macro_f1={row['macro_f1']:.4f} "
              f"accuracy={row['accuracy']:.4f} cm={row['confusion_matrix']}")
    print("EXPLORATORY: no untouched holdout or proven physical-bearing independence.")
    if args.output_prefix is not None:
        prefix = str(args.output_prefix)
        write_csv(predictions, prefix + "_predictions.csv", PREDICTION_FIELDS)
        write_csv(metrics, prefix + "_metrics.csv", METRIC_FIELDS)
        print(f"Wrote {len(predictions)} predictions and {len(metrics)} fold metrics.")


if __name__ == "__main__":
    main()
