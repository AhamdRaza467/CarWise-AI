# CarWise AI prompts for Codex

Copy one block at a time. Open the folder containing AGENTS.md in VS Code. Prompt 1 requires no setup. Only send the approval lines in later prompts when they reflect your actual choices.

## Prompt 1 — Review the project

```text
Read AGENTS.md, docs/REQUIREMENTS.md, docs/DECISIONS.md, docs/FRONTEND.md and docs/TESTS.md. Inspect the original scripts, CSV header and a few rows, the VS Code tasks and the design sample. Work read-only. Summarize what already works, what is missing and the six decisions S1–S6 with one recommended answer each. Flag any mismatch between the starter, dataset and SRS. Explain in simple Roman Urdu. Do not implement anything or design the architecture yet.
```

## Prompt 2 — Confirm requirements and plan the architecture

Edit the first sentence if any choices differ. If your instructor has a rubric, include its exact wording with this prompt.

```text
I accept the proposed six screens, ten models, neutral ±5% deal labels, local saved history, and one multiple linear regression model with rule-based comparisons. Defer the age and mileage feature. No additional course constraints have been supplied so far.
Record these decisions in docs/DECISIONS.md and update the working requirements without modifying the original Word draft. Now create docs/ARCHITECTURE.md only for the approved scope. Show the simplest folder structure, responsibilities, inputs, outputs, screen navigation, training and prediction flows, local history fields, validation, failure recovery and test mapping. Include a compact Mermaid diagram and a staged build plan. Account for the existing VS Code tasks. Explain how a beginner can describe this in a viva. Do not write application code in this phase.
```

## Prompt 3 — Start with data and the model

```text
I approve the architecture with the changes I have already stated. Record the approved plan. Implement only the data, training and prediction work for D01–D04, A01–A05 and B01. Preserve the original CSV and keep the CLI usable. Do not train on import or when a buyer changes the form. Make validation, data cleaning and model loading reusable. Save the fitted pipeline, metrics, model metadata and real held-out predictions for the chart. Add tests for leakage, ranges, supported configurations and missing files. Run them, reproduce the baseline, compare against docs/reference_cases.json and record evidence for T01 and the non-UI parts of T03–T04. Explain the changes and show me the Windows run commands. Stop after this phase.
```

## Prompt 4 — Establish the visual style and two working screens

```text
Read docs/FRONTEND.md and open docs/CarWise_Design.html as a visual reference. Build the approved shared navigation, Dashboard and Predict Price in Streamlit, including F01–F06. Use the real data and model. Keep other unfinished screens out of navigation until they work. Implement dependent dropdowns, stale-result clearing, filters, labelled charts, model error, resets and useful empty states. Add a distinct VS Code task for launching the web app without retraining. Run the app and inspect both screens at 1366 × 768. Verify T02, T03 and applicable T04 checks. Fix layout defects and show me what was tested, any blocked checks and the exact command to open the UI.
```

## Prompt 5 — Connect the deal and shortlist features

```text
Implement Check Deal, Find Cars and Compare Cars using F07–F11 and B02–B04. Wire the actions between screens. Preserve the buyer's selected car and each comparison slot. Test 5% boundaries before rounding, missing demand, budget sorting and paging, ties, stale data and no matches. Exercise T04–T07, including the Civic and Corolla, and update the evidence log. Use the same typography, units and controls as the first two screens. Fix bugs within this phase and explain the deal formula in easy words.
```

## Prompt 6 — Save history and handle failures

```text
Implement F12–F13 and B05 with the approved local storage. Add explicit Save, View, Use Again, Cancel and confirmed Delete. Check persistence across restarts and prevent duplicate saves caused by UI reruns. Use temporary test data to simulate database, dataset and model failures in Q05–Q07. Never delete real user records during tests. Run T08 and the related parts of T09. Confirm that all six approved screens are accessible and that a saved result retains the original model version.
```

## Prompt 7 — Review the entire project and polish the UI

```text
Audit the working app against the approved SRS, docs/FRONTEND.md and T01–T09. Start it from a clean copy and test the entire buyer journey. Check all six screens at 1366 × 768 and a narrower width. Inspect text, alignment, contrast, keyboard focus, scrolling, chart readability, buttons, error states and empty states. Measure warm prediction and search timings separately. Fix in-scope issues, rerun affected tests and record observed results and evidence. Keep tests honest. Explicitly list any missing Windows, offline or browser verification. Leave the optional scenario out unless I have approved it.
```

## Prompt 8 — Prepare the lab submission and viva

```text
Finish the approved deliverables. Check Q08 and all outstanding defects. Write a short run guide for a Windows student, dependency versions, dataset attribution, model limits, a three-minute live demonstration and ten project-specific viva questions with simple answers. Include actual test results. Prepare a clean local ZIP with source, permitted dataset, support files and verified instructions. Exclude .venv, caches, personal history, local models that can be retrained, secrets and irrelevant files. Test a fresh extraction. Tell me which files to show during the viva and which checks still need my computer. Do not upload or publish anything.
```

## If a phase fails

```text
Reproduce the issue using the error output below and the current files. Explain the cause in simple language, make the smallest correct fix, rerun the failing action and adjacent tests, and tell me exactly what changed. Keep the approved requirements and working features intact.
```

Paste the terminal error or attach the relevant screenshot after the repair prompt. Remove passwords and private details first.
