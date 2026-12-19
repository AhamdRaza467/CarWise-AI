# CarWise AI software requirements specification

Air University, Islamabad     BS Computer Science, Semester 5

Prepared for Ahmad Raza, 242696. Fall 2026. Review draft 0.1, 19 December 2026.

> This is the working text of the original Word draft. Page references refer to the Word copy. After review, record accepted changes in DECISIONS.md and update this text. The Word copy is the original snapshot.

## 1   What the project should do

A buyer has a car in mind and a price from the seller. CarWise AI should estimate what similar cars were advertised for in Pakistan, show the gap from the seller’s demand and help the buyer compare alternatives within a budget.

A seller asks 58 lakh for a 2019 Honda Civic. The starter model estimates 54.42 lakh. The buyer can see the 3.58 lakh difference, check the model’s usual error and compare a second car.

### Who will use it

| User | What they need to do |
| --- | --- |
| Buyer | Enter car details, check a seller’s quote, find options within budget, compare two cars and revisit saved estimates. |
| Student presenter | Train and test the model in VS Code, explain one prediction and demonstrate the rules and their limits during the viva. |
| Lab evaluator | Repeat a known example, try an invalid input and verify the reported model error on unseen listings. |

### What is ready and what needs approval

The existing VS Code project includes a Pakistani car dataset and Python scripts for training, testing and predicting one car’s asking price. The web screens and saved history are proposed work.

The proposed core has six screens for the dashboard, price prediction, deal check, budget search, comparison and history. A seventh screen for age and mileage scenarios is optional.

The single-user demo is for education. It excludes live ads, accounts, payments, seller contact and mechanical inspection. The data describes advertised prices in September 2026. Actual sale prices can differ.

### How to review this draft

Start with the six decisions on page 9. Pages 2–7 explain the requirements behind them. Page 8 gives the tests for deciding when the project is ready for the lab demo.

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

**D02**  Filter each choice using the earlier selections. If the brand changes, clear any incompatible choices and the old result. Check all six specification fields together before estimating a price.

**D03**  Show the allowed mileage range beside the field. Reject missing, negative, fractional or out-of-range kilometres. Preserve valid fields and explain how to fix the first error.

**D04**  Accept seller demands and budgets in positive whole PKR. A seller demand is optional for an estimate and required for a deal check. Never feed it to the model.

## 3   Frontend requirements for price estimates

The frontend is the part of CarWise that the buyer sees. The proposed interface uses a local Streamlit web app with a sidebar. The buyer starts on the Dashboard and can open any core screen without signing in.

### Navigation and shared behaviour

**F01**  Show Dashboard, Predict Price, Check Deal, Find Cars, Compare Cars and History in the sidebar. Highlight the selected screen. Keep the current car available when moving between Predict Price and Check Deal.

**F02**  Label money in PKR and show the equivalent in lakh on result cards. Label distances in km and engine size in cc. Show the source month, a short limitation and a text label for every coloured status.

### Dashboard

**F03**  Show listing count, number of models and the minimum, median and maximum asking prices. Offer brand and year filters plus Reset. Refresh all market figures together. If the selection is empty, show a message and keep Reset available.

**F04**  Show average asking price by brand, median price by model year, price against mileage and counts by transmission. Label axes and units. A separate model panel shows held-out results and a plot of predicted versus listed prices. Market filters leave that panel unchanged.

### Predict Price

**F05**  Group the seven inputs from Section 2 under Car details. Provide Estimate Price and Reset. On submission, show the car summary, estimated demand, test error and actions to check a deal, compare the car or save it.

**F06**  While an estimate is being calculated, prevent repeat submissions. If an input changes, hide the previous price and deal label until the user calculates again. Reset clears the draft without deleting saved entries.

### Check Deal

**F07**  Use the current estimate or direct the buyer to Predict Price if none exists. Accept the seller’s demand and show the estimate, difference in rupees, percentage and label together. Recheck a changed demand without retraining the model.

Example of buyer-facing text    “The seller is asking PKR 358,247 above the estimate. The model’s average test error is about PKR 416,799. Check the car’s condition and trim.”

## 4   Frontend requirements for the shortlist

### Find Cars

**F08**  Ask for a maximum budget in PKR. Let the buyer narrow the results by brand, model, transmission, fuel and engine size. Apply all selected filters together. Show the count and a clear action to reset the filters.

**F09**  Show up to ten matches at a time with the seven car details and listed price. Allow paging, opening a car in Predict Price and sending it to comparison slot A or B. Prefill the listed price as the seller’s demand. Call these historical examples and show the data month.

Budget example. With a PKR 3,000,000 limit, Automatic and Petrol selected, the reference data returns 382 matches. A 2021 Suzuki Cultus with 69,300 km appears first under the sorting rule in Section 5.

### Compare Cars

**F10**  Provide two labelled columns, A and B. Let the buyer fill either column manually or from a search result. Show the same fields in the same order, followed by each estimate and any seller demand, gap and deal label.

**F11**  Show the estimated price difference even when a demand is missing. Compare percentage gaps only when both demands are present. Allow either car to be replaced without clearing the other. Explain a tie in plain text.

### History

**F12**  Save a successful result only when the user selects Save. Show newest entries first with the date, car, estimate and any deal label. Provide View, Use Again and Delete for each entry. Display an empty state with a link to Predict Price.

**F13**  Ask for confirmation before deleting a record. Cancel must preserve it. Use Again copies the saved inputs to a new draft. Recalculating the draft must leave the original record unchanged.

### Optional age and mileage scenario

**O01**  If approved, accept annual kilometres as a non-negative whole number and allow one to three years. Show a table of estimated amounts for comparable older cars at higher mileage. Display “September 2026 comparison” and explain that future market prices may differ.

Keep the optional screen out of navigation when it is deferred. The six core screens must work independently of this feature.

## 5   Backend rules and saved information

The backend checks the data, runs the trained model and applies the rules below. Each screen must use the same units, supported vehicle list and calculations.

### Estimate and seller comparison

**B01**  Validate every request against D01–D04, even if it comes from History or Find Cars. Return a positive estimate rounded to the nearest PKR. If the result is missing, infinite or non-positive, show an error and do not save or classify it.

**B02**  Use the whole-rupee estimate for the deal check. Subtract the estimate from the seller’s demand. Divide that difference by the estimate and multiply by 100. Apply the threshold before rounding the percentage to two decimal places for display.

| Difference from estimate | Proposed label | Example demand (1) |
| --- | --- | --- |
| Below −5% | Below estimate | PKR 4,700,000 |
| From −5% to +5%, inclusive | Near estimate | PKR 4,750,000 |
| Above +5% | Above estimate | PKR 5,300,000 |

¹ These examples use a PKR 5,000,000 estimate. A demand of PKR 5,250,000 is also within the band. The 5% rule is a proposed display setting. It cannot establish a car’s condition or fair value.

### Budget search and comparison

**B03**  Search the 4,175 eligible records by listed demand. Include the budget limit. Sort by highest price within budget, then lowest mileage, newest year, brand and model. Use original row order for any remaining ties. With zero matches, suggest relaxing a filter.

**B04**  Calculate the absolute difference between estimates. When both demands exist, identify the lower signed percentage gap. Treat equal displayed percentages as a tie. Never label the overall vehicle quality or recommend a purchase from that gap alone.

Comparison example. A 2019 automatic petrol Corolla, 1,600 cc with 80,000 km, has an estimate of PKR 5,078,752. At a demand of PKR 5,100,000, its gap is +0.42%. This is lower than the Civic’s +6.58% in Section 8.

### Local records and optional scenarios

**B05**  Store a unique record ID, save time, seven inputs, estimate, optional demand and deal result, data date, model version and rule threshold locally. Keep entries after restart. Delete only the confirmed ID. A failed save must leave the estimate visible for retry.

**O02**  For each selected year, reduce the comparison car’s model year by one and add the annual kilometres. Keep other inputs fixed. Stop before the first unsupported combination and explain the limit. Preserve the original vehicle details.

## 6   AI training and evaluation

The project uses supervised learning. Each training row includes car details and a known asking price. Multiple linear regression learns the weight of each input by minimizing the sum of squared errors. The deal labels and budget filters follow separate rules.

### Requirements for a repeatable training run

**A01**  Read the eight named fields in Section 2. Remove incomplete rows, then exact duplicates across those fields. Apply D01 and report the counts. Preserve the original CSV. Stop if required fields are missing or a usable split cannot be formed.

**A02**  Use the seven inputs as X and price_pkr as y. Split once into 80% training and 20% testing with random seed 42. Fit all data transformations on training rows alone. Keep test prices hidden until evaluation.

**A03**  Turn brand, model, fuel and transmission into 0/1 columns using one-hot encoding. Standardize year, mileage and engine size using training averages and standard deviations. Fit one multiple linear regression model.

**A04**  Save the transformations and model together. Record the data date, training settings, library versions, sample counts and test results. Load that same model for each estimate. Retrain only through an explicit student action.

### Reference run on the bundled CSV

| Check | Reference result | What it tells the evaluator |
| --- | --- | --- |
| Cleaning | 10,589 to 10,374 | 203 incomplete and 12 duplicate rows removed before vehicle filters. |
| Eligible split | 3,340 train, 835 test | 4,175 eligible listings remain. |
| Mean absolute error (MAE) | PKR 416,799 | Average size of a test prediction error, about 4.17 lakh. |
| Median baseline | PKR 1,238,347 | Average error if every test car receives the training median of PKR 3,397,500. |
| R² score | 0.868 | The model explains about 87% of the variation in test prices. |

### How to interpret the estimate

**A05**  Report both test metrics and compare the model’s error with the median baseline. Only 235 of 835 test listings fell within 5% of the estimate. Show the average error beside results. Condition, repairs, exact trim and location can change the asking price.

Evidence comes from the VS Code starter files cars.csv, train.py and predict.py. The comparison with the training median and the count within 5% were calculated on the same 835 test rows.

## 7   Quality, operation and failure handling

The proposed target is a local Windows laptop running the project from VS Code. A student should be able to repeat the demo after installation without internet access. The targets below are acceptance criteria for the future app.

### Usability and performance

| ID | Requirement | How to check it |
| --- | --- | --- |
| Q01 | Use clear English, readable units, keyboard controls and text labels for status. | At 1366 × 768 and 100% zoom, every core action is reachable. No input or comparison value is cut off. |
| Q02 | Respond promptly after loading the model. | On the demo laptop, at least 9 of 10 estimates finish in 2 seconds each. The same target applies to a budget search. |
| Q03 | Keep the installed demo independent of external services. | Disconnect the network. Open the app, predict, search, compare and reopen a saved entry. |
| Q04 | Keep user data on this device. Use the locally trained model. | No login, phone number, vehicle registration, remote upload or external model file is required. |

### What the user should see if something goes wrong

**Q05**  If the dataset is missing or its columns have changed, identify the missing file or fields. Explain how to restore the supplied CSV. Keep affected features disabled until the data is valid.

**Q06**  If the trained model is missing, unreadable or incompatible, show “Train the model in VS Code, then retry.” Keep listing search and saved records available whenever their data is intact.

**Q07**  If local history cannot be read or written, explain the problem and offer Retry. Keep other screens usable. Never silently discard existing records, show an unsaved entry as saved or display a technical traceback to the buyer.

### What the final project should include

**Q08**  Deliver the VS Code project, permitted dataset with credit, dependency versions, setup guide, training instructions, test evidence and a short viva guide. Include a clean first run and a repeat run with the saved model.

The proposed tools are Python, Streamlit, pandas, scikit-learn, joblib and local SQLite storage. Confirm the final tool choices and component boundaries during the architecture review.

## 8   Acceptance tests for the lab demo

Use the September 2026 dataset and the split in Section 6. These are checks for the finished application. Only the starter model and dataset examples have been verified so far.

### Reference car and expected result

Use a 2019 Honda Civic, 1,800 cc, petrol, automatic, driven 75,000 km. The starter estimate is PKR 5,441,753. A demand of PKR 5,800,000 gives a difference of +PKR 358,247 or +6.58%.

| Test | Action | Expected result |
| --- | --- | --- |
| T01 / D01, A01–05 | Train twice on the original file with seed 42. | Match the split and reproduce MAE within PKR 1,000 and R² within 0.002. Beat the median baseline. |
| T02 / F01–04 | Open Dashboard. Filter by Honda, then reset. | Show 1,280 Honda records, then 4,175 records and a median of PKR 3,375,000. Model metrics stay fixed. |
| T03 / F05–06, B01 | Estimate the reference Civic, then enter 100,000 km. | Match the reference within PKR 100. Hide the old result on edit. Recalculate to about PKR 5,402,687. |
| T04 / D02–04 | Try Toyota with Civic, −1 km and a blank or zero demand. | Reject the wrong model and mileage. Allow an estimate without a demand. Block a deal check with no valid demand. |
| T05 / F07, B02 | Check the Civic. Use the PKR 5 million example in Section 5 for the ±5% boundaries. | Show Above estimate for the Civic. Both boundaries count as Near. A rupee beyond either boundary changes the label. |
| T06 / F08–09, B03 | Try the 30 lakh example, then a PKR 1 budget. | Return 382 matches in the stated order, then a clear empty result. Never exceed the budget. |
| T07 / F10–11, B04 | Check the two gaps in Section 5, then equal gaps. Clear one seller’s demand. | Identify the 0.42% gap as lower, then show a tie. Finally, keep both estimates and hide the deal ranking. |
| T08 / F12–13, B05 | Save once, restart, view, cancel deletion and finally confirm. | One entry survives restart and cancellation. Confirmation removes only that entry. |
| T09 / Q01–08 | Run the checks in Section 7, including missing files. | Record the timings, verify offline access and restore each failed feature without losing saved results. |
| T10 / O01–02 | If approved, add 15,000 km for one year to the Civic scenario. | Use a 2018 equivalent at 90,000 km. Expect about PKR 5,216,523. Stop if a later year falls outside the data. |

Completion. Pass T01–T09 for the core release. Include T10 if approved. For each test, record the input, actual result, pass or fail and a screenshot or terminal output.

## 9   Decisions before architecture

The recommended scope keeps the viva focused on one regression model, a rule for comparing prices and simple filtering. Mark each decision in the last column as accepted, changed or deferred. Record any change in the notes below.

| Decision | Recommended choice | Review status |
| --- | --- | --- |
| Core screens | Include Dashboard, Predict Price, Check Deal, Find Cars, Compare Cars and History. | Pending |
| Data coverage | Keep the ten models and September 2026 data for the first release. Display prices in PKR and lakh. | Pending |
| Deal labels | Use Below, Near and Above estimate with the inclusive 5% band. Show the test error next to the label. | Pending |
| Saved history | Save only on request, on this laptop. Use no accounts. Allow viewing, reusing and confirmed deletion. | Pending |
| Optional feature | Defer age and mileage scenarios until the core tests pass. Add them only if time allows. | Pending |
| Course constraints | Use multiple linear regression and simple rules. Record any additional algorithm or report format required by the instructor. | Pending |

### Review notes

Requested changes (blank)

Reviewed by and date (blank)

### What comes next

1. Finalize requirements. Resolve the pending decisions and update this document. Keep the agreed version as the checklist for the lab project.

2. Plan the architecture. Decide how the screens, model, source data and local history will work together. Document their responsibilities and data flow for review.

3. Implement in Codex. Build and verify one approved feature at a time in VS Code. Record the corresponding test result from Section 8 before moving to the next feature.
