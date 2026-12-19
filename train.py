"""Train and evaluate the CarWise asking-price model only on explicit request."""

from datetime import datetime, timezone
from pathlib import Path
import platform
from tempfile import TemporaryDirectory

import joblib
import numpy as np
import pandas as pd
import scipy
import sklearn
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from car_data import CATEGORIES, DATA_DATE, FEATURES, MODEL_PATH, NUMBERS, TARGET, load_data

SEED = 42
TEST_SIZE = 0.20


def build_pipeline():
    """These steps learn their settings together when fit is called."""
    prepare = ColumnTransformer([
        ("text", OneHotEncoder(handle_unknown="ignore"), CATEGORIES),
        ("numbers", StandardScaler(), NUMBERS),
    ])
    return Pipeline([
        ("prepare", prepare),
        ("regression", LinearRegression()),
    ])


def train_model(cars):
    """Train from load_data() and keep the full held-out results for Plotly."""
    if len(cars) < 2:
        raise ValueError("Too few eligible listings to split the dataset.")
    X_train, X_test, y_train, y_test = train_test_split(
        cars[FEATURES], cars[TARGET], test_size=TEST_SIZE, random_state=SEED
    )
    if len(y_test) < 2 or y_train.nunique() < 2:
        raise ValueError("Need more listings and varied training prices for evaluation.")
    if "data_sha256" not in cars.attrs or "counts" not in cars.attrs:
        raise ValueError("Use load_data() to train from the original CSV.")

    pipeline = build_pipeline()
    pipeline.fit(X_train, y_train)
    predicted = pipeline.predict(X_test)
    if y_test.nunique() < 2:
        raise ValueError("Test prices must vary to measure R squared.")

    # A simple comparison: predict the training median for every unseen car.
    median = float(y_train.median())
    baseline = np.full(len(y_test), median)
    errors = np.abs(y_test.to_numpy() - predicted)
    metrics = {
        "mae_pkr": mean_absolute_error(y_test, predicted),
        "r2": r2_score(y_test, predicted),
        "training_median_pkr": median,
        "median_baseline_mae_pkr": mean_absolute_error(y_test, baseline),
        "within_5_percent": int(np.count_nonzero(errors <= 0.05 * predicted)),
    }
    if not all(np.isfinite(value) for value in metrics.values()):
        raise ValueError("Evaluation returned invalid metrics. Check the data.")

    metadata = {
        "model_version": datetime.now(timezone.utc).isoformat(),
        "algorithm": "LinearRegression",
        "dataset_date": DATA_DATE,
        "data_sha256": cars.attrs["data_sha256"],
        "features": FEATURES.copy(),
        "random_state": SEED,
        "test_size": TEST_SIZE,
        "counts": {**cars.attrs["counts"], "train": len(X_train), "test": len(X_test)},
        "versions": {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "pandas": pd.__version__,
            "scipy": scipy.__version__,
            "scikit-learn": sklearn.__version__,
            "joblib": joblib.__version__,
        },
    }
    # Keep original CSV row indices so each point can be checked against its listing.
    test_results = pd.DataFrame({"actual_pkr": y_test, "predicted_pkr": predicted})
    return {
        "pipeline": pipeline,
        "metadata": metadata,
        "metrics": metrics,
        "test_results": test_results,
    }


def save_model(bundle, model_path=MODEL_PATH):
    """Finish writing before replacing the last working model."""
    path = Path(model_path)
    with TemporaryDirectory(dir=path.parent) as folder:
        temporary = Path(folder) / path.name
        joblib.dump(bundle, temporary)
        temporary.replace(path)


def main():
    cars = load_data()
    bundle = train_model(cars)
    save_model(bundle)
    info = bundle["metadata"]
    counts = info["counts"]
    scores = bundle["metrics"]
    print(f"Model version: {info['model_version']}")
    print(f"CSV: {counts['raw']:,} | Incomplete: {counts['missing_removed']:,} | "
          f"Duplicates: {counts['duplicates_removed']:,} | Filtered out: {counts['filtered_out']:,}")
    print(f"Eligible: {counts['eligible']:,} | Train: {counts['train']:,} | Test: {counts['test']:,}")
    print(f"Review price range: PKR {cars[TARGET].min():,} to {cars[TARGET].max():,}")
    for fuel, count in cars["fuel_type"].value_counts().items():
        if count == 1:
            print(f"Limited data: only one eligible {fuel} listing.")
    print(f"MAE: PKR {scores['mae_pkr']:,.2f} ({scores['mae_pkr'] / 100000:.2f} lakh)")
    print(f"R squared: {scores['r2']:.6f}")
    print(f"Training median: PKR {scores['training_median_pkr']:,.0f}")
    print(f"Median baseline MAE: PKR {scores['median_baseline_mae_pkr']:,.2f}")
    print(f"Within 5% of estimate: {scores['within_5_percent']} / {counts['test']}")
    first = bundle["test_results"].iloc[0]
    print("First test car:")
    print(cars.loc[first.name, FEATURES].to_string())
    print(f"Predicted: PKR {first['predicted_pkr']:,.0f} | Listed: PKR {first['actual_pkr']:,.0f}")
    print(f"Saved {MODEL_PATH.name}. Run python predict.py to estimate a car.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        raise SystemExit(f"Training failed: {error}") from error
