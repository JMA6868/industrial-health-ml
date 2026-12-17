"""S2.5.4 fixed exploratory feature ablations; baseline replay must pass."""
import argparse
import hashlib
import json
import warnings
from collections import Counter
from pathlib import Path

import numpy as np
import scipy
import sklearn
from sklearn.metrics import confusion_matrix, f1_score

from src.stage2_ml_baseline import make_model
from src.stage2_split_protocol import CLASSES, STRATEGIES, build_splits
from src.stage2_cwru_manifest import build_manifest
from src.stage2_physics_features import (
    COLUMNS, SETS, T5, TIME_ARCHIVE, TIME_BLOB, TIME_FIELDS,
    index_rows, read_rows, require, schema,
)
from src.stage2_spectral_audit import sha256, write_csv

HASHES = {
    "audit_metadata.csv": "4659bd32ad7d1e04160fa52c64682884638a60e49023ebb7d98c13b2835edf19",
    "features_mixed.csv": "1ba1f49515006505a1d0600be6224ecc87150942ab75f4da16d66d22be0b9a9f",
    "features_nominal.csv": "29ff197835f918695c401b172ccefc6502dbb053c778c8ed9d5498c2cdad4f53",
    "feature_schema.json": "7f7cac0351d0d6a2b682a8a9ca1ab568c1a3dbfb569e974fe31ecbab6a38b075",
    "run_summary.json": "ebd5446318b13af67558c2b61f1ceabc4a029a81c11205a2b164132a04f5cafe",
}
MODELS = ("logistic_regression", "random_forest")
CONFIGS = tuple((name, policy) for name in SETS for policy in
                (("not_applicable",) if name in ("T5", "T4") else ("mixed", "nominal")))
META_FIELDS = ("recording_id", "true_class", "condition_group", "manufacturer",
               "original_condition", "fault_diameter_in", "load_hp", "nominal_rpm",
               "file_rpm", "mixed_rpm", "rpm_source", "mat_sha256")
PREFIX = {"leave_one_load_out": "cross_load", "condition_group_3fold": "condition_group"}
MODEL_SHORT = {"logistic_regression": "lr", "random_forest": "rf"}


def load_inputs(root, feature_dir):
    hashes = {name: sha256(feature_dir / name) for name in HASHES}
    require(hashes == HASHES, "Frozen feature hash mismatch; stop for lineage review")
    require(json.loads((feature_dir / "feature_schema.json").read_text()) ==
            json.loads(json.dumps(schema())), "Feature schema mismatch")
    summary = json.loads((feature_dir / "run_summary.json").read_text())
    require(all(summary["output_hashes"].get(k) == v for k,v in HASHES.items()
                if k != "run_summary.json"), "Summary hash mismatch")
    data = (root / TIME_ARCHIVE).read_bytes()
    blob = hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()
    require(blob == TIME_BLOB, "Frozen S2.4 archive mismatch")
    manifest = {r["recording_id"]:r for r in build_manifest()
                if r["stage2_class"] is not None}
    ids = sorted(manifest)
    require(len(ids) == 45, "Expected 45 fault recordings")
    archive = index_rows(read_rows(root / TIME_ARCHIVE, TIME_FIELDS),
                         lambda r: int(r["recording_id"]), ids)
    meta = index_rows(read_rows(feature_dir / "audit_metadata.csv", META_FIELDS),
                      lambda r: int(r["recording_id"]), ids)
    tables = {}
    for policy in ("mixed","nominal"):
        rows = read_rows(feature_dir / f"features_{policy}.csv", ("recording_id", *COLUMNS))
        require([int(r["recording_id"]) for r in rows] == ids, "Feature ID order mismatch")
        table = {int(r["recording_id"]): {k:float(r[k]) for k in COLUMNS} for r in rows}
        for rid in ids:
            v = np.array(list(table[rid].values()))
            require(np.isfinite(v).all(), "Nonfinite feature")
            require((v[5:] >= -1e-15).all() and (v[5:] <= 1+1e-15).all(), "Invalid spectral fraction")
            require(all(table[rid][k] == float(archive[rid][k]) for k in T5),
                    "T5 archive value mismatch")
        tables[policy] = table
    for rid in ids:
        a, m, r = archive[rid], meta[rid], manifest[rid]
        require(a["stage2_class"] == m["true_class"] == r["stage2_class"]
                and a["condition_group_proxy"] == m["condition_group"] == r["condition_group_proxy"]
                and a["manufacturer"] == m["manufacturer"] == r["manufacturer"]
                and int(a["load_hp"]) == int(m["load_hp"]) == r["load_hp"]
                and a["original_condition"] == m["original_condition"] == r["original_condition"]
                and float(a["fault_diameter_in"]) == float(m["fault_diameter_in"]) == r["fault_diameter_in"],
                f"Metadata mismatch: {rid}")
        if float(m["mixed_rpm"]) == float(m["nominal_rpm"]):
            require(tables["mixed"][rid] == tables["nominal"][rid], "Equal RPM unequal features")
    assignments = {s:build_splits(s) for s in STRATEGIES}
    for strategy, rows in assignments.items():
        for row in rows:
            rid = row["recording_id"]
            archived_fold = int(archive[rid][PREFIX[strategy]+"_fold"])
            require(row["stage2_class"] == archive[rid]["stage2_class"]
                    and (row["role"] == "validation") == (row["fold"] == archived_fold),
                    "Frozen split differs from S2.4 archive")
    return tables, meta, archive, assignments, hashes


def select_features(tables, name, policy, ids):
    require((name,policy) in CONFIGS, "Unregistered feature-policy combination")
    columns = SETS[name]
    table = tables["mixed" if policy == "not_applicable" else policy]
    require(len(columns) == len(set(columns)) and set(columns) <= set(COLUMNS),
            "Invalid predictor allowlist")
    require(len(ids) == len(set(ids)), "Duplicate recording IDs")
    return np.array([[table[rid][k] for k in columns] for rid in ids], dtype=float)


def score(rows):
    y = [r["true_class"] for r in rows]
    pred = [r["predicted_class"] for r in rows]
    cm = confusion_matrix(y, pred, labels=CLASSES)
    out = dict(n_validation=len(rows), n_correct=int(np.trace(cm)),
               accuracy=float(np.mean(np.array(y)==np.array(pred))),
               macro_f1=float(f1_score(y,pred,labels=CLASSES,average="macro",zero_division=0)),
               confusion_matrix=";".join(",".join(map(str,r)) for r in cm))
    for i, cls in enumerate(CLASSES):
        support = int(cm[i].sum())
        out[f"support_{cls}"] = support
        out[f"recall_{cls}"] = float(cm[i,i]/support) if support else ""
    return out


def evaluate_config(tables, assignments, name, policy):
    predictions, metrics, fit_warnings = [], [], []
    for strategy in STRATEGIES:
        rows = assignments[strategy]
        for fold in sorted({r["fold"] for r in rows}):
            train = [r for r in rows if r["fold"] == fold and r["role"] == "train"]
            val = [r for r in rows if r["fold"] == fold and r["role"] == "validation"]
            tr_ids = [r["recording_id"] for r in train]
            va_ids = [r["recording_id"] for r in val]
            require(not set(tr_ids)&set(va_ids), "Train/validation overlap")
            if strategy == "condition_group_3fold":
                require(not {r["condition_group_proxy"] for r in train}
                        & {r["condition_group_proxy"] for r in val}, "Condition group overlap")
            xtr = select_features(tables,name,policy,tr_ids)
            xva = select_features(tables,name,policy,va_ids)
            ytr = [r["stage2_class"] for r in train]
            for model_name in MODELS:
                model = make_model(model_name)
                with warnings.catch_warnings(record=True) as caught:
                    warnings.simplefilter("always")
                    model.fit(xtr, ytr)
                    pred = model.predict(xva)
                    prob = model.predict_proba(xva)
                base = dict(feature_set=name,rpm_policy=policy,strategy=strategy,
                            fold=fold,model=model_name)
                require(set(model.classes_) == set(CLASSES), "Unexpected model class set")
                require(np.isfinite(prob).all() and (prob>=0).all() and
                        np.allclose(prob.sum(axis=1),1), "Invalid predicted probabilities")
                for w in caught:
                    fit_warnings.append(dict(**base,category=w.category.__name__,message=str(w.message)))
                fold_pred = []
                for i,r in enumerate(val):
                    p = dict(**base,recording_id=r["recording_id"],true_class=r["stage2_class"],
                             predicted_class=str(pred[i]),correct=int(pred[i]==r["stage2_class"]))
                    p.update({f"prob_{cls}":float(prob[i,list(model.classes_).index(cls)]) for cls in CLASSES})
                    fold_pred.append(p)
                predictions.extend(fold_pred)
                metrics.append(dict(**base,n_features=len(SETS[name]),n_train=len(train),
                                    **score(fold_pred)))
    for strategy in STRATEGIES:
        for model in MODELS:
            rows = [r for r in predictions if r["strategy"]==strategy and r["model"]==model]
            require(Counter(r["recording_id"] for r in rows) ==
                    Counter({rid:1 for rid in tables["mixed"]}), "OOF coverage mismatch")
    require(len(predictions)==180 and len(metrics)==14,"Wrong configuration output counts")
    return predictions, metrics, fit_warnings


def replay_comparison(predictions, archive):
    require(len(predictions)==180, "Incomplete baseline replay")
    expected = {(rid,s,m) for rid in archive for s in STRATEGIES for m in MODELS}
    got = index_rows(predictions, lambda r:(r["recording_id"],r["strategy"],r["model"]), expected)
    out = []
    for (rid,strategy,model), r in got.items():
        require(r["feature_set"]=="T5" and r["rpm_policy"]=="not_applicable",
                "Not a T5 replay")
        a = archive[rid]
        prefix = PREFIX[strategy]
        require(r["fold"]==int(a[prefix+"_fold"]) and r["true_class"]==a["stage2_class"],
                "Baseline membership mismatch")
        original = a[f"{prefix}_{MODEL_SHORT[model]}_prediction"]
        out.append(dict(strategy=strategy,model=model,fold=r["fold"],recording_id=rid,
                        true_class=r["true_class"],original_prediction=original,
                        replay_prediction=r["predicted_class"],
                        matched=int(original==r["predicted_class"])))
    return out


def pooled_metrics(predictions, configs):
    rows = []
    for name,policy in configs:
        for strategy in STRATEGIES:
            for model in MODELS:
                selected = [r for r in predictions if (r["feature_set"],r["rpm_policy"],
                            r["strategy"],r["model"])==(name,policy,strategy,model)]
                require(len(selected)==45 and len({r["recording_id"] for r in selected})==45,
                        "Invalid pooled coverage")
                rows.append(dict(feature_set=name,rpm_policy=policy,strategy=strategy,
                                 model=model,n_features=len(SETS[name]),**score(selected)))
    return rows


def run(root, feature_dir, output):
    root, feature_dir, output = map(Path,(root,feature_dir,output))
    if output.exists():
        raise FileExistsError(output)
    tables,meta,archive,assignments,hashes = load_inputs(root,feature_dir)
    predictions,metrics,fit_warnings = evaluate_config(tables,assignments,"T5","not_applicable")
    replay = replay_comparison(predictions,archive)
    matches = sum(r["matched"] for r in replay)
    print(f"T5 replay: {matches}/180 predictions matched", flush=True)
    completed = [CONFIGS[0]]
    if matches == 180:
        for name,policy in CONFIGS[1:]:
            p,m,w = evaluate_config(tables,assignments,name,policy)
            predictions.extend(p)
            metrics.extend(m)
            fit_warnings.extend(w)
            completed.append((name,policy))
            print(f"Completed {name} / {policy}",flush=True)
        require(len(predictions)==3240 and len(metrics)==252,"Incomplete full experiment")
    pooled = pooled_metrics(predictions,completed)
    output.mkdir(parents=True,exist_ok=False)
    write_csv(output/"predictions.csv",predictions)
    write_csv(output/"fold_metrics.csv",metrics)
    write_csv(output/"pooled_metrics.csv",pooled)
    write_csv(output/"baseline_replay.csv",replay)
    write_csv(output/"audit_metadata.csv",list(meta.values()))
    (output/"fit_warnings.json").write_text(json.dumps(fit_warnings,indent=2)+"\n")
    config = dict(status="completed" if matches==180 else "baseline_mismatch",
                  baseline_matches=matches, configurations=completed,
                  model_fits=len(metrics),predictions=len(predictions),
                  pooled_rows=len(pooled),numpy=np.__version__,scipy=scipy.__version__,
                  sklearn=sklearn.__version__,input_hashes=hashes,time_archive_blob=TIME_BLOB,
                  warning_count=len(fit_warnings),
                  output_hashes={p.name:sha256(p) for p in sorted(output.iterdir())})
    (output/"run_summary.json").write_text(json.dumps(config,indent=2)+"\n")
    print(f"Wrote {len(predictions)} predictions, {len(metrics)} fold metrics, {len(pooled)} pooled metrics")
    print(f"Output directory: {output}")
    if matches != 180:
        raise SystemExit("Baseline replay mismatch: no other configurations fitted; review saved evidence")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root",type=Path,default=Path(__file__).resolve().parents[1])
    parser.add_argument("--feature-dir",type=Path,required=True)
    parser.add_argument("--output-dir",type=Path,required=True)
    args = parser.parse_args()
    run(args.repo_root,args.feature_dir,args.output_dir)


if __name__ == "__main__":
    main()
