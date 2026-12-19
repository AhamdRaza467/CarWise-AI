# CarWise AI

This is a fifth-semester AI lab project for a beginner working in VS Code on Windows. Use simple English for the UI and code. Explain each completed phase in easy Roman Urdu with a short English viva answer. Prefer clear functions, meaningful names and the fewest dependencies that solve the approved requirements.

## How to start

- Check the user's current request and docs/DECISIONS.md for the agreed phase. The starting point is review of draft 0.1. The student wants requirements first, then architecture, then step-by-step implementation. Follow the student's latest instruction and carry previous decisions forward.
- Read docs/REQUIREMENTS.md, then check the actual files before assuming anything is implemented. The Word copy is the original draft. Keep the Markdown requirements and recorded approvals in sync as decisions change. Record material conflicts rather than guessing instructor rules.
- When asked for a numbered prompt, find it in PROMPTS.md and perform that stage only. Prompts are options, not an automatic queue. During scope review, do not build screens or implement the architecture. During architecture, produce the agreed plan before changing code.
- docs/FRONTEND.md and docs/CarWise_Design.html show a proposed style. docs/TESTS.md and docs/reference_cases.json provide acceptance expectations. Use actual data and user input for every screen. Never use the visual examples or test fixtures as application data.
- The supplied README.txt and VS Code tasks describe the original command-line starter. Keep the student's existing work intact. Do not overwrite the original CSV or Word report. Keep model files, local database records, virtual environments and private details out of public releases.

## Project facts

- Start from train.py, predict.py, cars.csv and requirements.txt. Python, Streamlit, pandas, scikit-learn, joblib and local SQLite are the proposed tools. Prefer one local app over adding a separate API service unless a requirement needs it.
- The starter learns advertised PKR prices from the September 2026 dataset. The data is for education and research. Preserve the dataset credit in README.txt. No live prices, paid APIs or remote assets are needed.
- Make business rules testable outside the UI. Keep training separate from app startup and imports. Fit preprocessing on training rows only. Keep seller demand and price_pkr out of features. Reuse the same saved pipeline for inference. Never load a model supplied by a stranger.
- The starter only checks year and engine against broad ranges, and checks mileage for negativity. A working app must also enforce exact six-field compatibility and each model's observed mileage range. Use one definition of eligibility throughout the project.
- Explain MAE in rupees. R² is a fit statistic. Avoid treating it as percent accuracy or the proposed 5% comparison band as a confidence interval.

## When coding is authorized

1. Map the requested change to SRS IDs and inspect any existing changes in the workspace. Keep the approved scope small. Fix issues found during that phase without discarding unrelated work.
2. Implement working controls and clear empty, error and success states. Validate inputs again in the Python logic. Avoid placeholder data and nonfunctional controls in the final demo.
3. Run targeted tests and existing regression checks. For UI work, open the local app, try the actions and inspect real screenshots if a browser is available. If it is unavailable, report the precise checks still pending.
4. Report changed files, exact Windows commands, actual test results, limitations and one concept the student can explain. Update the evidence log when a test is exercised. Do not mark an unrun check as passed.
