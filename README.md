# CarWise AI

Estimate the advertised price of a used car in Pakistan, check a seller’s asking price and compare alternatives within a budget. CarWise runs locally on Windows using a September 2026 snapshot of PakWheels listings.

![Python 3.12](https://img.shields.io/badge/Python-3.12-306998) ![Streamlit 1.68](https://img.shields.io/badge/Streamlit-1.68-B33C42) ![scikit-learn 1.8](https://img.shields.io/badge/scikit--learn-1.8-006951) ![SQLite](https://img.shields.io/badge/Storage-SQLite-365B66)

![CarWise dashboard showing listing counts, median asking price and market trends](screenshots/dashboard.png)

## Explore a car purchase

| Screen | What you can do |
| --- | --- |
| Dashboard | Filter by brand and year. Explore price trends, brand averages, mileage and transmission mix. A fifth chart compares predictions with held-out listing prices. |
| Predict Price | Select a vehicle configuration found in the dataset and enter its mileage. See an estimate in PKR and lakh alongside the model’s average test error. |
| Check Deal | Enter a seller’s demand to see the difference in rupees and as a percentage of the estimate. |
| Find Cars | Search historical listings within a budget. Filter by brand, model, fuel, transmission and engine size. Send a result to prediction or comparison. |
| Compare Cars | Compare two estimates side by side. Add both asking prices to see which has the lower percentage gap. |
| History | Save an estimate or checked deal locally. Reopen the original result, reuse its inputs or delete it after confirmation. |

### Screenshots

Use the linked titles to open full-size screenshots.

| [Price prediction](screenshots/prediction.png) | [Seller deal](screenshots/deal.png) |
| --- | --- |
| ![Honda Civic estimate with mileage limits and test error](screenshots/prediction.png) | ![Seller demand compared with the Civic estimate](screenshots/deal.png) |
| **[Budget search](screenshots/budget.png)** | **[Side-by-side comparison](screenshots/comparison.png)** |
| ![Petrol automatic listings within PKR 3 million](screenshots/budget.png) | ![Civic and Corolla prices and specifications](screenshots/comparison.png) |

<details>
<summary>Prediction history with demonstration records</summary>

![Two locally saved estimates with their original deal results](screenshots/history.png)

</details>

## Run on Windows

Download and extract the repository, or clone it with Git. Use 64-bit Windows and Python 3.12 with pip. The first installation requires internet access.

1. Double-click [setup.bat](setup.bat). It creates or reuses `.venv`, installs the [pinned packages](requirements.txt), checks the dataset and prepares SQLite. It trains a model only if the local one is missing or incompatible.
2. Double-click [run.bat](run.bat). The app opens in your default browser, usually at `http://127.0.0.1:8501`. If the port is busy, use the address printed in the CarWise window.
3. Keep the window open while using the app. Press **Ctrl+C** there to stop the server. For later sessions, use **run.bat** alone.

If Python 3.12 is missing but another Python with pip is available on the command line, setup can download a project-local Python 3.12 runtime using uv. The installed app works offline. Startup uses the saved model without installing packages or training again.

### Manual setup

Run these commands in PowerShell. No virtual environment activation is required.

```powershell
git clone https://github.com/AhamdRaza467/CarWise-AI.git
cd CarWise-AI
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe train.py
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address=127.0.0.1
```

### Train, predict and test

Run `train.py` again to replace the local model after an intentional data or environment change. Only load a Joblib file you trained yourself. To run the example prediction and automated tests from the project root, use the following commands.

```powershell
.\.venv\Scripts\python.exe predict.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

The example is a 2019 Honda Civic with a 1,800 cc petrol engine, automatic transmission and 75,000 km. The tested model estimates **PKR 5,441,753** (54.42 lakh). A demand of PKR 5,800,000 is PKR 358,247 above that estimate, a gap of **+6.58%**.

The 42 automated tests cover data validation, repeatable training, model loading, pricing rules, search, comparison, history and the Windows launcher. Tests that write or delete data use temporary files.

## Data and model

[Pakistan Used Cars Dataset: Prices & Specs 2026](https://www.kaggle.com/datasets/danishjmeo/pakistan-used-cars-dataset-prices-and-specs-2026) was collected by **Danish Javaid Meo** from PakWheels listings on 28 September 2026. The original content belongs to PakWheels and its users. The source specifies **education and research only**.

The included `cars.csv` retains all 10,589 rows and eight columns from `pakwheels_used_cars_2026_clean.csv`. Listing titles and URLs are omitted. To reproduce this input from the source, keep the following columns in original row order and save the result as `cars.csv` in the project root.

```text
brand,model,year,mileage_km,engine_cc,fuel_type,transmission,price_pkr
```

After removing 203 incomplete rows and 12 duplicates, CarWise filters for ten models, years 2010–2026 and engines from 600 to 2,000 cc. The remaining **4,175 listings** supply the dashboard, dropdowns, budget search and training data.

| Honda | Suzuki | Toyota |
| --- | --- | --- |
| City, Civic | Alto, Cultus, Mehran, Swift, Wagon R | Corolla, Vitz, Yaris |

### How the estimate works

The regression predicts `price_pkr` from seven inputs. A scikit-learn pipeline one-hot encodes the brand, model, fuel and transmission and standardizes the year, mileage and engine size. Preprocessing and multiple linear regression are fitted on the training rows only. Joblib stores the fitted pipeline, dataset identity, model version, metrics and test predictions together.

Seller demand and budget stay outside the model. A separate rule labels demands within ±5% of the rounded estimate as **Near estimate**, including both limits. The other labels are **Below estimate** and **Above estimate**. The 5% threshold is a comparison rule. It does not measure prediction uncertainty.

### Held-out results

An 80/20 split with random seed 42 produced 3,340 training rows and 835 test rows.

| Measure | Result |
| --- | ---: |
| Mean absolute error (MAE) | PKR 416,799.35 |
| Baseline MAE using the training median of PKR 3,397,500 | PKR 1,238,346.71 |
| R² | 0.867940 |
| Test listings within 5% of the estimate | 235 of 835 |

The average absolute error was about **4.17 lakh** on unseen listings. Individual errors can be larger. R² measures how much of the variation in test prices the model explains.

## Architecture

Python runs the app and its pricing rules. Streamlit renders the interface, Plotly draws the interactive charts, pandas and NumPy handle the data, and scikit-learn uses SciPy for numerical computation. SQLite stores only the predictions the user chooses to save.

```mermaid
flowchart LR
    CSV["cars.csv"] --> Data["Clean and validate listings"]
    Data --> Train["Train and evaluate regression"]
    Train --> Model["Local Joblib pipeline"]
    Model --> Predict["Price estimation"]
    Data --> Predict
    Data --> Rules["Budget search and comparison rules"]
    Data --> UI["Streamlit and Plotly"]
    Predict --> UI
    Rules --> UI
    UI <--> DB["SQLite history"]
```

### Repository layout

```text
CarWise-AI/
├── .streamlit/config.toml
├── assets/                 # Styles and local SVG artwork
├── screenshots/            # Six views of the running app
├── tests/                  # Automated tests and reference_cases.json
├── app.py                  # Screens, forms and navigation
├── car_data.py             # Shared data preparation and validation
├── train.py                # Training and evaluation
├── predict.py              # Model loading, prediction and CLI
├── rules.py                # Deal checks, search and comparison
├── history.py              # SQLite storage
├── launcher.py             # Environment checks and local server startup
├── cars.csv
├── requirements.txt
├── setup.bat
├── run.bat
├── .gitignore
└── README.md
```

The environment, trained model and `carwise.sqlite3` stay on the local machine. Browser sessions connected to the same server share one history. Retraining leaves previously saved estimates intact.

## Limitations and future work

These are advertised asking prices from one historical snapshot. Final transaction prices and current market conditions can differ. Condition, repair history, exact trim and location can affect a particular car’s value.

A future evaluation could report errors by model and price range, then measure how well the same pipeline performs on newer listings collected with permission.
