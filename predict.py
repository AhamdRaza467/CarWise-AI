"""Validate a car and estimate its September 2026 asking price."""

import argparse
from functools import lru_cache
from numbers import Real
from pathlib import Path
import warnings

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.compose import ColumnTransformer
from sklearn.exceptions import InconsistentVersionWarning
from sklearn.linear_model import LinearRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.utils.validation import check_is_fitted

from car_data import CATEGORIES, DATA_DATE, FEATURES, MODEL_PATH, NUMBERS, load_data, validate_car

RETRAIN = "Train the model in VS Code, then retry. Run python train.py."


def check_bundle(bundle):
    """Reject old pipeline-only files and incomplete dashboard data."""
    pipeline = bundle["pipeline"]
    info = bundle["metadata"]
    scores = bundle["metrics"]
    points = bundle["test_results"]
    if (not isinstance(pipeline, Pipeline) or len(pipeline) != 2
            or not isinstance(pipeline[0], ColumnTransformer)
            or not isinstance(pipeline[1], LinearRegression)):
        raise ValueError("Expected a regression pipeline.")
    check_is_fitted(pipeline)
    prepare = pipeline[0]
    check_is_fitted(prepare)
    for name, kind, fields in (("text", OneHotEncoder, CATEGORIES), ("numbers", StandardScaler, NUMBERS)):
        step = prepare.named_transformers_[name]
        if not isinstance(step, kind) or list(step.feature_names_in_) != fields:
            raise ValueError("Incompatible preprocessing.")
        check_is_fitted(step)
    if info["features"] != FEATURES or list(pipeline.feature_names_in_) != FEATURES:
        raise ValueError("Model inputs have changed.")
    counts = info["counts"]
    if (info["algorithm"] != "LinearRegression" or counts["train"] < 1 or counts["test"] < 2
            or counts["train"] + counts["test"] != counts["eligible"]):
        raise ValueError("Invalid training details.")
    if (info["versions"]["scikit-learn"] != sklearn.__version__
            or info["dataset_date"] != DATA_DATE or not info["model_version"]):
        raise ValueError("Model version is incompatible.")
    for key in ("mae_pkr", "r2", "median_baseline_mae_pkr", "training_median_pkr", "within_5_percent"):
        if not np.isfinite(scores[key]):
            raise ValueError("Invalid model metrics.")
    if (not isinstance(points, pd.DataFrame) or len(points) != counts["test"]
            or not np.isfinite(points[["actual_pkr", "predicted_pkr"]].to_numpy()).all()):
        raise ValueError("Invalid test results.")


@lru_cache(maxsize=1)
def _read_bundle(path, file_signature):
    """The signature changes when training replaces the file, invalidating the cache."""
    # Joblib can execute Python on load. Only use files you trained locally.
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", InconsistentVersionWarning)
            bundle = joblib.load(path)
        check_bundle(bundle)
    except Exception as error:
        raise ValueError(f"Unreadable or incompatible {path.name}. {RETRAIN}") from error
    return bundle


def load_model(cars, model_path=MODEL_PATH):
    """Share one read-only bundle across predictions and dashboard requests."""
    path = Path(model_path).resolve()
    try:
        stat = path.stat()
    except FileNotFoundError as error:
        raise FileNotFoundError(f"Missing {path.name}. {RETRAIN}") from error
    signature = (stat.st_mtime_ns, stat.st_size, stat.st_ino)
    bundle = _read_bundle(path, signature)
    source = cars.attrs.get("data_sha256")
    if not source or bundle["metadata"].get("data_sha256") != source:
        raise ValueError(f"The model and CSV do not match. {RETRAIN}")
    return bundle


def predict_price(car, cars=None, model_path=MODEL_PATH):
    """Return a whole-PKR estimate and its context. Pass loaded cars for reuse."""
    if cars is None:
        cars = load_data()
    inputs = validate_car(car, cars)
    bundle = load_model(cars, model_path)
    row = pd.DataFrame([inputs], columns=FEATURES)
    try:
        output = bundle["pipeline"].predict(row)
    except (ValueError, TypeError, AttributeError) as error:
        raise ValueError(f"Cannot use this model. {RETRAIN}") from error

    value = output[0] if np.shape(output) == (1,) else None
    unavailable = "An estimate is unavailable for these details. Review the inputs."
    if not isinstance(value, Real) or isinstance(value, bool) or not np.isfinite(value):
        raise ValueError(unavailable)
    price = round(float(value))
    if price <= 0:
        raise ValueError(unavailable)
    return {
        "estimate_pkr": price,
        "mae_pkr": bundle["metrics"]["mae_pkr"],
        "model_version": bundle["metadata"]["model_version"],
        "dataset_date": bundle["metadata"]["dataset_date"],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--brand", default="Honda")
    parser.add_argument("--model", default="Civic")
    parser.add_argument("--year", type=int, default=2019)
    parser.add_argument("--engine-cc", type=int, default=1800)
    parser.add_argument("--fuel-type", default="Petrol")
    parser.add_argument("--transmission", default="Automatic")
    parser.add_argument("--mileage-km", type=int, default=75000)
    car = vars(parser.parse_args())
    result = predict_price(car)
    price = result["estimate_pkr"]
    print(pd.Series(car).to_string())
    print(f"Estimated asking price in September 2026: PKR {price:,.0f}")
    print(f"About {price / 100000:.2f} lakh")
    print(f"Average test error: PKR {result['mae_pkr']:,.0f}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        raise SystemExit(str(error)) from error
