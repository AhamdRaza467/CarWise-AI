# Acceptance evidence

Start each run with the date, OS, Python and package versions, input data date, split seed and model version. The expected numbers are checks on a particular dataset and split. They must never become application defaults or returned predictions.

| Test and requirements | Action | Expected | Status | Observed and evidence |
| --- | --- | --- | --- | --- |
| T01 / D01, A01–05 | Train twice on the original file with seed 42. | Match the split and reproduce MAE within PKR 1,000 and R² within 0.002. Beat the median baseline. | Not run |  |
| T02 / F01–04 | Open Dashboard. Filter by Honda, then reset. | Show 1,280 Honda records, then 4,175 records and a median of PKR 3,375,000. Model metrics stay fixed. | Not run |  |
| T03 / F05–06, B01 | Estimate the reference Civic, then enter 100,000 km. | Match the reference within PKR 100. Hide the old result on edit. Recalculate to about PKR 5,402,687. | Not run |  |
| T04 / D02–04 | Try Toyota with Civic, −1 km and a blank or zero demand. | Reject the wrong model and mileage. Allow an estimate without a demand. Block a deal check with no valid demand. | Not run |  |
| T05 / F07, B02 | Check the Civic. Use the PKR 5 million example in Section 5 for the ±5% boundaries. | Show Above estimate for the Civic. Both boundaries count as Near. A rupee beyond either boundary changes the label. | Not run |  |
| T06 / F08–09, B03 | Try the 30 lakh example, then a PKR 1 budget. | Return 382 matches in the stated order, then a clear empty result. Never exceed the budget. | Not run |  |
| T07 / F10–11, B04 | Check the two gaps in Section 5, then equal gaps. Clear one seller’s demand. | Identify the 0.42% gap as lower, then show a tie. Finally, keep both estimates and hide the deal ranking. | Not run |  |
| T08 / F12–13, B05 | Save once, restart, view, cancel deletion and finally confirm. | One entry survives restart and cancellation. Confirmation removes only that entry. | Not run |  |
| T09 / Q01–08 | Run the checks in Section 7, including missing files. | Record the timings, verify offline access and restore each failed feature without losing saved results. | Not run |  |
| T10 / O01–02 | If approved, add 15,000 km for one year to the Civic scenario. | Use a 2018 equivalent at 90,000 km. Expect about PKR 5,216,523. Stop if a later year falls outside the data. | Deferred |  |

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
