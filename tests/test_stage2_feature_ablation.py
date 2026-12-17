"""Data-free tests of fixed configuration, leakage guards and replay gate."""
import json

import numpy as np
import pytest

from src import stage2_feature_ablation as ab
from src.stage2_cwru_manifest import build_manifest
from src.stage2_split_protocol import build_splits
from src.stage2_ml_baseline import make_model


def fixture_inputs():
    records = [r for r in build_manifest() if r["stage2_class"] is not None]
    ids = sorted(r["recording_id"] for r in records)
    table = {rid: {name: float(i+rid) for i,name in enumerate(ab.COLUMNS)} for rid in ids}
    tables = {"mixed": table, "nominal": table}
    assignments = {s: build_splits(s) for s in ab.STRATEGIES}
    archive = {r["recording_id"]: {"stage2_class":r["stage2_class"]} for r in records}
    for strategy, rows in assignments.items():
        for r in rows:
            if r["role"] == "validation":
                a = archive[r["recording_id"]]
                prefix = ab.PREFIX[strategy]
                a[prefix+"_fold"] = str(r["fold"])
                for model in ab.MODELS:
                    a[prefix+"_"+ab.MODEL_SHORT[model]+"_prediction"] = "inner_race"
    return tables, assignments, archive


def test_configuration_budget():
    assert len(ab.CONFIGS) == len(set(ab.CONFIGS)) == 18
    assert ab.CONFIGS[0] == ("T5","not_applicable")
    assert len(ab.SETS) == 10
    assert max(map(len,ab.SETS.values())) == 36
    assert len(ab.CONFIGS)*len(ab.MODELS)*7 == 252
    assert len(ab.CONFIGS)*len(ab.MODELS)*2*45 == 3240


def test_allowlist_selection():
    tables, _, _ = fixture_inputs()
    ids = sorted(tables["mixed"])[:2]
    x = ab.select_features(tables,"T4","not_applicable",ids)
    expected = [[tables["mixed"][rid][k] for k in ab.SETS["T4"]] for rid in ids]
    np.testing.assert_array_equal(x,expected)
    assert x.shape == (2,4)
    for name,policy in (("T5","mixed"),("E24","not_applicable"),("all","mixed")):
        with pytest.raises(ValueError,match="Unregistered"):
            ab.select_features(tables,name,policy,ids)
    with pytest.raises(ValueError,match="Duplicate"):
        ab.select_features(tables,"T4","not_applicable",[ids[0],ids[0]])


def test_original_model_configs():
    lr = make_model("logistic_regression")
    assert lr.steps[0][0] == "standardscaler"
    assert not hasattr(lr.steps[0][1],"mean_")
    assert lr.steps[-1][1].get_params()["C"] == 1.0
    assert lr.steps[-1][1].get_params()["max_iter"] == 2000
    rf = make_model("random_forest")
    assert (rf.n_estimators,rf.max_depth,rf.min_samples_leaf,rf.random_state,rf.n_jobs) == (200,5,2,42,1)


class FakeModel:
    classes_ = np.array(["ball","inner_race","outer_race"])

    def fit(self,x,y):
        self.train = set(x[:,0])
        assert len(x) == len(y)
        return self

    def predict(self,x):
        assert not self.train & set(x[:,0])
        return np.repeat("inner_race",len(x))

    def predict_proba(self,x):
        return np.tile([.1,.8,.1],(len(x),1))


def test_fold_coverage_and_probability_order(monkeypatch):
    tables, assignments, archive = fixture_inputs()
    monkeypatch.setattr(ab,"make_model",lambda _:FakeModel())
    p,m,w = ab.evaluate_config(tables,assignments,"T5","not_applicable")
    assert len(p)==180 and len(m)==14 and not w
    assert all(r["prob_inner_race"]==.8 and r["prob_ball"]==.1 for r in p)
    replay = ab.replay_comparison(p,archive)
    assert sum(r["matched"] for r in replay)==180
    pooled = ab.pooled_metrics(p,[ab.CONFIGS[0]])
    assert len(pooled)==4
    assert all(r["n_validation"]==45 and r["n_correct"]==13 for r in pooled)
    p[0]["predicted_class"] = "ball"
    assert sum(r["matched"] for r in ab.replay_comparison(p,archive))==179
    with pytest.raises(ValueError,match="Incomplete"):
        ab.replay_comparison(p[:-1],archive)
    with pytest.raises(ValueError,match="Duplicate"):
        ab.replay_comparison(p[:-1]+p[:1],archive)


def test_overlap_refused(monkeypatch):
    tables, assignments, _ = fixture_inputs()
    rows = assignments[ab.STRATEGIES[0]]
    val = next(r for r in rows if r["role"]=="validation")
    rows.append(dict(val,role="train"))
    monkeypatch.setattr(ab,"make_model",lambda _:FakeModel())
    with pytest.raises(ValueError,match="overlap"):
        ab.evaluate_config(tables,assignments,"T5","not_applicable")


def test_baseline_mismatch_stops_and_saves(monkeypatch,tmp_path):
    tables, assignments, archive = fixture_inputs()
    monkeypatch.setattr(ab,"make_model",lambda _:FakeModel())
    p,m,w = ab.evaluate_config(tables,assignments,"T5","not_applicable")
    p[0]["predicted_class"]="ball"
    meta = {rid:{"recording_id":rid} for rid in archive}
    monkeypatch.setattr(ab,"load_inputs",lambda *args:(tables,meta,archive,assignments,{}))
    calls=[]
    def fake_eval(t,a,name,policy):
        calls.append((name,policy))
        return p,m,w
    monkeypatch.setattr(ab,"evaluate_config",fake_eval)
    output=tmp_path/"run"
    with pytest.raises(SystemExit,match="Baseline replay mismatch"):
        ab.run(tmp_path,tmp_path,output)
    assert calls==[("T5","not_applicable")]
    summary=json.loads((output/"run_summary.json").read_text())
    assert summary["status"]=="baseline_mismatch"
    assert summary["baseline_matches"]==179
    assert summary["model_fits"]==14


def test_frozen_hash_guard(tmp_path):
    for name in ab.HASHES:
        (tmp_path/name).write_text("not frozen evidence")
    with pytest.raises(ValueError,match="hash mismatch"):
        ab.load_inputs(tmp_path,tmp_path)


def test_refuses_overwrite(tmp_path):
    with pytest.raises(FileExistsError):
        ab.run(tmp_path,tmp_path,tmp_path)
