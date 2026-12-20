"""History tests use only temporary SQLite files, models and test records."""

from contextlib import closing
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

import history
from car_data import PROJECT_DIR, load_data
from predict import predict_price
from rules import evaluate_deal
from train import save_model, train_model

REFERENCE = json.loads(Path(__file__).with_name("reference_cases.json").read_text(encoding="utf-8"))
CIVIC = REFERENCE["T03"]["car"]


class HistoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cars = load_data()
        cls.bundle = train_model(cls.cars)

    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.db = Path(folder.name) / "carwise.sqlite3"
        self.model = self.db.with_name("test.joblib")
        save_model(self.bundle, self.model)
        self.result = predict_price(CIVIC, self.cars, self.model)
        self.deal = evaluate_deal(self.result["estimate_pkr"], REFERENCE["T05"]["civic_demand_pkr"])

    def save(self, key, deal=None, result=None):
        return history.save_prediction(
            key, CIVIC, self.result if result is None else result, deal,
            cars=self.cars, db_path=self.db, model_path=self.model,
        )

    def test_initialization_and_estimate_only(self):
        self.assertFalse(self.db.exists())
        self.assertEqual(history.list_predictions(self.db), [])
        self.assertTrue(self.db.is_file())
        self.assertTrue(self.save("plain"))
        row = history.get_prediction("plain", self.db)
        self.assertEqual(len(row), 18)
        self.assertEqual({k: row[k] for k in CIVIC}, CIVIC)
        self.assertEqual(row["estimate_pkr"], self.result["estimate_pkr"])
        for field in ("demand_pkr", "gap_pkr", "gap_percent", "deal_label"):
            self.assertIsNone(row[field])
        self.assertEqual(history.reuse_prediction(row, self.cars), (CIVIC, None))

    def test_checked_snapshot_and_newest_first(self):
        self.save("first")
        self.save("second", self.deal)
        rows = history.list_predictions(self.db)
        self.assertEqual([r["id"] for r in rows], ["second", "first"])
        row = rows[0]
        self.assertGreaterEqual(row["saved_at"], rows[1]["saved_at"])
        self.assertTrue(row["saved_at"].endswith("+00:00"))
        for field in ("demand_pkr", "gap_pkr", "gap_percent"):
            self.assertEqual(row[field], self.deal[field])
        self.assertEqual(row["deal_label"], self.deal["status"])
        self.assertEqual(row["threshold_percent"], 5)
        self.assertEqual(row["test_mae_pkr"], self.result["mae_pkr"])
        self.assertEqual(row["data_date"], self.result["dataset_date"])
        self.assertEqual(row["model_version"], self.result["model_version"])

    def test_repeated_clicks_do_not_duplicate_or_overwrite(self):
        self.assertTrue(self.save("click"))
        original = history.get_prediction("click", self.db)
        self.assertFalse(self.save("click"))
        with self.assertRaises(ValueError):
            self.save("click", self.deal)
        self.assertEqual(history.list_predictions(self.db), [original])

    def test_restart_in_another_process(self):
        self.save("persistent", self.deal)
        code = ("import history, json, sys; "
                "print(json.dumps(history.get_prediction('persistent', sys.argv[1])))")
        data = subprocess.check_output([sys.executable, "-B", "-c", code, str(self.db)],
                                       text=True, cwd=PROJECT_DIR)
        self.assertEqual(json.loads(data), history.get_prediction("persistent", self.db))

    def test_use_again_and_edit_leave_original_unchanged(self):
        self.save("old", self.deal)
        original = history.get_prediction("old", self.db)
        inputs, demand = history.reuse_prediction(original, self.cars)
        self.assertEqual((inputs, demand), (CIVIC, self.deal["demand_pkr"]))
        inputs["mileage_km"] = REFERENCE["T03"]["changed_mileage_km"]
        updated = predict_price(inputs, self.cars, self.model)
        self.assertEqual(updated["estimate_pkr"], REFERENCE["T03"]["changed_estimate_pkr"])
        self.assertEqual(history.get_prediction("old", self.db), original)
        with self.assertRaises(ValueError):
            history.reuse_prediction(dict(original, brand="Toyota"), self.cars)

    def test_missing_model_and_retraining_preserve_saved_values(self):
        self.save("old", self.deal)
        original = history.get_prediction("old", self.db)
        self.model.rename(self.model.with_suffix(".backup"))
        with self.assertRaises(FileNotFoundError):
            self.save("missing")
        self.assertEqual(history.get_prediction("old", self.db), original)
        save_model(train_model(self.cars), self.model)
        with self.assertRaisesRegex(ValueError, "out of date"):
            self.save("stale")
        self.assertEqual(history.list_predictions(self.db), [original])
        self.assertNotEqual(predict_price(CIVIC, self.cars, self.model)["model_version"],
                            original["model_version"])

    def test_invalid_estimates_and_deals_cannot_be_saved(self):
        for value in (0, -1, float("inf"), float("nan"), self.result["estimate_pkr"] + 1):
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.save("invalid", result=dict(self.result, estimate_pkr=value))
        for change in ({"status": "Near estimate"}, {"demand_pkr": 0}, {"gap_pkr": 1}):
            with self.assertRaises(ValueError):
                self.save("invalid", dict(self.deal, **change))
        with self.assertRaises(ValueError):
            self.save("")
        with self.assertRaises(ValueError):
            self.save("overflow", evaluate_deal(self.result["estimate_pkr"], 2**63))
        self.assertEqual(history.list_predictions(self.db), [])

    def test_cancel_and_confirm_delete_only_selected_id(self):
        self.save("keep")
        self.save("remove", self.deal)
        self.assertFalse(history.delete_prediction("remove", db_path=self.db))
        self.assertFalse(history.delete_prediction("remove", confirmed=False, db_path=self.db))
        self.assertEqual(len(history.list_predictions(self.db)), 2)
        self.assertFalse(history.delete_prediction("' OR 1=1 --", confirmed=True, db_path=self.db))
        self.assertTrue(history.delete_prediction("remove", confirmed=True, db_path=self.db))
        self.assertIsNone(history.get_prediction("remove", self.db))
        self.assertEqual([r["id"] for r in history.list_predictions(self.db)], ["keep"])

    def test_write_lock_and_retry(self):
        self.save("existing")
        with closing(sqlite3.connect(self.db)) as locked:
            locked.execute("BEGIN IMMEDIATE")
            with self.assertRaises(history.HistoryError):
                self.save("retry")
            self.assertIsNone(history.get_prediction("retry", self.db))
            locked.rollback()
        self.assertTrue(self.save("retry"))
        self.assertFalse(self.save("retry"))
        self.assertEqual(len(history.list_predictions(self.db)), 2)

    def test_transaction_rollback(self):
        self.save("existing")
        with self.assertRaises(history.HistoryError):
            with history.database(self.db) as db:
                db.execute("DELETE FROM predictions WHERE id = ?", ("existing",))
                db.execute("SELECT * FROM missing_table")
        self.assertIsNotNone(history.get_prediction("existing", self.db))

    def test_incompatible_table_is_preserved(self):
        with closing(sqlite3.connect(self.db)) as db, db:
            db.execute("CREATE TABLE predictions (id TEXT PRIMARY KEY, saved_at TEXT)")
            db.execute("INSERT INTO predictions VALUES (?, ?)", ("existing", "yesterday"))
        original = self.db.read_bytes()
        with self.assertRaises(history.HistoryError):
            history.list_predictions(self.db)
        with self.assertRaises(history.HistoryError):
            history.delete_prediction("existing", confirmed=True, db_path=self.db)
        self.assertEqual(self.db.read_bytes(), original)

    def test_damaged_file_and_inaccessible_folder(self):
        contents = b"Damaged test database. Must never be overwritten."
        self.db.write_bytes(contents)
        with self.assertRaises(history.HistoryError):
            history.list_predictions(self.db)
        with self.assertRaises(history.HistoryError):
            self.save("new")
        self.assertEqual(self.db.read_bytes(), contents)
        with self.assertRaises(history.HistoryError):
            history.list_predictions(self.db.parent / "missing" / self.db.name)


if __name__ == "__main__":
    unittest.main()
