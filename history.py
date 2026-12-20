"""Local, immutable prediction snapshots. Only Save and confirmed Delete change rows."""

from contextlib import closing, contextmanager
from datetime import datetime, timezone
from pathlib import Path
import sqlite3

from car_data import FEATURES, MODEL_PATH, PROJECT_DIR, load_data, validate_car
from predict import predict_price
from rules import THRESHOLD_PERCENT, evaluate_deal, positive_pkr

DB_PATH = PROJECT_DIR / "carwise.sqlite3"
REQUIRED_COLUMNS = {
    "id", "saved_at", *FEATURES, "estimate_pkr", "demand_pkr", "gap_pkr", "gap_percent",
    "deal_label", "threshold_percent", "test_mae_pkr", "data_date", "model_version",
}

CREATE_TABLE = """
CREATE TABLE IF NOT EXISTS predictions (
    id TEXT PRIMARY KEY NOT NULL,
    saved_at TEXT NOT NULL,
    brand TEXT NOT NULL,
    model TEXT NOT NULL,
    year INTEGER NOT NULL,
    engine_cc INTEGER NOT NULL,
    mileage_km INTEGER NOT NULL CHECK (mileage_km >= 0),
    fuel_type TEXT NOT NULL,
    transmission TEXT NOT NULL,
    estimate_pkr INTEGER NOT NULL CHECK (estimate_pkr > 0),
    demand_pkr INTEGER CHECK (demand_pkr > 0),
    gap_pkr INTEGER,
    gap_percent REAL,
    deal_label TEXT,
    threshold_percent REAL NOT NULL,
    test_mae_pkr REAL NOT NULL,
    data_date TEXT NOT NULL,
    model_version TEXT NOT NULL,
    CHECK (
        (demand_pkr IS NULL AND gap_pkr IS NULL AND gap_percent IS NULL AND deal_label IS NULL)
        OR
        (demand_pkr IS NOT NULL AND gap_pkr IS NOT NULL AND gap_percent IS NOT NULL
         AND deal_label IS NOT NULL AND gap_pkr = demand_pkr - estimate_pkr)
    )
)
"""

INSERT = """
INSERT INTO predictions (
    id, saved_at, brand, model, year, engine_cc, mileage_km, fuel_type, transmission,
    estimate_pkr, demand_pkr, gap_pkr, gap_percent, deal_label,
    threshold_percent, test_mae_pkr, data_date, model_version
) VALUES (
    :id, :saved_at, :brand, :model, :year, :engine_cc, :mileage_km, :fuel_type, :transmission,
    :estimate_pkr, :demand_pkr, :gap_pkr, :gap_percent, :deal_label,
    :threshold_percent, :test_mae_pkr, :data_date, :model_version
) ON CONFLICT(id) DO NOTHING
"""


class HistoryError(Exception):
    """A database problem the app can report without exposing a traceback."""


@contextmanager
def database(db_path=None):
    """Open briefly, commit on success and roll back on failure. Never replace a bad file."""
    path = DB_PATH if db_path is None else Path(db_path)
    try:
        with closing(sqlite3.connect(path, timeout=1)) as db, db:
            db.row_factory = sqlite3.Row
            if db.execute("PRAGMA quick_check(1)").fetchone()[0] != "ok":
                raise HistoryError("History failed its integrity check. Keep the original file for recovery.")
            db.execute(CREATE_TABLE)
            columns = db.execute("PRAGMA table_info(predictions)").fetchall()
            names = {row["name"] for row in columns}
            primary_key = [row["name"] for row in columns if row["pk"]]
            if not REQUIRED_COLUMNS.issubset(names) or primary_key != ["id"]:
                raise HistoryError("Unknown History format. Keep the original database for recovery.")
            yield db
    except sqlite3.Error as error:
        if getattr(error, "sqlite_errorcode", None) in (sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED):
            raise HistoryError("History is busy. Wait a moment and retry.") from error
        raise HistoryError("Cannot access carwise.sqlite3. Check the file and folder permissions. "
                           "Keep the original database for recovery.") from error


def save_prediction(prediction_id, car, result, deal=None, *, cars=None, db_path=None, model_path=MODEL_PATH):
    """Save the exact result once, even when a click or failed request is retried."""
    if not isinstance(prediction_id, str) or not prediction_id.strip():
        raise ValueError("Missing prediction ID.")
    if cars is None:
        cars = load_data()
    inputs = validate_car(car, cars)
    # Check a fresh estimate against the displayed result only on an explicit Save.
    current = predict_price(inputs, cars, model_path)
    if not isinstance(result, dict) or current != result:
        raise ValueError("The estimate is out of date. Estimate the car again before saving.")
    if deal is not None:
        if not isinstance(deal, dict) or evaluate_deal(current["estimate_pkr"], deal.get("demand_pkr")) != deal:
            raise ValueError("Check the seller demand again before saving.")
        if deal["demand_pkr"] > 2**63 - 1:
            raise ValueError("The seller demand is too large to store.")
    deal = deal or {}
    row = {
        **inputs, "id": prediction_id, "saved_at": datetime.now(timezone.utc).isoformat(),
        "estimate_pkr": current["estimate_pkr"], "demand_pkr": deal.get("demand_pkr"),
        "gap_pkr": deal.get("gap_pkr"), "gap_percent": deal.get("gap_percent"),
        "deal_label": deal.get("status"), "threshold_percent": THRESHOLD_PERCENT,
        "test_mae_pkr": float(current["mae_pkr"]), "data_date": current["dataset_date"],
        "model_version": current["model_version"],
    }
    with database(db_path) as db:
        inserted = db.execute(INSERT, row).rowcount == 1
        if not inserted:
            old = db.execute("SELECT * FROM predictions WHERE id = ?", (prediction_id,)).fetchone()
            if any(old[key] != value for key, value in row.items() if key != "saved_at"):
                raise ValueError("This ID belongs to another result. Estimate the car again.")
    return inserted


def list_predictions(db_path=None):
    with database(db_path) as db:
        rows = db.execute("SELECT * FROM predictions ORDER BY saved_at DESC, rowid DESC")
        return [dict(row) for row in rows]


def get_prediction(prediction_id, db_path=None):
    with database(db_path) as db:
        row = db.execute("SELECT * FROM predictions WHERE id = ?", (prediction_id,)).fetchone()
        return dict(row) if row else None


def reuse_prediction(record, cars):
    """Copy only validated inputs and the optional asking price into an editable draft."""
    demand = record["demand_pkr"]
    return validate_car(record, cars), positive_pkr(demand) if demand is not None else None


def delete_prediction(prediction_id, *, confirmed=False, db_path=None):
    if confirmed is not True:
        return False
    with database(db_path) as db:
        deleted = db.execute("DELETE FROM predictions WHERE id = ?", (prediction_id,)).rowcount
    return deleted == 1
