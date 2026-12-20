# Acceptance evidence

Start each run with the date, OS, Python and package versions, input data date, split seed and model version. The expected numbers are checks on a particular dataset and split. They must never become application defaults or returned predictions.

The [Phase 7 Windows run](#phase-7-evidence) is the latest evidence for T01–T09. Earlier sections retain the results and open items from each original run.

| Test and requirements | Action | Expected | Status | Observed and evidence |
| --- | --- | --- | --- | --- |
| T01 / D01, A01–05 | Train twice on the original file with seed 42. | Match the split and reproduce MAE within PKR 1,000 and R² within 0.002. Beat the median baseline. | Pass | [Both runs](#phase-3-evidence) matched all 835 predictions. |
| T02 / F01–04 | Open Dashboard. Filter by Honda, then reset. | Show 1,280 Honda records, then 4,175 records and a median of PKR 3,375,000. Model metrics stay fixed. | Pass | [Dashboard and filters](#phase-4-evidence) matched. |
| T03 / F05–06, B01 | Estimate the reference Civic, then enter 100,000 km. | Match the reference within PKR 100. Hide the old result on edit. Recalculate to about PKR 5,402,687. | Pass | [Both estimates](#phase-4-evidence) matched exactly. Edit and reset cleared the result. |
| T04 / D02–04, B01 | Try Toyota with Civic, −1 km and a blank or zero demand. | Reject the wrong model and mileage. Allow an estimate without a demand. Block a deal check with no valid demand. | Pass | [Phase 5](#phase-5-evidence) · Invalid demands blocked, valid car estimate kept. |
| T05 / F07, B02 | Check the Civic. Use the PKR 5 million example in Section 5 for the ±5% boundaries. | Show Above estimate for the Civic. Both boundaries count as Near. A rupee beyond either boundary changes the label. | Pass | [Phase 5](#phase-5-evidence) · Civic and all four boundary checks matched. |
| T06 / F08–09, B03 | Try the 30 lakh example, then a PKR 1 budget. | Return 382 matches in the stated order, then a clear empty result. Never exceed the budget. | Pass | [Phase 5](#phase-5-evidence) · 382 rows, 39 pages, empty state and transfers verified. |
| T07 / F10–11, B04 | Check the two gaps in Section 5, then equal gaps. Clear one seller’s demand. | Identify the 0.42% gap as lower, then show a tie. Finally, keep both estimates and hide the deal ranking. | Pass | [Phase 5](#phase-5-evidence) · Lower gap, tie, missing demand and replacement passed. |
| T08 / F12–13, B05 | Save once, restart, view, cancel deletion and finally confirm. | One entry survives restart and cancellation. Confirmation removes only that entry. | Pass | [Phase 6](#phase-6-evidence) · Both saves, restart, retraining, reuse, retry and deletion verified. |
| T09 / Q01–08 | Run the checks in Section 7, including missing files. | Record the timings, verify offline access and restore each failed feature without losing saved results. | Pass | [Windows run](#phase-7-evidence) using isolated offline tests. All 20 warm actions finished within two seconds. The laptop's network settings stayed unchanged. |
| T10 / O01–02 | If approved, add 15,000 km for one year to the Civic scenario. | Use a 2018 equivalent at 90,000 km. Expect about PKR 5,216,523. Stop if a later year falls outside the data. | Deferred |  |

## Phase 7 evidence

**20 December 2026 · Windows x64 build 26200 · Python 3.12.16 · pip 26.3.1 · SQLite 3.55.0 · Chrome 158.0.8127.108**

**Data dated 28 September 2026 · Seed 42 · Final local model 2026-12-20T07:50:49.319037+00:00**

The project-local Python installation left the system's Python 3.14.3 unchanged. Imports and `pip check` passed with NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, scikit-learn 1.8.0, Joblib 1.5.3, Streamlit 1.68.0 and Plotly 7.2.0. The original CSV and Word document retained their SHA-256 hashes.

**42 tests passed in 20.207 seconds** across [25 core tests](../tests/test_core.py), [12 SQLite tests](../tests/test_history.py) and [5 launcher tests](../tests/test_launcher.py). The following PowerShell commands were exercised from the project folder. The two explicit training runs were for T01. Routine startup uses only `run.bat`.

```powershell
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe train.py
.\.venv\Scripts\python.exe train.py
.\.venv\Scripts\python.exe predict.py
.\.venv\Scripts\python.exe predict.py --mileage-km 100000
.\setup.bat
.\run.bat
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

| Test | Windows observations |
| --- | --- |
| T01 | 10,589 raw rows, 203 incomplete, 12 duplicates, 6,199 filtered out. Split 4,175 eligible listings into 3,340 training and 835 test rows. The 07:48:12 and 07:48:20 UTC runs produced identical metrics and all 835 held-out pairs matched exactly. Reloaded the fitted one-hot encoder, scaler and multiple linear regression with seven inputs. |
| T01 scores | MAE PKR 416,799.35, R² 0.867940, training median PKR 3,397,500, baseline MAE PKR 1,238,346.71. 235 of 835 were within 5%. R² measures fit. The deal band is a comparison rule. |
| T02 | [Dashboard](screenshots/windows-dashboard.png) showed 4,175 listings and PKR 3,375,000 median. Honda gave 1,280, Honda plus 2019 gave 95 and all brands in 2019 gave 293. Keyboard Reset restored all rows. Checked hover text on all five plots, 835 test points, the equality line and unchanged R². |
| T03–T04 | The Civic returned PKR 5,441,753 at 75,000 km and PKR 5,402,687 at 100,000 km in both CLI and browser. Mileage and brand edits cleared the result. Reset cleared the form. Toyota excluded Civic. Empty, −1, 125.5 and 720,001 km failed. Core tests covered the unsupported engine, range endpoints and invalid model outputs. |
| T05 | A [PKR 5,800,000 demand](screenshots/windows-deal-mobile.png) gave +PKR 358,247, +6.58%, Above estimate. Tested Below and Near, rejected blank, zero, negative and fractional demands, and kept the estimate after demand edits. Both 5% boundaries and the adjacent rupees passed in Python. |
| T06 | PKR 3,000,000, Automatic and Petrol gave 382 matches. The first was a 2021 Cultus, 69,300 km, PKR 3,000,000. Next, Previous, direct page 39 with two results and a return from Dashboard worked. Adding Suzuki, Cultus and 1,000 cc returned 16 matches on two pages, starting on page one. PKR 1 gave no matches. Verified Reset and transfers to prediction and both comparison slots. |
| T07 | [Civic vs. Corolla](screenshots/windows-compare.png) showed PKR 363,001 difference. With a PKR 5,100,000 demand, the Corolla estimate of PKR 5,078,752 had the lower gap at +0.42%. Equal rounded gaps tied. Clearing a demand kept the difference and removed the ranking. Manual estimates, Replace, individual resets and Reset both worked. |
| T08 | The local database passed its integrity check with 18 columns and zero records at setup. Used temporary databases for all Save and Delete tests. A write lock preserved the result for Retry. Duplicate saves were blocked. Saved a checked deal and a separate estimate. Both survived a server restart, missing data and missing model. View, Use Again, Cancel and confirmed deletion preserved the other record. Python tests also verified unchanged snapshots after retraining. |

### T09 on Windows

- **Installation and recovery.** Extracted the application files into a disposable folder with a space in its name, added the Phase 7 changes and ran [setup.bat](../setup.bat) from outside it. It created a fresh environment, model and database. Its local model version was `2026-12-20T07:48:06.608722+00:00`. Running without an environment stopped with setup instructions. Missing CSV, missing columns and missing or corrupt model tests used copies. History stayed readable, search still returned 382 matches without a model and Retry restored prediction after file recovery.
- **Repeat launch.** The Windows user could not read the first sandbox-generated model. Explicit setup rebuilt it under the laptop account with the same scores. A subsequent setup with the package index disabled and [run.bat](../run.bat) kept the SHA-256 hash unchanged. The launcher checked the packages and model before opening Chrome. The health endpoint returned `ok` on 127.0.0.1 port 8501. With that port occupied the port selector returned 8502.
- **Offline and layout.** An isolated Chrome test blocked external requests and restricted name resolution to local addresses. The test server also blocked outgoing connections to non-loopback IPs. The six screens worked with local assets and no external requests. The laptop stayed connected and no system network settings changed. Inspected desktop at 1366 × 768 and narrow browser viewports at 390 × 844 and 320 × 650. Checked the keyboard focus outline and Enter on Reset. These were browser sizes on Windows, without a physical phone.
- **Performance.** Measured from a warm button click until the new estimate or the tenth listing was visible. Alternated Civic mileage between 100,000 and 75,000 km and automatic petrol budgets between PKR 2,999,999 and 3,000,000. Both groups met the requirement of at least 9 of 10 within 2 seconds. Removing an extra prediction rerun reduced the observed range from 893–987 ms to 347–454 ms.

| Action | Ten measured times in milliseconds | Within 2 seconds |
| --- | --- | --- |
| Estimate Price | 445, 384, 407, 437, 391, 417, 347, 450, 454, 429 | 10/10 |
| Search | 592, 946, 951, 1008, 983, 961, 955, 985, 533, 567 | 10/10 |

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

## Phase 5 evidence

**20 December 2026 · Linux 6.18.64 · Python 3.12.14 · Chromium 156.0.8078.79 · CSV dated 28 September 2026 · seed 42**

Used the [same dependencies](../requirements.txt) as Phase 4, including Streamlit 1.68.0 and Plotly 7.2.0. The app used local model `2026-12-19T17:16:46.325093+00:00`. The SHA-256 hashes of the model, CSV and Word file were unchanged.

Ran `python -m unittest discover -s tests -v` against [the core tests](../tests/test_core.py). All **25 tests passed**. The tests use temporary training files and read [the reference cases](reference_cases.json). The running app uses the original eligible listings and the saved model.

| Check | Observed result |
| --- | --- |
| T04 · Validation | The [car input checks](#phase-4-evidence) passed again. Blank, zero, negative and fractional demands and budgets were rejected. A car could be estimated without a demand. Editing the car cleared its estimate and old demand. |
| T05 · [Check Deal](screenshots/check-deal.png) | Civic estimate PKR 5,441,753, demand PKR 5,800,000, gap +PKR 358,247 (+6.58%), Above estimate. Changing only demand removed the label and kept the estimate. Rechecking PKR 4,950,000 and PKR 5,441,753 gave Below and Near. The rule tests blocked additional model inference. |
| T05 · Exact thresholds | With a PKR 5,000,000 estimate, demands of PKR 4,749,999, 4,750,000, 5,250,000 and 5,250,001 returned Below, Near, Near and Above respectively. The displayed magnitudes all rounded to 5.00%. |
| T06 · [Find Cars](screenshots/find-cars.png) | PKR 3,000,000, Petrol and Automatic returned 382 rows. First came a 2021 Suzuki Cultus at 69,300 km, 1,000 cc and exactly PKR 3,000,000. The full order matched an independent sort using the CSV row index as the last key. PKR 1 gave zero matches. |
| T06 · Paging and transfer | Pages 1 and 39 held 10 and 2 rows. Previous, Next and direct page selection worked. Page 39 survived a dashboard visit. Selecting Suzuki, Cultus and 1,000 cc returned 16 rows starting on page 1. Reset cleared all filters. Sending the Cultus to Predict Price gave PKR 3,527,556 and prefilled a separate PKR 3,000,000 demand. |
| T07 · [Compare Cars](screenshots/compare-cars.png) | The 2019 Corolla at 80,000 km gave PKR 5,078,752. A demand of PKR 5,100,000 gave +PKR 21,248 (+0.42%), Near estimate. B had the lower signed gap. The two estimates differed by PKR 363,001 (3.63 lakh). |
| T07 · Independent slots | Verified manual entry, transfers from all three source screens, Replace, individual resets and Reset both. Clearing a demand kept both estimates and the difference while hiding the ranking. Demands one rupee above each estimate displayed +0.00% and tied. Negative versus positive gaps also passed the unit test. |

**Browser verification** — Ran Streamlit locally and navigated all five screens. Inspected the three new screens at 1366 × 768 and 390 × 844. Also checked Find Cars at 320, 964 and 1024 px wide. Corrected mobile pager spacing, wrapped buttons and a clipped Search label. Tested in a separate copy without a model. Find Cars returned the same 382 listings. The other buyer screens showed the model recovery instructions.

**T09 partial** — In the model-free copy, ten warm searches from click to ten visible results took 1.223, 0.783, 0.693, 0.768, 1.927, 0.855, 1.096, 0.720, 1.150 and 0.823 seconds. The Windows laptop, full offline demo and History checks are still pending.

### Phase 5 screenshots

![Seller deal with the reference Civic](screenshots/check-deal.png)

![Historical listings within budget](screenshots/find-cars.png)

![The two reference cars](screenshots/compare-cars.png)

| Check Deal | Find Cars | [Results and paging](screenshots/mobile-results.png) | Compare Cars |
| --- | --- | --- | --- |
| ![Deal](screenshots/mobile-deal.png) | ![Search](screenshots/mobile-find.png) | ![Results](screenshots/mobile-results.png) | ![Comparison](screenshots/mobile-compare.png) |

## Phase 6 evidence

**20 December 2026 · Linux 6.18.64 · Python 3.12.14 · Chromium 156.0.8078.79 · CSV dated 28 September 2026 · seed 42**

Used the [pinned packages](../requirements.txt), including Streamlit 1.68.0 and Plotly 7.2.0, and Python's built-in SQLite. The browser ran a separate copy of the app with a test database. The original CSV, Word report and model had unchanged SHA-256 hashes. No real history was used.

Ran `python -m unittest discover -s tests -v`. All **37 tests passed** in 5.609 seconds, including [25 regression tests](../tests/test_core.py) and [12 history tests](../tests/test_history.py). Temporary databases covered initialization, the 18 saved fields, ordering, a separate Python process, repeated IDs, stale or invalid results, rollback and confirmed deletion by ID. A damaged file and an incompatible table stayed byte-for-byte unchanged.

| Check | Observed result in Streamlit |
| --- | --- |
| T08 · Explicit save | [Empty History](screenshots/history-empty.png) linked to Predict Price. A 2019 Civic at 75,000 km returned PKR 5,441,753. Checking PKR 5,800,000 gave +PKR 358,247 (+6.58%), Above estimate. No row existed until [Save Prediction](screenshots/history-save.png). Both screens then disabled Save for that result. |
| T08 · View Details and Use Again | The draft copied the car and optional demand. Editing mileage cleared the previous result. At 100,000 km the new estimate was PKR 5,402,687. Saving it without a demand put it first. The original row retained its 75,000 km, deal, ±5% threshold and PKR 416,799.35 MAE. |
| T08 · Restart and retraining | Restarted Streamlit with the test model removed. Both entries opened. After training a new test model (`2026-12-20T07:13:54.316348+00:00`), all fields of both rows still matched their pre-restart values, including version `2026-12-19T17:16:46.325093+00:00`. New saves used the new version. |
| T08 · Delete | Cancel preserved both rows. Confirming deletion of the older Civic removed just that ID. The newer row still matched all 18 fields. Deleting the last test record restored the empty state. |
| T09 · File recovery | With both the CSV and model missing, saved details still opened. Use Again explained how to restore the CSV. Predictions resumed after restoring the test CSV and training in the copy. |
| T09 · Database recovery | A write lock kept the estimate and checked deal visible with [Retry](screenshots/history-retry.png). Releasing the lock and retrying saved one row. A failed deletion also preserved both entries until retried. An exclusive lock blocked History while Predict Price and Find Cars still worked. Retry recovered the list. |
| T09 · Browser | Inspected all six screens at 1366 × 768. With non-local browser HTTP requests blocked, the dashboard showed 4,175 rows. Prediction, deal check, the 382-match search, Cultus/Vitz comparison and reopening History all worked. No external requests were attempted. |
| T09 · Small screens | At 390 × 844, saved from both screens, opened details, cancelled and confirmed deletion. Tab showed a visible outline and Enter activated Save. At 320 × 650 all three History actions fit on one line. |

**Still pending for T09** — The demo Windows laptop was unavailable. The fresh Windows setup, ten-run laptop timings and a full demo with the network physically disconnected remain unverified.

### Phase 6 screenshots

![Newest first, with one estimate and one checked deal](screenshots/history.png)

![Original Civic estimate, checked demand, model error and version](screenshots/history-details.png)

| History on mobile | Confirming a deletion on mobile |
| --- | --- |
| ![Both test records](screenshots/mobile-history.png) | ![Cancel and Confirm Delete](screenshots/mobile-history-delete.png) |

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
