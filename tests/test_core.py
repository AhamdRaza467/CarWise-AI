"""Phase 3 checks. All generated test files stay in temporary directories."""

import json
from pathlib import Path
import runpy
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import joblib
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

from car_data import (
    CATEGORIES, CSV_PATH, DROPDOWNS, FEATURES, MODELS, NUMBERS, PROJECT_DIR,
    TARGET, clean_data, get_options, load_data, mileage_range, validate_car,
)
from predict import load_model, predict_price
from train import save_model, train_model

REFERENCE = json.loads((PROJECT_DIR / "docs/reference_cases.json").read_text(encoding="utf-8"))
CIVIC = REFERENCE["T03"]["car"]


class DataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cars = load_data()

    def test_cleaning_counts_and_eligibility(self):
        cars = self.cars
        for key in ("raw", "missing_removed", "duplicates_removed", "eligible"):
            self.assertEqual(cars.attrs["counts"][key], REFERENCE["T01"][key])
        self.assertFalse(cars.isna().any().any())
        self.assertFalse(cars.duplicated().any())
        self.assertTrue(cars.index.is_monotonic_increasing)
        self.assertTrue(cars.year.between(2010, 2026).all())
        self.assertTrue(cars.engine_cc.between(600, 2000).all())
        pairs = set(zip(cars.brand, cars.model))
        self.assertEqual(pairs, {(b, m) for b in MODELS for m in MODELS[b]})
        self.assertEqual(len(pairs), REFERENCE["T02"]["models"])
        self.assertEqual((cars.brand == "Honda").sum(), REFERENCE["T02"]["honda_rows"])

    def test_only_eight_columns_define_duplicates_and_order(self):
        first = dict(CIVIC, price_pkr=100)
        raw = pd.DataFrame([
            first, dict(first, note="same listing"), dict(first, price_pkr=110),
            dict(first, fuel_type=" "), dict(first, brand="Toyota"),
            dict(first, year=2009), dict(first, engine_cc=2001),
        ])
        cleaned = clean_data(raw)
        self.assertEqual(cleaned.index.tolist(), [0, 2])
        self.assertEqual(cleaned.attrs["counts"]["missing_removed"], 1)
        self.assertEqual(cleaned.attrs["counts"]["duplicates_removed"], 1)
        self.assertNotIn("note", cleaned)

    def test_missing_empty_and_malformed_csv(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "cars.csv"
            with self.assertRaisesRegex(FileNotFoundError, "cars.csv"):
                load_data(path)
            for data, message in [("", "Cannot read"), ("brand,model\nHonda,Civic", "price_pkr")]:
                path.write_text(data, encoding="utf-8")
                with self.assertRaisesRegex(ValueError, message):
                    load_data(path)
        for bad in ("many", 3.5, np.inf, -1):
            with self.subTest(value=bad), self.assertRaisesRegex(ValueError, "mileage_km"):
                clean_data(self.cars.head(2).assign(mileage_km=bad))
        with self.assertRaisesRegex(ValueError, "No eligible"):
            clean_data(self.cars.head(2).assign(brand=np.nan))

    def test_dependent_dropdowns(self):
        selections = {}
        for field in DROPDOWNS:
            self.assertIn(CIVIC[field], get_options(self.cars, field, selections))
            selections[field] = CIVIC[field]
        self.assertEqual(get_options(self.cars, "model", {"brand": "Honda"}), ["City", "Civic"])
        self.assertEqual(get_options(self.cars, "engine_cc", selections), [1500, 1800])
        self.assertEqual(get_options(self.cars, "year", dict(selections, brand="Toyota")), [])
        self.assertEqual(get_options(self.cars, "model"), [])

    def test_fields_must_match_one_row(self):
        rows = [dict(CIVIC, price_pkr=100), dict(CIVIC, year=2018, engine_cc=1500, price_pkr=120)]
        cars = clean_data(pd.DataFrame(rows))
        with self.assertRaisesRegex(ValueError, "engine_cc"):
            validate_car(dict(CIVIC, engine_cc=1500), cars)

    def test_inclusive_limits_use_the_whole_model(self):
        self.assertEqual(mileage_range(self.cars, "Civic"), (9, 720000))
        for km in (9, 720000, np.int64(75000), 75000.0):
            validated = validate_car(dict(CIVIC, mileage_km=km), self.cars)
            self.assertEqual(validated["mileage_km"], km)
        for km in (8, 720001, None, True, "75000", np.nan, np.inf, -np.inf, 10 ** 400):
            with self.subTest(km=km), self.assertRaises(ValueError):
                validate_car(dict(CIVIC, mileage_km=km), self.cars)

    def test_missing_or_invalid_fields(self):
        for name in FEATURES:
            car = CIVIC.copy()
            del car[name]
            with self.subTest(name=name), self.assertRaises(ValueError):
                validate_car(car, self.cars)
        for change in ({"brand": " "}, {"engine_cc": 1800.5}, {"year": True},
                       {"fuel_type": "unknown"}, {"transmission": "unknown"}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                validate_car({**CIVIC, **change}, self.cars)


class ModelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        cls.path = Path(cls.temp.name) / "car_model.joblib"
        cls.cars = load_data(CSV_PATH)
        cls.bundle = train_model(cls.cars)
        save_model(cls.bundle, cls.path)

    def test_reproducible_model_and_reference_metrics(self):
        ref = REFERENCE["T01"]
        second = train_model(load_data())
        for run in (self.bundle, second):
            info = run["metadata"]
            scores = run["metrics"]
            self.assertEqual(info["counts"]["train"], ref["train"])
            self.assertEqual(info["counts"]["test"], ref["test"])
            self.assertEqual(info["random_state"], ref["seed"])
            self.assertEqual(info["test_size"], 0.2)
            self.assertEqual(info["dataset_date"], REFERENCE["dataset_date"])
            self.assertAlmostEqual(scores["mae_pkr"], ref["mae_pkr"], delta=ref["mae_tolerance_pkr"])
            self.assertAlmostEqual(scores["r2"], ref["r2"], delta=ref["r2_tolerance"])
            self.assertEqual(scores["training_median_pkr"], ref["training_median_pkr"])
            self.assertEqual(round(scores["median_baseline_mae_pkr"]), ref["median_baseline_mae_pkr"])
            self.assertLess(scores["mae_pkr"], scores["median_baseline_mae_pkr"])
            self.assertEqual(scores["within_5_percent"], ref["within_5_percent"])
        pd.testing.assert_frame_equal(self.bundle["test_results"], second["test_results"])

    def test_saved_pairs_and_metrics_are_from_unseen_rows(self):
        saved = load_model(self.cars, self.path)
        train, test = train_test_split(self.cars, test_size=0.2, random_state=42)
        points = saved["test_results"]
        self.assertTrue(points.index.equals(test.index))
        self.assertTrue(train.index.intersection(points.index).empty)
        np.testing.assert_array_equal(points.actual_pkr, test[TARGET])
        np.testing.assert_allclose(points.predicted_pkr, saved["pipeline"].predict(test[FEATURES]))
        error = points.actual_pkr - points.predicted_pkr
        scores = saved["metrics"]
        self.assertAlmostEqual(scores["mae_pkr"], error.abs().mean())
        variation = ((test[TARGET] - test[TARGET].mean()) ** 2).sum()
        self.assertAlmostEqual(scores["r2"], 1 - (error ** 2).sum() / variation)
        baseline_error = (test[TARGET] - train[TARGET].median()).abs().mean()
        self.assertAlmostEqual(scores["median_baseline_mae_pkr"], baseline_error)

    def test_training_only_preprocessing_and_unseen_category(self):
        train, test = train_test_split(self.cars, test_size=0.2, random_state=42)
        modified = self.cars.copy()
        modified.loc[test.index, "fuel_type"] = "Test only"
        modified.loc[test.index, "mileage_km"] += 100000
        run = train_model(modified)
        pipe = run["pipeline"]
        self.assertEqual(list(pipe.feature_names_in_), FEATURES)
        self.assertEqual(len(FEATURES), 7)
        self.assertNotIn(TARGET, FEATURES)
        prep = pipe.named_steps["prepare"].named_transformers_
        np.testing.assert_allclose(prep["numbers"].mean_, train[NUMBERS].mean())
        np.testing.assert_allclose(prep["numbers"].scale_, train[NUMBERS].std(ddof=0))
        for field, learned in zip(CATEGORIES, prep["text"].categories_):
            self.assertEqual(set(learned), set(train[field]))
        self.assertTrue(np.isfinite(run["test_results"].predicted_pkr).all())

    def test_changing_test_prices_does_not_change_predictions(self):
        _, test = train_test_split(self.cars, test_size=0.2, random_state=42)
        changed = self.cars.copy()
        changed.loc[test.index, TARGET] += 500000
        other = train_model(changed)
        np.testing.assert_allclose(other["test_results"].predicted_pkr,
                                   self.bundle["test_results"].predicted_pkr)
        self.assertNotEqual(other["metrics"]["mae_pkr"], self.bundle["metrics"]["mae_pkr"])

    def test_unusable_split(self):
        for rows in (self.cars.head(1), self.cars.head(5), self.cars.assign(price_pkr=10)):
            with self.assertRaises(ValueError):
                train_model(rows)

    def test_example_predictions_and_no_price_inputs(self):
        case = REFERENCE["T03"]
        cases = [
            (CIVIC, case["estimate_pkr"]),
            (dict(CIVIC, mileage_km=case["changed_mileage_km"]), case["changed_estimate_pkr"]),
            (REFERENCE["T07"]["second_car"], REFERENCE["T07"]["estimate_pkr"]),
        ]
        for car, expected in cases:
            result = predict_price(car, self.cars, self.path)
            self.assertAlmostEqual(result["estimate_pkr"], expected, delta=case["tolerance_pkr"])
            self.assertEqual(result["mae_pkr"], self.bundle["metrics"]["mae_pkr"])
            self.assertEqual(result["model_version"], self.bundle["metadata"]["model_version"])
            extra = dict(car, demand_pkr=1, price_pkr=2, budget=3)
            self.assertEqual(predict_price(extra, self.cars, self.path), result)

    def test_invalid_reference_inputs_rejected_before_loading_model(self):
        for change in REFERENCE["T04"]["invalid_changes_to_T03"]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                predict_price({**CIVIC, **change}, self.cars, self.path.with_name("missing.joblib"))

    def test_imports_and_prediction_never_train(self):
        with patch("sklearn.pipeline.Pipeline.fit") as fit, patch("joblib.dump") as save:
            for module in ("car_data.py", "train.py", "predict.py"):
                runpy.run_path(str(PROJECT_DIR / module))
            predict_price(CIVIC, self.cars, self.path)
            fit.assert_not_called()
            save.assert_not_called()

    def test_non_positive_mehran_and_invalid_outputs(self):
        mehran = dict(brand="Suzuki", model="Mehran", year=2012, mileage_km=760000,
                      engine_cc=800, fuel_type="Petrol", transmission="Manual")
        with self.assertRaisesRegex(ValueError, "unavailable"):
            predict_price(mehran, self.cars, self.path)
        pipeline = load_model(self.cars, self.path)["pipeline"]
        for bad in (np.nan, np.inf, -np.inf, -100, 0, 0.4, None, "missing"):
            with self.subTest(value=bad), patch.object(pipeline, "predict", return_value=[bad]):
                with self.assertRaisesRegex(ValueError, "unavailable"):
                    predict_price(CIVIC, self.cars, self.path)

    def test_missing_corrupt_and_incompatible_files(self):
        other = self.path.with_name("bad.joblib")
        with self.assertRaisesRegex(FileNotFoundError, "train.py"):
            load_model(self.cars, other)
        other.write_bytes(b"not a joblib file")
        with self.assertRaisesRegex(ValueError, "train.py"):
            load_model(self.cars, other)
        old = dict(self.bundle["metadata"], versions={"scikit-learn": "old"})
        for invalid in (self.bundle["pipeline"], {}, dict(self.bundle, metrics={}),
                        dict(self.bundle, metadata=old), dict(self.bundle, test_results=None)):
            save_model(invalid, other)
            with self.assertRaisesRegex(ValueError, "train.py"):
                load_model(self.cars, other)
        other_data = self.cars.copy()
        other_data.attrs["data_sha256"] = "different"
        with self.assertRaisesRegex(ValueError, "do not match"):
            load_model(other_data, self.path)

    def test_failed_save_preserves_previous_model(self):
        path = self.path.with_name("previous.joblib")
        save_model(self.bundle, path)
        before = path.read_bytes()
        with patch("joblib.dump", side_effect=OSError("disk full")):
            with self.assertRaises(OSError):
                save_model(self.bundle, path)
        self.assertEqual(path.read_bytes(), before)

    def test_cache_reloads_on_replacement_and_checks_for_removal(self):
        other = self.path.with_name("replace.joblib")
        save_model(self.bundle, other)
        with patch("joblib.load", wraps=joblib.load) as read:
            load_model(self.cars, other)
            predict_price(CIVIC, self.cars, other)
            self.assertEqual(read.call_count, 1)
            save_model(self.bundle, other)
            load_model(self.cars, other)
            self.assertEqual(read.call_count, 2)
            other.unlink()
            with self.assertRaises(FileNotFoundError):
                load_model(self.cars, other)


if __name__ == "__main__":
    unittest.main()
