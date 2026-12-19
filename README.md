# CarWise AI for VS Code and Codex

**Sab se pehle** VS Code mein woh CarWise folder kholo jahan AGENTS.md, train.py aur cars.csv nazar aate hain. Isi folder mein Codex ki new chat kholo. Word report alag se upload karne ki zaroorat nahi.

## Abhi kya karna hai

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

## Starter ka status

Python scripts, dataset aur VS Code tasks included hain. Abhi Ctrl+Shift+B sirf original setup, training aur terminal prediction ke liye hai. Streamlit application baad mein implement hogi. Training ke baad local car_model.joblib banta hai. Demo mein seller ki **asking price** ka estimate show hoga. Ye September 2026 ke data par based hai.

**Privacy**  Is folder mein academic details aur educational-use dataset hain. Isay public repository mein publish na karo jab tak sharing permissions aur personal details review na kar lo.
