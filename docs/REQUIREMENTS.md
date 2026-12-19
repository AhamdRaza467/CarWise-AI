# CarWise AI software requirements specification

Air University, Islamabad     BS Computer Science, Semester 5

Prepared for Ahmad Raza, 242696. Fall 2026. CS344L Artificial Intelligence Lab · Version 1.0 · 19 December 2026

**Phase 2 · Final requirements.** The six features and technology stack are approved. [Decisions](DECISIONS.md) distinguishes the student's choices from rules retained from the draft. [Architecture](ARCHITECTURE.md) is the proposed design for review. The [original Word draft](CarWise_AI_Requirements.docx) remains unchanged.

**Asaan alfaaz mein** — Buyer gaari ki tafseel dega. Model purane ads se asking price ka andaza lagayega. Seller ki demand, budget aur comparison ke liye seedhe hisaab aur filters use honge. Phase 3 student ki approval ke baad shuru hoga.

## 1   What the project should do

A buyer has a car in mind and a price from the seller. CarWise AI should estimate what similar cars were advertised for in Pakistan, show the gap from the seller’s demand and help the buyer compare alternatives within a budget.

A seller asks 58 lakh for a 2019 Honda Civic. The starter model estimates 54.42 lakh. The buyer can see the 3.58 lakh difference, check the model’s usual error and compare a second car.

### Who will use it

| User | What they need to do |
| --- | --- |
| Buyer | Enter car details, check a seller’s quote, find options within budget, compare two cars and revisit saved estimates. |
| Student presenter | Train and test the model in VS Code, explain one prediction and demonstrate the rules and their limits during the viva. |
| Lab evaluator | Repeat a known example, try an invalid input and verify the reported model error on unseen listings. |

### Release 1 scope

The repository contains a Pakistani car dataset, command-line training and prediction scripts and a static three-screen design. The following six features are required for the working app. The web app and database are future work.

| Approved feature | Sidebar label | Acceptance checks |
| --- | --- | --- |
| Interactive Analytics Dashboard | Dashboard | F01–F04, T02 |
| AI Car Price Prediction | Predict Price | D01–D04, F05–F06, B01, A01–A05, T01, T03–T04 |
| Seller Deal Evaluation | Check Deal | F07, B02, T05 |
| Budget-Based Car Recommendations | Find Cars | F08–F09, B03, T06 |
| Side-by-Side Car Comparison | Compare Cars | F10–F11, B04, T07 |
| Prediction History | History | F12–F13, B05, T08 |

The single-user demo is for education. It excludes live ads, accounts, payments, seller contact and mechanical inspection. The data describes advertised prices in September 2026. Actual sale prices can differ.

The single-user Windows demo must meet Q01–Q08 and T09. Depreciation is deferred. O01, O02 and T10 describe a possible later comparison with older listings. Predicting future resale prices would require separate evidence and approval.

## 2   Dataset and input requirements

The starter uses eight columns from Danish Javaid Meo’s [Pakistan Used Cars Dataset: Prices & Specs 2026](https://www.kaggle.com/datasets/danishjmeo/pakistan-used-cars-dataset-prices-and-specs-2026). The source contains 10,589 PakWheels listings collected on 28 September 2026. Keep the credit and the educational and research use notice with the project.

### Supported vehicles

**D01**  Use the following ten models for the first release. A vehicle must have a model year from 2010 to 2026 and an engine from 600 to 2,000 cc. Only offer combinations present in the filtered data.

| Brand | Supported models | Eligible listings |
| --- | --- | --- |
| Honda | City, Civic | 1,280 |
| Suzuki | Alto, Cultus, Mehran, Swift, Wagon R | 1,558 |
| Toyota | Corolla, Vitz, Yaris | 1,337 |
| Total | 10 models | 4,175 |

### Seven inputs and one training target

| CSV field | Meaning and validation |
| --- | --- |
| brand, model | Select a brand first. The model must belong to that brand. |
| year | Select a whole model year available for the chosen car. |
| engine_cc | Select an available engine capacity in cubic centimetres. |
| fuel_type | Select a recorded fuel type for the chosen configuration. |
| transmission | Select Automatic or Manual when available. |
| mileage_km | Enter a whole number of kilometres driven. Use the observed minimum and maximum for that model. |
| price_pkr | The recorded asking price in rupees is the answer used for training. Keep it out of the prediction inputs. |

### Valid entries and error messages

**D02**  Offer brand → model → year → engine → fuel → transmission in order. Filter each choice using the earlier selections. If an earlier choice changes, clear incompatible choices and the old result. All six values must occur together in at least one eligible row. Apply the same check to manual, search, comparison and reused inputs.

**D03**  Show the minimum and maximum mileage observed for the selected model in the eligible rows. Accept both limits. Reject missing, non-finite, negative, fractional or out-of-range kilometres. Preserve valid fields and explain how to fix the first error.

**D04**  Accept seller demands and budgets in positive whole PKR. A seller demand is optional for an estimate and required for a deal check. A budget is required for a search. Keep demand and budget separate from the seven model inputs.

## 3   Frontend requirements for price estimates

The buyer starts on the Dashboard of a local Streamlit app and can open any core screen without signing in. Use the [frontend brief](FRONTEND.md) and [static design](CarWise_Design.html) for visual guidance. Calculate every displayed price, chart and count from the relevant data or saved result. Never copy example values into the app.

### Navigation and shared behaviour

**F01**  Show Dashboard, Predict Price, Check Deal, Find Cars, Compare Cars and History in the sidebar. Highlight the selected screen. Keep the current car available when moving between Predict Price and Check Deal.

**F02**  Label money in PKR and show the equivalent in lakh on result cards. Label distances in km and engine size in cc. Show the source month, a short limitation and a text label for every coloured status.

### Dashboard

**F03**  Show listing count, number of models and the minimum, median and maximum asking prices. Offer brand and year filters plus Reset. Refresh all market figures together. If the selection is empty, show a message and keep Reset available.

**F04**  Use interactive Plotly charts with labelled axes, units and hover values. Show average asking price by brand, median price by model year, price against mileage and counts by transmission. A separate model panel shows held-out metrics and real predicted versus listed test prices with an equality line. Market filters leave that panel unchanged.

### Predict Price

**F05**  Group the seven inputs from Section 2 under Car details. Provide Estimate Price and Reset. On submission, show the car summary, estimated demand, test error and actions to check a deal, compare the car or save it.

**F06**  Show progress and prevent repeat submissions during calculation. A change to any of the seven car inputs immediately clears the stale estimate, deal and related save actions. Reset clears the draft without deleting saved entries or the other comparison slot.

### Check Deal

**F07**  Use the current estimate or direct the buyer to Predict Price if none exists. Show the estimate, seller demand, signed PKR and percentage gaps, label and test MAE together. Editing only the demand clears the old deal, keeps the estimate and requires a fresh deal check. This action never retrains or reruns the model.

Example of buyer-facing text    “The seller is asking PKR 358,247 above the estimate. The model’s average test error is about PKR 416,799. Check the car’s condition and trim.”

## 4   Frontend requirements for the shortlist

### Find Cars

**F08**  Recommend historical listings that match a maximum budget in PKR. Let the buyer narrow results by brand, model, transmission, fuel and engine size. Apply all selected filters together. Show the count, explain the order and offer Reset. Return to page one when the budget or filters change.

**F09**  Show up to ten matches at a time with the seven car details and listed price. Allow paging, opening a car in Predict Price and sending it to comparison slot A or B. Prefill the listed price as the seller’s demand. Call these historical examples and show the data month.

Budget example. With a PKR 3,000,000 limit, Automatic and Petrol selected, the reference data returns 382 matches. A 2021 Suzuki Cultus with 69,300 km appears first under the sorting rule in Section 5.

### Compare Cars

**F10**  Provide two labelled columns, A and B. Let the buyer fill either column manually or from a search result. Show the same fields in the same order, followed by each estimate and any seller demand, gap and deal label.

**F11**  Show the estimated price difference even when a demand is missing. Compare percentage gaps only when both demands are present. Allow either car to be replaced without clearing the other. Explain a tie in plain text.

### History

**F12**  Save a successful estimate or checked deal only on an explicit Save action. A rerun or repeated click on the same result must not add a second entry. Confirm success after the write completes. Show newest entries first with the date, car, estimate and any deal label. Provide View, Use Again and Delete for each entry. Display an empty state with a link to Predict Price.

**F13**  Ask for confirmation before deleting a record. Cancel must preserve it. View shows the original values, including the original model version, after retraining. Use Again copies saved inputs and optional demand to a new draft. Revalidate and recalculate with the current model without changing the saved record.

### Deferred option for age and mileage

**O01**  If approved, accept annual kilometres as a non-negative whole number and allow one to three years. Show a table of estimated amounts for comparable older cars at higher mileage. Display “September 2026 comparison” and explain that future market prices may differ.

Keep the optional screen out of navigation when it is deferred. The six core screens must work independently of this feature.

## 5   Backend rules and saved information

The backend checks the data, runs the trained model and applies the rules below. Each screen must use the same units, supported vehicle list and calculations.

### Estimate and seller comparison

**B01**  Revalidate every request in Python against D01–D04 as applicable, including History, Find Cars and both comparison slots. Return a positive estimate rounded to the nearest PKR. Reject missing, non-finite or non-positive predictions, including any value that rounds to zero. Explain the failure, keep the inputs and prevent saving, deal labelling and ranking that result.

**B02**  Use the whole-rupee estimate for the deal check. Subtract the estimate from the seller’s demand. Divide that difference by the estimate and multiply by 100. Apply the threshold before rounding the percentage to two decimal places for display.

| Difference from estimate | Label | Example demand (1) |
| --- | --- | --- |
| Below −5% | Below estimate | PKR 4,700,000 |
| From −5% to +5%, inclusive | Near estimate | PKR 4,750,000 |
| Above +5% | Above estimate | PKR 5,300,000 |

¹ These examples use a PKR 5,000,000 estimate. A demand of PKR 5,250,000 is also within the band. The 5% threshold is a comparison rule. It gives no confidence interval or proof of condition or fair value.

### Budget search and comparison

**B03**  Search eligible rows by listed demand less than or equal to budget. The supplied CSV yields 4,175 such candidates before budget and filters. Sort by highest price within budget, then lowest mileage, newest year, brand and model alphabetically. Use original row order for remaining ties. With zero matches, suggest relaxing a filter. Search works without a trained model.

**B04**  Calculate the absolute difference between estimates. When both demands exist, identify the lower signed percentage gap. Treat equal displayed percentages as a tie. Never label the overall vehicle quality or recommend a purchase from that gap alone.

Comparison example. A 2019 automatic petrol Corolla, 1,600 cc with 80,000 km, has an estimate of PKR 5,078,752. At a demand of PKR 5,100,000, its gap is +0.42%. This is lower than the Civic’s +6.58% in Section 8.

### Local records and optional scenarios

**B05**  Store a unique record ID, save time, seven inputs, estimate, optional checked demand and deal result, data date, model version, test MAE and rule threshold in local SQLite. Keep entries after restart. Delete only the confirmed ID. A failed save must leave the estimate visible for retry.

**O02**  For each selected year, reduce the comparison car’s model year by one and add the annual kilometres. Keep other inputs fixed. Stop before the first unsupported combination and explain the limit. Preserve the original vehicle details.

## 6   AI training and evaluation

The project uses supervised learning. Each training row includes car details and a known asking price. Multiple linear regression learns the weight of each input by minimizing the sum of squared errors. The deal labels and budget filters follow separate rules.

### Requirements for a repeatable training run

**A01**  Read the eight named fields in Section 2. Remove incomplete rows, then exact duplicates across those fields. Apply D01 and report the counts. Keep original row order. Use this same eligible set for training input, market summaries, allowed choices and search. Preserve the original CSV. Stop if required fields are missing, numeric fields are malformed or a usable split cannot be formed. Flag unusual values for review without silently changing the data.

**A02**  Use the seven inputs as X and price_pkr as y. Split once into 80% training and 20% testing with random seed 42. Fit all learned transformations and the regression on training rows alone. Keep test prices hidden until evaluation. Exclude listing prices, seller demands, budgets, row numbers, saved history and dashboard summaries from X. Never tune the model using test scores.

**A03**  Turn brand, model, fuel and transmission into 0/1 columns using one-hot encoding. Standardize year, mileage and engine size using training averages and standard deviations. Fit one multiple linear regression model.

**A04**  Save the fitted transformations and model together using Joblib. Record model version, source date and file identity, ordered features, training settings, library versions, sample counts, metrics and actual held-out pairs for the chart. Load that same trusted local model for the app and command line. Train only on an explicit student command. Starting the app, importing a file, changing a field or viewing history must never train a model.

### Reference run on the bundled CSV

| Check | Reference result | What it tells the evaluator |
| --- | --- | --- |
| Cleaning | 10,589 to 10,374 | 203 incomplete and 12 duplicate rows removed before vehicle filters. |
| Eligible split | 3,340 train, 835 test | 4,175 eligible listings remain. |
| Mean absolute error (MAE) | PKR 416,799 | Average size of a test prediction error, about 4.17 lakh. |
| Median baseline | PKR 1,238,347 | Average error if every test car receives the training median of PKR 3,397,500. |
| R² score | 0.868 | The model explains about 87% of the variation in test prices. |

### How to interpret the estimate

**A05**  Calculate test MAE in PKR and R² from unrounded predictions on all test rows. Compare MAE with the error from predicting the training median for every test row. Count listed prices within ±5% of the corresponding estimate. The reference count is 235 of 835. Show average error beside results. Explain that R² measures variation explained and the average error cannot guarantee an individual price. Condition, repairs, exact trim and location can change the asking price.

Evidence comes from the VS Code starter files cars.csv, train.py and predict.py. The comparison with the training median and the count within 5% were calculated on the same 835 test rows.

## 7   Quality, operation and failure handling

The target is a local Windows laptop. The student must be able to run the project from the VS Code terminal and repeat the demo offline after installation.

### Usability and performance

| ID | Requirement | How to check it |
| --- | --- | --- |
| Q01 | Use clear English, readable units, visible keyboard focus and text labels for status. | At 1366 × 768 and 100% zoom and in a narrower window, every core action is reachable. No input or comparison value is cut off. |
| Q02 | Respond promptly after loading the model. | On the demo laptop, at least 9 of 10 estimates finish in 2 seconds each. The same target applies to a budget search. |
| Q03 | Keep the installed demo independent of external services. | Disconnect the network. Open the app, predict, search, compare and reopen a saved entry. |
| Q04 | Keep user data on this device. Use the locally trained model. | No login, phone number, vehicle registration, remote upload or external model file is required. |

### What the user should see if something goes wrong

**Q05**  If the dataset is missing or its columns have changed, identify the missing file or fields. Explain how to restore the supplied CSV. Keep affected features disabled until the data is valid.

**Q06**  If the trained model is missing, unreadable or incompatible, show “Train the model in VS Code, then retry.” Keep listing search and saved records available whenever their data is intact.

**Q07**  If local history cannot be read or written, explain the problem and offer Retry. Keep other screens usable. Never silently discard existing records, show an unsaved entry as saved or display a technical traceback to the buyer.

### What the final project should include

**Q08**  Deliver the Python project, permitted dataset with credit, tested dependency versions, terminal setup and training instructions, test evidence and a short viva guide. Include a clean first run and a repeat run with the saved model. Keep the removed `.vscode` folder absent. Do not depend on editor tasks, remote assets or live services. Exclude private history, local model files and personal details from public packages.

**Approved stack** — Python, Streamlit, pandas, NumPy, scikit-learn Multiple Linear Regression, Plotly, local SQLite and Joblib. Use the supplied `cars.csv` read-only. Keep the original Word document unchanged.

## 8   Acceptance tests for the lab demo

Use the September 2026 dataset and the split in Section 6. These are checks for the finished application. Only the starter model and dataset examples have been verified so far.

### Reference car and expected result

Use a 2019 Honda Civic, 1,800 cc, petrol, automatic, driven 75,000 km. The starter estimate is PKR 5,441,753. A demand of PKR 5,800,000 gives a difference of +PKR 358,247 or +6.58%.

| Test | Action | Expected result |
| --- | --- | --- |
| T01 / D01, A01–05 | Train twice on the original file with seed 42. | Match the split and reproduce MAE within PKR 1,000 and R² within 0.002. Beat the median baseline. |
| T02 / F01–04 | Open Dashboard. Filter by Honda, then reset. | Show 1,280 Honda records, then 4,175 records and a median of PKR 3,375,000. Model metrics stay fixed. |
| T03 / F05–06, B01 | Estimate the reference Civic, then enter 100,000 km. | Match the reference within PKR 100. Hide the old result on edit. Recalculate to about PKR 5,402,687. |
| T04 / D02–04, B01 | Try Toyota with Civic, a 2,000 cc Civic, −1, 125.5 and 720,001 km, and a blank or zero demand. | Reject unsupported combinations and mileage. Allow an estimate without a demand. Block a deal check with no valid demand. |
| T05 / F07, B02 | Check the Civic. Use the PKR 5 million example in Section 5 for the ±5% boundaries. | Show Above estimate for the Civic. Both boundaries count as Near. A rupee beyond either boundary changes the label. |
| T06 / F08–09, B03 | Try the 30 lakh example, then a PKR 1 budget. | Return 382 matches in the stated order, then a clear empty result. Never exceed the budget. |
| T07 / F10–11, B04 | Check the two gaps in Section 5, then equal gaps. Clear one seller’s demand. | Identify the 0.42% gap as lower, then show a tie. Finally, keep both estimates and hide the deal ranking. |
| T08 / F12–13, B05 | Save once, restart, view, cancel deletion and finally confirm. | One entry survives restart and cancellation. Confirmation removes only that entry. |
| T09 / Q01–08 | Run the checks in Section 7, including missing files. | Record the timings, verify offline access and restore each failed feature without losing saved results. |
| T10 / O01–02 | If approved, add 15,000 km for one year to the Civic scenario. | Use a 2018 equivalent at 90,000 km. Expect about PKR 5,216,523. Stop if a later year falls outside the data. |

**Additional checks from Phase 1**

- T03–T04 must cover invalid model output. A 2012 Suzuki Mehran, 800 cc, petrol, manual, 760,000 km produced a negative starter estimate. Verify that invalid outputs cannot reach comparison, deal evaluation or storage. Also exercise zero and non-finite values independently of this example.
- T05 must verify that a demand change leaves the estimate unchanged. T06 must verify paging and transfer of the listing price as a separate demand. T08 must check repeated clicks, a failed write, retry and viewing a snapshot after retraining.

**Completion** — Pass T01–T09 for the core release. T10 remains deferred. Record inputs, observed results, status and evidence in [TESTS.md](TESTS.md) when tests run. [Reference cases](reference_cases.json) are test expectations only. The original tolerances remain in force.

## 9   Requirements and approval

The [decision record](DECISIONS.md) tracks S1–S6. The six screens, single regression model and selected tools define release 1. Existing coverage and deal thresholds remain the working defaults. No extra instructor rubric has been supplied. Record any later change and its impact on the relevant tests.

The [proposed architecture](ARCHITECTURE.md) describes how to meet these requirements. Phase 3 requires separate student approval. The starter scripts are still the only application code at this stage.
