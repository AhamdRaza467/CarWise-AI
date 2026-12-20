# CarWise AI for VS Code and Codex

**Sab se pehle** VS Code mein woh CarWise folder kholo jahan AGENTS.md, train.py aur cars.csv nazar aate hain. Isi folder mein Codex ki new chat kholo. Word report alag se upload karne ki zaroorat nahi.

## Phase 5 app Windows par chalayein

**Dashboard** par brand aur year se listings filter karein. **Predict Price** par car ki details aur mileage dein. **Check Deal** mein seller ki demand ko estimate se milayein. **Find Cars** mein budget ke andar September 2026 ki listings dekhein aur **Compare Cars** mein A aur B ka farq dekhein.

[Dashboard aur prediction](docs/TESTS.md#phase-4-evidence) · [Buyer screens aur test results](docs/TESTS.md#phase-5-evidence)

Python 3.12 ke saath project folder mein PowerShell kholein. Pehli dafa ye commands chalayein.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe train.py
```

App shuru karne ke liye har baar sirf ye command chalayein.

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

`train.py` local `car_model.joblib` banata hai. Sirf apna train kiya hua model use karein. App dobara kholne se model train nahi hota.

## Shuruati planning ke steps

1. [Prompts](PROMPTS.md) se sirf Prompt 1 copy kar ke bhejo. Ye pehle requirements check karega.
2. [Decisions](docs/DECISIONS.md) mein S1–S6 review karo. Agar sir ki rubric ya koi extra condition hai to isi stage par de do.
3. [Design sample](docs/CarWise_Design.html) ko browser mein kholo. Ismein teen sample screens hain. Ye sirf visual reference hai. Buttons abhi kaam nahi karte.
4. Requirements confirm karne ke baad Prompt 2 se architecture banwao. Plan pasand aaye to implementation ke prompts ek ek kar ke chalao.
5. Har step ke baad badli hui files, test output aur viva explanation dekho. Agar issue aaye to PROMPTS.md ka repair prompt use karo.

## Folder guide

| File | Kaam |
| --- | --- |
| [AGENTS.md](AGENTS.md) | Project rules for Codex |
| [Original Word report](docs/CarWise_AI_Requirements.docx) | Nine-page requirements draft |
| [Requirements](docs/REQUIREMENTS.md) | Searchable version of the same scope, fields, rules and tests |
| [Frontend brief](docs/FRONTEND.md) | Layout, visual style, interaction and quality checks |
| [Test log](docs/TESTS.md) | Acceptance checks and space for evidence |
| [Reference cases](docs/reference_cases.json) | Expected values for testing the real model |
| [Existing setup guide](README.txt) | How to run the original CLI training and prediction in Windows |

**Privacy**  Is folder mein academic details aur educational-use dataset hain. Isay public repository mein publish na karo jab tak sharing permissions aur personal details review na kar lo.
