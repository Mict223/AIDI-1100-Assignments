"""Tune approved models on H1, compare them, and score H2 once."""

from __future__ import annotations

import json
import platform
import warnings
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from scipy.stats import loguniform
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, roc_auc_score, accuracy_score
from sklearn.model_selection import RandomizedSearchCV
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, StandardScaler

from a4.features import AREA_FEATURES, BASE_FEATURES, CATEGORICAL_FEATURES, FEATURES, NUMERIC_FEATURES, build_features

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data/processed/labelled_2025.csv"
EXPERIMENTS = ROOT / "experiments/a4"
ARTIFACTS = ROOT / "artifacts/a4"
SEED = 42
THRESHOLD = 0.5


def month_folds(frame: pd.DataFrame):
    dates = pd.to_datetime(frame["sale_date"])
    bounds = [(4, 5), (5, 6), (6, 7)]
    folds = []
    for start_month, end_month in bounds:
        val = dates.dt.month.eq(start_month).to_numpy()
        train = dates.dt.month.lt(start_month).to_numpy()
        tr, va = np.flatnonzero(train), np.flatnonzero(val)
        if not len(tr) or not len(va):
            raise ValueError(f"Empty A3 monthly fold before month {start_month}")
        folds.append((tr, va))
    return folds


def make_preprocessor(model_name: str, features: list[str], area_mode: str = "log1p"):
    cats = [c for c in CATEGORICAL_FEATURES if c in features]
    nums = [c for c in features if c not in cats]
    cat_pipe = Pipeline([
        ("impute", SimpleImputer(strategy="most_frequent", keep_empty_features=True)),
        ("onehot", OneHotEncoder(handle_unknown="ignore")),
    ])
    area_cols = [c for c in AREA_FEATURES if c in nums]
    other_nums = [c for c in nums if c not in area_cols]
    transformers = [("categorical", cat_pipe, cats)]
    if area_cols:
        area_steps = [("impute", SimpleImputer(strategy="median", keep_empty_features=True))]
        if area_mode == "log1p":
            area_steps.append(("log", FunctionTransformer(np.log1p, feature_names_out="one-to-one", validate=False)))
        if model_name == "logistic":
            area_steps.append(("scale", StandardScaler()))
        transformers.append(("areas", Pipeline(area_steps), area_cols))
    if other_nums:
        other_steps = [("impute", SimpleImputer(strategy="median", keep_empty_features=True))]
        if model_name == "logistic":
            other_steps.append(("scale", StandardScaler()))
        transformers.append(("numeric", Pipeline(other_steps), other_nums))
    return ColumnTransformer(transformers, remainder="drop")


def make_pipeline(model_name: str, features: list[str], area_mode: str = "log1p"):
    if model_name == "logistic":
        model = LogisticRegression(max_iter=3000, random_state=SEED)
    elif model_name == "random_forest":
        model = RandomForestClassifier(random_state=SEED, n_jobs=1, class_weight=None)
    else:
        raise ValueError(model_name)
    return Pipeline([("preprocess", make_preprocessor(model_name, features, area_mode)), ("model", model)])


def score(y_true, probabilities):
    probabilities = np.asarray(probabilities, dtype=float)
    y_true = np.asarray(y_true, dtype=int)
    return {
        "brier": float(brier_score_loss(y_true, probabilities)),
        "roc_auc": float(roc_auc_score(y_true, probabilities)) if len(np.unique(y_true)) == 2 else None,
        "accuracy_at_0_5": float(accuracy_score(y_true, probabilities >= THRESHOLD)),
        "mean_predicted_probability": float(np.mean(probabilities)),
        "observed_positive_share": float(np.mean(y_true)),
    }


def search_model(h1: pd.DataFrame, folds, model_name: str, features: list[str], area_mode: str):
    X = h1[features]
    y = h1["label"].astype(int)
    estimator = make_pipeline(model_name, features, area_mode)
    params = {"model__C": loguniform(0.01, 100)} if model_name == "logistic" else {
        "model__n_estimators": [100, 200, 400],
        "model__max_depth": [None, 4, 8, 12],
        "model__min_samples_leaf": [1, 2, 5, 10],
        "model__max_features": ["sqrt", 0.8],
    }
    search = RandomizedSearchCV(
        estimator, params, n_iter=12, scoring="neg_brier_score", cv=folds,
        random_state=SEED, n_jobs=1, refit=True, error_score="raise", return_train_score=False,
    )
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        search.fit(X, y)
    fold_scores = []
    fold_models = []
    for i, (train_i, val_i) in enumerate(folds, start=1):
        model = make_pipeline(model_name, features, area_mode)
        model.set_params(**search.best_params_)
        model.fit(X.iloc[train_i], y.iloc[train_i])
        prob = model.predict_proba(X.iloc[val_i])[:, 1]
        fold_scores.append({"fold": i, **score(y.iloc[val_i], prob), "train_rows": int(len(train_i)), "validation_rows": int(len(val_i))})
        fold_models.append(model)
    return search, fold_scores, fold_models


def permutation_by_fold(h1, folds, models, features):
    records = []
    for i, ((_, val_i), model) in enumerate(zip(folds, models), start=1):
        result = permutation_importance(
            model, h1.iloc[val_i][features], h1.iloc[val_i]["label"].astype(int),
            scoring="neg_brier_score", n_repeats=5, random_state=SEED + i, n_jobs=1,
        )
        records.append({name: float(value) for name, value in zip(features, result.importances_mean)})
    counts = {feature: sum(fold[feature] > 0 for fold in records) for feature in features}
    selected = [feature for feature in features if counts[feature] >= 2]
    if not selected:
        selected = list(features)
    return records, counts, selected


def calibration_bins(y, probabilities):
    edges = np.linspace(0, 1, 6)
    out = []
    for i in range(len(edges) - 1):
        lower, upper = edges[i], edges[i + 1]
        mask = (probabilities >= lower) & ((probabilities < upper) if i < 4 else (probabilities <= upper))
        if np.any(mask):
            out.append({"bin": f"{lower:.1f}-{upper:.1f}", "rows": int(mask.sum()), "mean_probability": float(np.mean(probabilities[mask])), "observed_share": float(np.mean(y[mask]))})
    return out


def psi_numeric(reference, current, bins=10):
    ref = pd.to_numeric(reference, errors="coerce").dropna().to_numpy()
    cur = pd.to_numeric(current, errors="coerce").dropna().to_numpy()
    if not len(ref) or not len(cur):
        return None
    edges = np.unique(np.quantile(ref, np.linspace(0, 1, bins + 1)))
    if len(edges) < 2:
        return 0.0
    edges[0], edges[-1] = -np.inf, np.inf
    rc, _ = np.histogram(ref, bins=edges)
    cc, _ = np.histogram(cur, bins=edges)
    rp = np.maximum(rc / rc.sum(), 1e-6)
    cp = np.maximum(cc / cc.sum(), 1e-6)
    return float(np.sum((cp - rp) * np.log(cp / rp)))


def psi_categorical(reference, current):
    ref = reference.fillna("<MISSING>").astype(str)
    cur = current.fillna("<MISSING>").astype(str)
    cats = set(ref) | set(cur)
    rp = np.array([np.mean(ref == c) for c in cats])
    cp = np.array([np.mean(cur == c) for c in cats])
    rp, cp = np.maximum(rp, 1e-6), np.maximum(cp, 1e-6)
    return float(np.sum((cp - rp) * np.log(cp / rp)))


def write_json(path: Path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")


def main():
    labelled = pd.read_csv(DATA, parse_dates=["sale_date"])
    labelled["sale_date"] = pd.to_datetime(labelled["sale_date"])
    h1 = labelled.loc[labelled.sale_date.dt.month.le(6)].reset_index(drop=True)
    h2 = labelled.loc[labelled.sale_date.dt.month.ge(7)].reset_index(drop=True)
    folds = month_folds(h1)
    EXPERIMENTS.mkdir(parents=True, exist_ok=True)
    ARTIFACTS.mkdir(parents=True, exist_ok=True)
    results = {"approved_expectations": [
        "Logistic Regression should beat the prior-only benchmark on Brier if approved features contain signal.",
        "Random Forest may beat Logistic Regression if nonlinear effects/interactions matter; Logistic Regression may calibrate better.",
        "Log1p area should lower Logistic Regression Brier versus raw area because areas are skewed.",
        "A stable selected subset should preserve or improve Brier if weak features add noise.",
    ], "seed": SEED, "primary_metric": "Brier score (lower is better)", "secondary_metric": "ROC AUC", "threshold": THRESHOLD,
        "h1_rows": int(len(h1)), "h2_rows": int(len(h2)), "folds": [{"train_through": "March", "validate": "April"}, {"train_through": "April", "validate": "May"}, {"train_through": "May", "validate": "June"}], "runs": {}}

    specs = [
        ("lr_log_all", "logistic", FEATURES, "log1p", "Logistic Regression; approved six features; log1p area fields"),
        ("rf_all", "random_forest", FEATURES, "raw", "Random Forest; same approved features; raw areas and no scaling"),
        ("lr_raw_all", "logistic", FEATURES, "raw", "Logistic Regression; same six features; raw area fields"),
    ]
    tuned = {}
    for run_id, model_name, features, area_mode, description in specs:
        config = {"run_id": run_id, "description": description, "model": model_name, "features": features, "area_transform": area_mode, "cv": "A3 expanding monthly H1 folds", "n_iter": 12, "random_seed": SEED, "scoring": "neg_brier_score", "planned_hypothesis": results["approved_expectations"][0 if run_id == "lr_log_all" else 1 if run_id == "rf_all" else 2]}
        write_json(EXPERIMENTS / f"{run_id}.config.json", config)
        print(f"Tuning {run_id} ...", flush=True)
        search, folds_result, fold_models = search_model(h1, folds, model_name, features, area_mode)
        tuned[run_id] = {"search": search, "folds": folds_result, "fold_models": fold_models, "model": model_name, "features": features, "area_mode": area_mode}
        result = {**config, "best_params": search.best_params_, "mean_cv_brier_from_search": float(-search.best_score_), "fold_scores": folds_result, "mean_fold_brier": float(np.mean([x["brier"] for x in folds_result])), "mean_fold_roc_auc": float(np.mean([x["roc_auc"] for x in folds_result if x["roc_auc"] is not None]))}
        results["runs"][run_id] = result
        write_json(EXPERIMENTS / f"{run_id}.results.json", result)

    importance, importance_counts, selected = permutation_by_fold(h1, folds, tuned["lr_log_all"]["fold_models"], FEATURES)
    subset_config = {"run_id": "lr_stable_subset", "description": "Logistic Regression; features with positive permutation importance in at least two of three H1 validation folds; area log1p", "model": "logistic", "features": selected, "area_transform": "log1p", "cv": "A3 expanding monthly H1 folds", "n_iter": 12, "random_seed": SEED, "scoring": "neg_brier_score", "permutation_importance_by_fold": importance, "positive_folds_by_feature": importance_counts, "selection_rule": "retain feature if positive in at least 2 of 3 folds", "planned_hypothesis": results["approved_expectations"][3]}
    write_json(EXPERIMENTS / "lr_stable_subset.config.json", subset_config)
    print("Tuning lr_stable_subset ...", flush=True)
    search, fold_scores, fold_models = search_model(h1, folds, "logistic", selected, "log1p")
    subset_result = {**subset_config, "best_params": search.best_params_, "mean_cv_brier_from_search": float(-search.best_score_), "fold_scores": fold_scores, "mean_fold_brier": float(np.mean([x["brier"] for x in fold_scores])), "mean_fold_roc_auc": float(np.mean([x["roc_auc"] for x in fold_scores if x["roc_auc"] is not None]))}
    results["runs"]["lr_stable_subset"] = subset_result
    write_json(EXPERIMENTS / "lr_stable_subset.results.json", subset_result)
    results["permutation_importance"] = {"by_fold": importance, "positive_folds_by_feature": importance_counts, "selected_features": selected, "method": "validation-fold permutation importance, score increase in negative Brier when shuffled"}

    pool = pd.read_csv(ROOT / "data/processed/eligible_comparison_sales.csv", parse_dates=["sale_date"])
    # The prior classifier is evaluated on the same H1 folds, with each fold's training prior.
    benchmark_folds = []
    for i, (train_i, val_i) in enumerate(folds, start=1):
        dummy = DummyClassifier(strategy="prior")
        dummy.fit(np.zeros((len(train_i), 1)), h1.iloc[train_i]["label"].astype(int))
        prob = dummy.predict_proba(np.zeros((len(val_i), 1)))[:, 1]
        benchmark_folds.append({"fold": i, **score(h1.iloc[val_i]["label"], prob), "train_rows": int(len(train_i)), "validation_rows": int(len(val_i))})
    results["runs"]["prior_benchmark"] = {"description": "DummyClassifier(strategy='prior')", "fold_scores": benchmark_folds, "mean_fold_brier": float(np.mean([x["brier"] for x in benchmark_folds])), "mean_fold_roc_auc": float(np.mean([x["roc_auc"] for x in benchmark_folds if x["roc_auc"] is not None]))}
    benchmark_config = {"run_id": "prior_benchmark", "model": "DummyClassifier(strategy='prior')", "features": [], "cv": "A3 expanding monthly H1 folds", "random_seed": SEED, "primary_metric": "Brier score", "expectation": "Logistic Regression may improve on this training-period-prior baseline."}
    write_json(EXPERIMENTS / "prior_benchmark.config.json", benchmark_config)
    write_json(EXPERIMENTS / "prior_benchmark.results.json", results["runs"]["prior_benchmark"])

    candidates = ["lr_log_all", "rf_all", "lr_raw_all", "lr_stable_subset"]
    selected_run = min(candidates, key=lambda name: results["runs"][name]["mean_fold_brier"])
    selected_spec = tuned.get(selected_run)
    if selected_run == "lr_stable_subset":
        estimator = search.best_estimator_
        model_name, feature_list, area_mode = "logistic", selected, "log1p"
        final_params = search.best_params_
    else:
        estimator = selected_spec["search"].best_estimator_
        model_name, feature_list, area_mode = selected_spec["model"], selected_spec["features"], selected_spec["area_mode"]
        final_params = selected_spec["search"].best_params_
    h1_X = h1[feature_list]
    h2_X = h2[feature_list]
    estimator.fit(h1_X, h1["label"].astype(int))
    h2_prob = estimator.predict_proba(h2_X)[:, 1]
    h2_result = {**score(h2["label"], h2_prob), "rows": int(len(h2)), "period": "July-December 2025", "threshold": THRESHOLD, "calibration_bins": calibration_bins(h2["label"].to_numpy(), h2_prob)}
    results["selected_run"] = selected_run
    results["final_h2_evaluation"] = h2_result

    reference, current = h1, h2
    drift = {"H1_positive_share": float(h1.label.mean()), "H2_positive_share": float(h2.label.mean()), "features": {}}
    for feature in BASE_FEATURES:
        drift["features"][feature] = psi_categorical(reference[feature], current[feature]) if feature in CATEGORICAL_FEATURES else psi_numeric(reference[feature], current[feature])
    results["split_comparison_and_psi"] = drift

    # Feature explanations from the final H1-trained model, using H1 rows and seed-stable shuffles.
    explain = permutation_importance(estimator, h1[feature_list], h1["label"].astype(int), scoring="neg_brier_score", n_repeats=10, random_state=SEED, n_jobs=1)
    results["selected_model_explainability"] = {"method": "permutation importance on H1 after fitting final selected model on all H1", "feature_mean_importance": {name: float(val) for name, val in zip(feature_list, explain.importances_mean)}, "caution": "descriptive model reliance, not causal effects"}
    write_json(EXPERIMENTS / "summary.results.json", results)

    model_path = ARTIFACTS / "selected_model.joblib"
    joblib.dump(estimator, model_path)
    import sklearn
    import pandas as pd_version
    import numpy as np_version
    metadata = {"assignment": "A4", "model_run": selected_run, "estimator_type": model_name, "trained_through": "2025-06-30", "data_period": "2025-01-01 through 2025-06-30", "pluto_version": "24v2", "feature_order": feature_list, "all_a3_feature_order": FEATURES, "preprocessing": {"categorical": "most-frequent imputation, one-hot with unknown categories ignored", "numeric": "median imputation; scale Logistic Regression only", "area_transform": area_mode, "yearbuilt_zero": "missing age plus yearbuilt_unknown flag", "missing_floors": "training-median imputation plus numfloors_missing flag"}, "decision_threshold": THRESHOLD, "selected_parameters": final_params, "final_h2_metrics": h2_result, "model_file": "artifacts/a4/selected_model.joblib", "feature_module": "src/a4/features.py", "runtime": {"python": platform.python_version(), "numpy": np_version.__version__, "pandas": pd_version.__version__, "scikit_learn": sklearn.__version__, "joblib": joblib.__version__}}
    write_json(ARTIFACTS / "metadata.json", metadata)
    # A5-compatible example from the A3 address/date decision; this is an inference only.
    pluto = pd.read_csv(ROOT / "data/raw/nyc_pluto_24v2_csv/pluto_24v2.csv", dtype=str, low_memory=False)
    pluto.columns = [str(c).strip().lower() for c in pluto.columns]
    lot = pluto.loc[pluto["bbl"].astype(str).str.zfill(10).eq("4087790057")]
    if lot.empty:
        lot = pluto.loc[pluto["borocode"].eq("4") & pluto["block"].astype(str).str.lstrip("0").eq("8779") & pluto["lot"].astype(str).str.lstrip("0").eq("57")]
    if lot.empty:
        raise ValueError("A3 example lot 4/8779/57 was not found in PLUTO; cannot write A5 example")
    raw_lot = lot.iloc[0]
    raw_inputs = {k: raw_lot.get(k) for k in ["borough", "borocode", "block", "lot", "bbl", "address", "zipcode", "bldgclass", "lotarea", "bldgarea", "numfloors", "yearbuilt"]}
    features = build_features(raw_inputs, "2025-10-15")
    feature_frame = pd.DataFrame([{k: features[k] for k in feature_list}], columns=feature_list)
    probability = float(estimator.predict_proba(feature_frame)[:, 1][0])
    example = {"input": {"address": "83-28 268 Street, Queens, NY 11004", "proposed_sale_date": "2025-10-15"}, "raw_pluto_lot": raw_inputs, "built_features": features, "model_features_in_order": feature_list, "prediction": {"class": "above_median" if probability >= THRESHOLD else "at_or_below_median", "probability_above_median": probability, "threshold": THRESHOLD, "comparison_zip": features["zipcode"], "comparison_window": "2024-10-15 through 2025-10-14"}, "note": "Example inference only; not an observed sale result or holdout metric."}
    write_json(ARTIFACTS / "a5_example.json", example)
    print(json.dumps({"selected_run": selected_run, "H2": h2_result, "model": str(model_path), "metadata": str(ARTIFACTS / 'metadata.json')}, indent=2))


if __name__ == "__main__":
    main()
