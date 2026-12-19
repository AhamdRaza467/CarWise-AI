"""Train a used car asking-price model on the September 2026 PakWheels data."""
from pathlib import Path

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

folder = Path(__file__).resolve().parent
cars = pd.read_csv(folder / "cars.csv")
print("Rows in CSV:", len(cars))

# 1. Keep the columns needed for the project and remove incomplete or repeated rows.
categories = ["brand", "model", "fuel_type", "transmission"]
numbers = ["year", "mileage_km", "engine_cc"]
features = categories + numbers
cars = cars[features + ["price_pkr"]].dropna().drop_duplicates()

# 2. Start with ten common models in a limited year and engine range.
models = ["Corolla", "Yaris", "Vitz", "Civic", "City",
          "Alto", "Cultus", "Swift", "Wagon R", "Mehran"]
cars = cars[cars["model"].isin(models)]
cars = cars[cars["year"].between(2010, 2026)]
cars = cars[cars["engine_cc"].between(600, 2000)]
print("Rows used:", len(cars))

# 3. X contains car details. y contains the seller's asking price in PKR.
X = cars[features]
y = cars["price_pkr"]
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.20, random_state=42
)
print("Training rows:", len(X_train), "| Test rows:", len(X_test))

# 4. Turn text into 0/1 columns and put numeric inputs on a similar scale.
# Both steps learn only from training rows when we call fit.
prepare = ColumnTransformer([
    ("text", OneHotEncoder(handle_unknown="ignore"), categories),
    ("numbers", StandardScaler(), numbers)
])
model = make_pipeline(prepare, LinearRegression())
model.fit(X_train, y_train)

# 5. Compare predictions with the prices we set aside.
predicted = model.predict(X_test)
mae = mean_absolute_error(y_test, predicted)
print(f"Mean absolute error: PKR {mae:,.0f} ({mae / 100000:.2f} lakh)")
print(f"R squared: {r2_score(y_test, predicted):.3f}")
print("\nFirst test car:")
print(X_test.iloc[0].to_string())
print(f"Predicted demand: PKR {predicted[0]:,.0f}")
print(f"Listed demand:    PKR {y_test.iloc[0]:,.0f}")

# 6. Save the preparation steps and the trained model together.
joblib.dump(model, folder / "car_model.joblib")
print("\nSaved car_model.joblib. Run predict.py to try another car.")
