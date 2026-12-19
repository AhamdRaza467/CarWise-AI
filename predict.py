"""Run train.py first. Edit the sample car below to try another prediction."""
from pathlib import Path

import joblib
import pandas as pd

folder = Path(__file__).resolve().parent
saved_model = folder / "car_model.joblib"
if not saved_model.exists():
    raise SystemExit("Run train.py first to create car_model.joblib.")

# Load only the model you created yourself with train.py.
model = joblib.load(saved_model)
car = pd.DataFrame([{
    "brand": "Honda",
    "model": "Civic",
    "year": 2019,
    "mileage_km": 75000,
    "engine_cc": 1800,
    "fuel_type": "Petrol",
    "transmission": "Automatic"
}])

# Check the example against the range supported by this starter model.
available = pd.read_csv(folder / "cars.csv")
available = available[available["year"].between(2010, 2026)]
available = available[available["engine_cc"].between(600, 2000)]
available = available.dropna()
sample = car.iloc[0]
if not 2010 <= sample["year"] <= 2026 or not 600 <= sample["engine_cc"] <= 2000:
    raise SystemExit("Choose a year from 2010 to 2026 and an engine from 600 to 2000 cc.")
if sample["mileage_km"] < 0:
    raise SystemExit("Mileage must be zero or higher.")
if sample["model"] not in ["Corolla", "Yaris", "Vitz", "Civic", "City",
                            "Alto", "Cultus", "Swift", "Wagon R", "Mehran"]:
    raise SystemExit("Choose one of the ten car models listed in README.txt.")
for column in ["brand", "model", "transmission", "fuel_type"]:
    available = available[available[column] == sample[column]]
if available.empty:
    raise SystemExit("This combination is missing from the data. Check spelling in cars.csv.")

price = model.predict(car)[0]
print(car.iloc[0].to_string())
print(f"Estimated asking price in September 2026: PKR {price:,.0f}")
print(f"About {price / 100000:.2f} lakh")
