# Frontend direction for CarWise

The six-screen SRS defines behaviour. [CarWise_Design.html](CarWise_Design.html) is a static reference for three screen states, including a price estimate and a checked quote. Open it locally in a browser. Use its hierarchy, spacing, colours and real example values to discuss the look. Build working Streamlit controls from the approved plan. Do not embed these sample screens or read their numbers in the app.

## First impression

A buyer should spot the main action within a few seconds. Use short plain-English labels and one clear heading on each page. Lead with the car or price under discussion. Keep algorithm details in a secondary explanation. Put data month, unit and model error next to the value they describe.

| Element | Proposed visual treatment |
| --- | --- |
| Canvas | Light cool grey #F3F6F7 with white panels and thin #D9E3E6 borders |
| Sidebar | Dark petrol #102F36, off-white labels, mint #B9F4D9 active row, simple line icons and a compact CarWise wordmark |
| Text | #102F36 for primary text and #506870 for secondary labels. Use a locally available sans serif with tabular numerals for prices. |
| Actions | #006951 with white text for the main action. Use an outline for Reset, Compare and Save. Keep keyboard focus visible. |
| Measurements | Use about 24–32 px outer space, 16–20 px between sections, 10–12 px corners and 40–44 px controls. Keep text at comfortable reading size. |
| Results | Show whole PKR prominently, two decimals for lakh and percentages, and explicit plus or minus signs for gaps. Explain rounding near a boundary. |

## Screen behaviour

1. **Dashboard** starts with the month, brand and year filters, Reset and a shortcut to Estimate Price. The static sample shows the initial viewport. Include all charts in F04 below it or in clearly labelled tabs. Plot the actual test points against a diagonal reference line. Keep test metrics separate from filtered market statistics.
2. **Predict Price** places seven labelled inputs in a compact grid and a result panel beside them. Show the selected model’s mileage range. Keep dependent controls disabled until valid choices exist. A changed input must clear a stale estimate immediately. Use state-aware controls that can react before form submission.
3. **Check Deal** displays the current car, seller demand and a clear signed difference. Always show the expected average error and explain the provisional 5% rule. A higher or lower asking price does not determine condition.
4. **Find Cars** has a prominent maximum budget with optional filters and the number of matches. Each row has a clear way to review the chosen listing and send it to A or B. Ten rows per page. If no match exists, keep the filters and offer Reset.
5. **Compare Cars** aligns the same attributes across A and B. Keep labels visible and use text for ties and missing prices. On narrower screens use a compact comparison table or stacked panels with clear headings.
6. **History** lists the latest saved items first. Include the month and the saved details, show a genuine empty state, and confirm deletion. Use a short confirmation after saving. Never auto-save when redrawing a screen.

## Before calling a screen done

- Verify the main flow at 1366 × 768. Scrolling down to charts is fine. Avoid page-wide horizontal scroll, clipped price values, decorative hero blocks and controls with no action. Support a smaller window without hiding important values.
- Check loading, empty, invalid, success and error states. Confirm that every navigation path works after changing the selected vehicle.
- Use native Streamlit widgets and theme settings where possible. Keep any extra CSS short and stable. Avoid remote fonts, internet-only images, changing class names and scripts that break offline use.
- Check against the SRS, then inspect the running app. A static reference alone does not verify a working interaction.
