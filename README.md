# CarWise AI for VS Code and Codex

**Sab se pehle** VS Code mein woh CarWise folder kholo jahan AGENTS.md, train.py aur cars.csv nazar aate hain. Isi folder mein Codex ki new chat kholo. Word report alag se upload karne ki zaroorat nahi.

## Phase 7 · Windows par app kaise chalayein

1. Pehli baar **[setup.bat](setup.bat)** par double-click karein. Internet pehli installation ke liye chahiye. Python 3.12 ho to setup usay use karega. Agar sirf doosra Python aur pip milen to setup Windows x64 ke liye Python 3.12 isi project ke `.python` folder mein download karega.
2. **[run.bat](run.bat)** par double-click karein. Browser khud khulega. Address aam tor par `http://127.0.0.1:8501` hai. Port busy ho to window mein dikhaya hua doosra address use karein.
3. App band karne ke liye CarWise ki terminal window mein **Ctrl+C** dabayein ya woh window band karein. Sirf browser tab band karne se server chalta rahega. Dobara kholne ke liye sirf **run.bat** chahiye.

Setup dobara chala sakte hain. Yeh `.venv`, required packages, original CSV aur SQLite check karta hai. Model missing ya incompatible ho to hi training hoti hai. Agar purani `.venv` compatible na ho to uska naam badal kar setup dobara chalayein. Kisi aur ki Joblib file use na karein. Local model, history aur Python folders Git mein shamil nahi hain.

**Dashboard** par brand aur year se listings filter karein. **Predict Price** par car ki details aur mileage dein. **Check Deal** mein seller ki demand ko estimate se milayein. **Find Cars** mein budget ke andar September 2026 ki listings dekhein aur **Compare Cars** mein A aur B ka farq dekhein.

[Windows test results](docs/TESTS.md#phase-7-evidence) · [Dashboard aur prediction](docs/TESTS.md#phase-4-evidence) · [Buyer screens](docs/TESTS.md#phase-5-evidence) · [History](docs/TESTS.md#phase-6-evidence)

PowerShell se yehi kaam karne ke liye project folder mein ye commands chalayein. Activation ki zaroorat nahi.

```powershell
.\setup.bat
.\run.bat
```

Agar khud model dobara train karna ho aur CLI mein Civic ka example dekhna ho to ye commands use karein.

```powershell
.\.venv\Scripts\python.exe train.py
.\.venv\Scripts\python.exe predict.py
```

`train.py` local `car_model.joblib` banata hai. Sirf apna train kiya hua model use karein. App dobara kholne se model train nahi hota.

## Prediction History

1. **Predict Price** par estimate nikalein. Sirf estimate rakhna ho to **Save Prediction** dabayein. Seller ki demand bhi rakhni ho to **Check Deal** par demand check karein aur phir save karein.
2. **History** mein naya record sab se upar hoga. **View Details** se us waqt ki price, deal, model version, dataset date aur average error (MAE) dekhein. Model dobara train karne se purane results nahi badalte.
3. **Use Again** se gaari ki details aur agar maujood ho to seller ki demand copy hoti hai. Zaroorat ke mutabiq details badlein aur **Estimate Price** dabayein. Naya result alag se save kar sakte hain.
4. **Delete** ke baad **Cancel** se record rahega. **Confirm Delete** se sirf chuna hua record mitega.

Python mein SQLite pehle se shamil hai. App zaroorat par apne folder mein `carwise.sqlite3` banati hai. History us computer par rehti hai jahan Streamlit chal raha hai. Is single-user app mein sab browser sessions aik hi history dekh sakte hain. Database aur uski temporary files private rakhein.

Save fail ho to estimate screen par rahega. Agar file busy ho to kuch der baad **Retry** dabayein. Agar database kharab ho to app band karein, database aur uski saath wali files ki copy mehfooz rakhein aur recovery ke liye madad lein. Original file delete ya overwrite na karein.

Project ke tests temporary databases use karte hain. PowerShell mein ye command chalayein.

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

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
| [History](history.py) | Local SQLite storage and validated reuse of saved inputs |
| [History tests](tests/test_history.py) | Save, restart, retry, recovery and confirmed deletion |
| [Reference cases](docs/reference_cases.json) | Expected values for testing the real model |
| [Existing setup guide](README.txt) | How to run the original CLI training and prediction in Windows |

**Privacy**  Is folder mein academic details aur educational-use dataset hain. Isay public repository mein publish na karo jab tak sharing permissions aur personal details review na kar lo.
