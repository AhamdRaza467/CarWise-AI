# Acceptance evidence

Start each run with the date, OS, Python and package versions, input data date, split seed and model version. The expected numbers are checks on a particular dataset and split. They must never become application defaults or returned predictions.

| Test and requirements | Action | Expected | Status | Observed and evidence |
| --- | --- | --- | --- | --- |
| T01 / D01, A01–05 | Train twice on the original file with seed 42. | Match the split and reproduce MAE within PKR 1,000 and R² within 0.002. Beat the median baseline. | Pass | [Both runs](#phase-3-evidence) matched all 835 predictions. |
| T02 / F01–04 | Open Dashboard. Filter by Honda, then reset. | Show 1,280 Honda records, then 4,175 records and a median of PKR 3,375,000. Model metrics stay fixed. | Pass | [Dashboard and filters](#phase-4-evidence) matched. |
| T03 / F05–06, B01 | Estimate the reference Civic, then enter 100,000 km. | Match the reference within PKR 100. Hide the old result on edit. Recalculate to about PKR 5,402,687. | Pass | [Both estimates](#phase-4-evidence) matched exactly. Edit and reset cleared the result. |
| T04 / D02–04, B01 | Try Toyota with Civic, −1 km and a blank or zero demand. | Reject the wrong model and mileage. Allow an estimate without a demand. Block a deal check with no valid demand. | Not run | [Car inputs passed](#phase-4-evidence). Seller demand checks remain pending. |
| T05 / F07, B02 | Check the Civic. Use the PKR 5 million example in Section 5 for the ±5% boundaries. | Show Above estimate for the Civic. Both boundaries count as Near. A rupee beyond either boundary changes the label. | Not run |  |
| T06 / F08–09, B03 | Try the 30 lakh example, then a PKR 1 budget. | Return 382 matches in the stated order, then a clear empty result. Never exceed the budget. | Not run |  |
| T07 / F10–11, B04 | Check the two gaps in Section 5, then equal gaps. Clear one seller’s demand. | Identify the 0.42% gap as lower, then show a tie. Finally, keep both estimates and hide the deal ranking. | Not run |  |
| T08 / F12–13, B05 | Save once, restart, view, cancel deletion and finally confirm. | One entry survives restart and cancellation. Confirmation removes only that entry. | Not run |  |
| T09 / Q01–08 | Run the checks in Section 7, including missing files. | Record the timings, verify offline access and restore each failed feature without losing saved results. | Not run | [Browser, speed and recovery checks](#phase-4-evidence) covered two screens on Linux. Windows and full demo pending. |
| T10 / O01–02 | If approved, add 15,000 km for one year to the Civic scenario. | Use a 2018 equivalent at 90,000 km. Expect about PKR 5,216,523. Stop if a later year falls outside the data. | Deferred |  |

## Phase 3 evidence

**19 December 2026 · Linux 6.18.64 · Python 3.12.14 · CSV dated 28 September 2026 · seed 42**

Clean environment with NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, scikit-learn 1.8.0, Joblib 1.5.3, Streamlit 1.68.0 and Plotly 7.2.0. The student approved the Phase 2 design before this run. Only the data and AI foundation was exercised.

**T01 · Pass** — Ran `python train.py` twice. Compared the two Joblib bundles before and after replacement. Metrics and all 835 indexed actual/predicted pairs matched exactly. The largest prediction difference was PKR 0. The two UTC model versions were `2026-12-19T17:16:44.826804+00:00` and `2026-12-19T17:16:46.325093+00:00`.

Terminal results shared by both runs

```text
CSV: 10,589 | Incomplete: 203 | Duplicates: 12 | Filtered out: 6,199
Eligible: 4,175 | Train: 3,340 | Test: 835
MAE: PKR 416,799.35 (4.17 lakh)
R squared: 0.867940
Training median: PKR 3,397,500
Median baseline MAE: PKR 1,238,346.71
Within 5% of estimate: 235 / 835
```

**Automated checks** — `python -m unittest discover -s tests -v` ran [19 tests](../tests/test_core.py) in 0.486 s. All passed. The tests independently checked the training-only encoder and scaler, changed held-out prices without changing predictions, and recomputed metrics from the saved pairs. Importing and predicting did not fit or save a model.

| Scope | Command or input | Actual result |
| --- | --- | --- |
| T03 · Python pass | `python predict.py` and `python predict.py --mileage-km 100000` | Civic 2019 at 75,000 and 100,000 km returned PKR 5,441,753 and 5,402,687. Both matched exactly. |
| T04 · Python pass | Invalid changes from [reference cases](reference_cases.json), exact six-field matching, Civic mileage endpoints and invalid outputs | All six invalid changes rejected. Both 9 and 720,000 km accepted. The 2012 Mehran at 760,000 km, non-finite values and results rounding to zero were blocked. |
| T07 · Estimate only | `python predict.py --brand Toyota --model Corolla --year 2019 --engine-cc 1600 --mileage-km 80000` | PKR 5,078,752. Comparison and deal features were outside this run. |
| T09 · Python file checks | Missing or malformed CSV, missing, corrupt, incompatible or replaced model, simulated failed save | Invalid files rejected. Cache refreshed on replacement. Failed save preserved the previous model. |
| Dependencies | `python -m pip check` and Windows x64 CPython 3.12 wheel resolution using pip dry run | No broken requirements. Windows packages resolved. Execution was on Linux only. |

The model stays local and is excluded from Git.

## Phase 4 evidence

**20 December 2026 · Linux 6.18.64 · Python 3.12.14 · Chromium 156.0.8078.79 · CSV dated 28 September 2026 · seed 42**

Ran `python -m streamlit run app.py` using the [pinned packages](../requirements.txt), including Streamlit 1.68.0 and Plotly 7.2.0. The local model version was `2026-12-19T17:16:46.325093+00:00`. The model, original CSV and Word document had identical SHA-256 hashes before and after the run. `python -m pip check` found no broken dependencies. All 19 tests passed with `python -m unittest discover -s tests -v`.

| Browser check | Observed result |
| --- | --- |
| T02 · [Dashboard](screenshots/dashboard.png) | 4,175 listings across ten models. Minimum, median and maximum prices were PKR 330,000, 3,375,000 and 10,800,000. Honda gave 1,280 listings, Honda plus 2019 gave 95 and 2019 alone gave 293. Reset restored the totals. |
| T02 · [Market charts](screenshots/charts.png) and [model performance](screenshots/performance.png) | All five charts showed hover values. Mileage points and transmission totals followed the filters. All 835 test points and the equality line stayed separate. MAE was PKR 416,799, R² was 0.868 and median baseline MAE was PKR 1,238,347. The 3,340 / 835 split stayed fixed. |
| T03 · [Civic estimate](screenshots/civic.png) | Honda Civic 2019, 1,800 cc, petrol, automatic at 75,000 km gave PKR 5,441,753 (54.42 lakh). Changing mileage hid the price before submission. At 100,000 km the estimate was PKR 5,402,687. Both matched the [reference](reference_cases.json). |
| T03 · Navigation and resets | Dashboard shortcut and sidebar worked. Filters, vehicle and result survived a round trip. Clearing each dropdown removed its dependent values and the old price. Reset emptied all seven fields. Tab showed focus and Enter activated Reset filters. |
| T04 · Car checks only | Toyota excluded Civic. The 2019 Civic offered 1,500 and 1,800 cc. The form rejected missing details, blank mileage, −1, 125.5, nan, malformed commas, 8 and 720,001 km without losing the valid choices. The 2012 Mehran at 760,000 km showed an unavailable estimate. |
| T09 · Recovery in a disposable copy | Tested missing CSV, missing columns, a no-match filter using a reduced CSV, and missing and corrupt models. Market data remained usable without a model. Prediction was disabled. Restoring the local files and using Retry recovered the Civic result. |
| T09 · Browser and speed | Chromium ran with non-local HTTP requests blocked. None were attempted and no page errors occurred. Ten warm clicks to visible results took 1.059, 1.099, 1.021, 1.003, 1.063, 0.943, 0.958, 1.030, 0.958 and 0.883 seconds on the Linux cloud machine. |

Checked the layout at 1366 × 768, 1024 × 768, 820 × 800, 390 × 844 and 320 × 650. Fixed a clipped sidebar label, a hidden mobile menu button and a missing final year label. The narrow layout stacks the result under the form. Windows laptop timing and the full offline demo are still pending.

### Browser screenshots

![Dashboard at 1366 × 768](screenshots/dashboard.png)

![Civic prediction at 1366 × 768](screenshots/civic.png)

| Dashboard at 390 × 844 | Car details | Estimate after scrolling |
| --- | --- | --- |
| ![Mobile dashboard](screenshots/mobile-dashboard.png) | ![Mobile prediction inputs](screenshots/mobile-form.png) | ![Mobile result](screenshots/mobile-civic.png) |

## Reporting a result

Use Pass, Fail, Blocked, Not run or Deferred. Include the command or user action, the actual value, and a relative evidence path. Store small reproducible logs or local screenshots without personal data. Do not call the full demo complete if any core test remains unverified. T10 applies only when approved.

## Specific checks to add during implementation

- Verify all 7 feature columns and the absence of price in X. Drop incomplete rows and duplicates before the same selection and split as the starter. Test unseen categories without accepting unsupported car configurations.
- For PKR 5,000,000, verify the four exact boundary values in reference_cases.json. Classify before percentage rounding. Separate seller demand from input features by changing only that number and confirming the estimate stays fixed.
- Select a different brand after predicting. Check that incompatible fields clear and the last estimate disappears immediately. Confirm that a search result keeps its own price when moved into comparison and that replacing A leaves B unchanged.
- Test a tied percentage, a missing demand, a negative mileage, a fractional mileage, an out-of-range model year, an impossible engine and an empty filter result. Simulate failed saves and missing files in disposable copies.
- Run an actual browser at 1366 × 768, 100% zoom. Look for clipped controls, misleading chart axes, keyboard focus and messages on all screens. Recheck at a narrower width. A passing Python test cannot verify visual layout.
- Measure 10 warm predictions and 10 warm budget searches separately. Record the timings and device. Verify history across a restart and the offline demo after setup. If the Windows laptop is unavailable, mark the device-specific checks pending.
- Make the last run from a fresh extraction. Never bundle personal history, a virtual environment or an unverified external model.

## Limits

The SRS is the acceptance authority. If the approved scope changes, record the reason before updating the corresponding tests. Do not relax a tolerance to hide a failed result.
