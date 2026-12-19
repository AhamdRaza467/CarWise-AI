"""Load the original listings and validate a car against the supported data."""

from hashlib import sha256
from io import BytesIO
from numbers import Real
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent
CSV_PATH = PROJECT_DIR / "cars.csv"
MODEL_PATH = PROJECT_DIR / "car_model.joblib"
DATA_DATE = "2026-09-28"

MODELS = {
    "Honda": ["City", "Civic"],
    "Suzuki": ["Alto", "Cultus", "Mehran", "Swift", "Wagon R"],
    "Toyota": ["Corolla", "Vitz", "Yaris"],
}
DROPDOWNS = ["brand", "model", "year", "engine_cc", "fuel_type", "transmission"]
CATEGORIES = ["brand", "model", "fuel_type", "transmission"]
NUMBERS = ["year", "mileage_km", "engine_cc"]
FEATURES = CATEGORIES + NUMBERS
TARGET = "price_pkr"


def clean_data(raw):
    """Keep the original order and record how many rows each step removed."""
    columns = FEATURES + [TARGET]
    missing = [name for name in columns if name not in raw.columns]
    if missing:
        raise ValueError("Missing CSV columns: " + ", ".join(missing))

    cars = raw[columns].copy()
    for name in CATEGORIES:
        cars[name] = cars[name].astype("string").str.strip().replace("", pd.NA)
    cars = cars.dropna()
    complete = len(cars)

    for name in NUMBERS + [TARGET]:
        values = pd.to_numeric(cars[name], errors="coerce")
        if (pd.api.types.is_bool_dtype(values) or values.isna().any()
                or not np.isfinite(values).all() or (values % 1 != 0).any()
                or not values.between(0, np.iinfo("int64").max).all()):
            raise ValueError(f"Invalid {name} in CSV. Expected finite whole numbers.")
        cars[name] = values.astype("int64")
    if (cars[TARGET] <= 0).any():
        raise ValueError("CSV prices must be positive.")

    cars = cars.drop_duplicates()
    unique = len(cars)
    supported = pd.Series(False, index=cars.index)
    for brand, models in MODELS.items():
        supported |= (cars["brand"] == brand) & cars["model"].isin(models)
    eligible = cars.loc[
        supported & cars["year"].between(2010, 2026) & cars["engine_cc"].between(600, 2000)
    ].copy()
    if eligible.empty:
        raise ValueError("No eligible listings. Restore the supplied cars.csv.")

    eligible.attrs["counts"] = {
        "raw": len(raw),
        "missing_removed": len(raw) - complete,
        "duplicates_removed": complete - unique,
        "filtered_out": unique - len(eligible),
        "eligible": len(eligible),
    }
    return eligible


def load_data(csv_path=CSV_PATH):
    """Read once so the file fingerprint identifies the exact bytes we cleaned."""
    path = Path(csv_path)
    try:
        source = path.read_bytes()
    except FileNotFoundError as error:
        raise FileNotFoundError(f"Missing {path.name}. Restore the supplied cars.csv.") from error
    try:
        raw = pd.read_csv(BytesIO(source))
    except (pd.errors.EmptyDataError, pd.errors.ParserError, UnicodeError) as error:
        raise ValueError(f"Cannot read {path.name}. Restore the supplied cars.csv.") from error

    cars = clean_data(raw)
    cars.attrs["data_sha256"] = sha256(source).hexdigest()
    return cars


def get_options(cars, field, selections=None):
    """Return dropdown choices using only the fields before this one."""
    if field not in DROPDOWNS:
        raise ValueError(f"Unknown dropdown: {field}")
    if selections is None:
        selections = {}
    matches = cars
    for previous in DROPDOWNS[:DROPDOWNS.index(field)]:
        if selections.get(previous) is None:
            return []
        matches = matches[matches[previous] == selections[previous]]
    return sorted(matches[field].unique().tolist())


def mileage_range(cars, model):
    """Both endpoints are valid. Use the whole model, not just one model year."""
    values = cars.loc[cars["model"] == model, "mileage_km"]
    if values.empty:
        raise ValueError("Choose a supported model.")
    return int(values.min()), int(values.max())


def validate_car(car, cars):
    """Accept a form or listing and return only the seven model inputs."""
    if not isinstance(car, (dict, pd.Series)):
        raise ValueError("Provide the car details as named fields.")

    inputs = {}
    for name in FEATURES:
        value = car.get(name)
        if name in NUMBERS:
            if (isinstance(value, bool) or not isinstance(value, Real)
                    or not 0 <= value <= np.iinfo("int64").max or value != int(value)):
                raise ValueError(f"Enter a whole number for {name}.")
            value = int(value)
        elif not isinstance(value, str) or not value.strip():
            raise ValueError(f"Choose a value for {name}.")
        inputs[name] = value

    # Each choice narrows the SAME rows. Individual field matches are insufficient.
    matches = cars
    for field in DROPDOWNS:
        matches = matches[matches[field] == inputs[field]]
        if matches.empty:
            raise ValueError(f"Choose a supported {field} for the selected car.")

    low, high = mileage_range(cars, inputs["model"])
    if not low <= inputs["mileage_km"] <= high:
        raise ValueError(f"Enter mileage between {low:,} and {high:,} km.")
    return inputs
