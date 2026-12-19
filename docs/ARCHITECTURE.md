# CarWise AI · Project architecture

**Phase 2 · 19 December 2026 · Student review ke liye**

Buyer gaari ki saat details dega. Saved model in se aik asking price nikalega. Buyer chahe to seller ki demand se farq dekh sakta hai, budget mein doosri gaari dhoond sakta hai aur result save kar sakta hai. Student viva mein in chaar kaamon ko alag samjha sakta hai.

[Requirements v1.0](REQUIREMENTS.md) · [Decisions S1–S6](DECISIONS.md) · [Design brief](FRONTEND.md) · [Acceptance checks](TESTS.md)

**Abhi kya maujood hai?** Repo mein `cars.csv`, `train.py`, `predict.py`, setup files aur design reference hain. Neeche diya gaya file structure, screens, model bundle aur database agle phases ka plan hain. Phase 3 student ki approval ke baad shuru hoga.

**Seedha us section par jayein**

| Kya samajhna hai? | Sections |
| --- | --- |
| App ka structure | [System](#1-system-architecture) · [Files](#2-proposed-folder-and-file-structure) · [Python responsibilities](#3-har-python-file-ka-kaam) |
| Data kahan jata hai? | [UI aur Python](#4-frontend-aur-backend-ki-communication) · [SQLite](#5-sqlite-history-design) · [CSV](#6-dataset-preprocessing) |
| AI kya karti hai? | [Training](#7-ai-training-evaluation-aur-model-file) · [Prediction aur deal](#8-prediction-aur-seller-deal-ka-flow) |
| Buyer ko kya dikhega? | [Navigation](#9-navigation-aur-shortlist-ka-flow) · [Screens](#10-frontend-plan) · [Errors](#11-validation-aur-error-handling) |
| Project kaise complete hoga? | [Tests](#12-testing-strategy) · [Roadmap](#13-implementation-roadmap) |

## 1. System architecture

Aik laptop par Streamlit browser mein screen dikhayega. Python usi laptop par data check karega aur calculations karega. UI aur calculation ke darmiyan seedhi Python function calls hongi. Alag API, login ya database server ki zaroorat nahi hai.

```mermaid
flowchart TB
    Student["Student runs training command"] --> Train["train.py"]
    Source[("cars.csv · read only")] --> Data["car_data.py"]
    Data -->|Eligible rows| Train
    Train -->|One local save| Bundle[("car_model.joblib")]
    Buyer["Buyer in browser"] <-->|Inputs and results| App["app.py · Streamlit and Plotly"]
    Data -->|Rows and choices| App
    App <-->|Car details and estimate| Predict["predict.py"]
    Data -->|Validation rules| Predict
    Bundle -->|Fitted pipeline and metrics| Predict
    App <-->|Demand, budget, A and B| Rules["rules.py"]
    App <-->|Save, view, reuse, delete| History["history.py"]
    History <-->|Local records| DB[("carwise.sqlite3")]
```

**Viva mein yaad rakhein** — Regression sirf advertised price seekhti hai. Deal label aik percentage rule hai. Budget list filtered ads se banti hai. History pehle se nikala hua result sambhalti hai. Data 28 September 2026 ke Pakistani ads ka hai. Actual sale price aur aaj ki market badal sakti hai.

## 2. Proposed folder and file structure

```text
CarWise-AI/
├── app.py                    NEW    Streamlit screens and Plotly
├── car_data.py               NEW    CSV, supported options and checks
├── train.py                  KEEP   Explicit training and evaluation
├── predict.py                KEEP   Shared prediction and CLI
├── rules.py                  NEW    Deal, shortlist and comparison
├── history.py                NEW    SQLite operations
├── cars.csv                  KEEP   Original read-only source
├── requirements.txt          KEEP   Tested versions in implementation
├── tests/                    NEW
│   ├── test_core.py
│   └── test_history.py
├── docs/
│   ├── ARCHITECTURE.md       Phase 2 design
│   ├── REQUIREMENTS.md
│   ├── DECISIONS.md
│   ├── FRONTEND.md
│   ├── CarWise_Design.html
│   ├── CarWise_AI_Requirements.docx
│   ├── TESTS.md
│   └── reference_cases.json
├── AGENTS.md
├── PROMPTS.md
├── README.md
├── README.txt
├── .gitignore
├── car_model.joblib          LOCAL  Created by training
└── carwise.sqlite3           LOCAL  Created for history
```

`NEW` files baad mein banengi. `KEEP` ka matlab existing file ka naam barqarar rahega. Python scripts ko approval ke baad improve karenge. CSV aur Word draft ko overwrite nahi karenge. `LOCAL` files Git aur submission ZIP se bahar rahengi. Paths project folder se resolve honge taake command kisi aur directory se chalane par bhi sahi data mile. Removed `.vscode` folder dobara nahi banega.

## 3. Har Python file ka kaam

| File | Input aur kaam | Output |
| --- | --- | --- |
| `app.py` | Sidebar, chhe screen functions, shared car form, buttons, messages, Plotly aur session state. | Buyer ko cards, charts, tables aur next actions. |
| `car_data.py` | pandas se CSV read kare. Required fields, cleaning, model list, filtered dropdown options, configuration aur mileage check kare. | Aik eligible table, row counts, valid choices aur field errors. |
| `train.py` | Explicit command par eligible rows split kare, transformations aur regression fit kare, NumPy aur scikit-learn se evaluation kare. | Metrics ka terminal summary aur aik trusted local Joblib file. |
| `predict.py` | Local model load aur check kare. Car details validate karwaye. Usi pipeline se aik estimate nikale. Standalone command bhi isi flow ko use kare. | Whole PKR, model version, MAE ya clear error. Dashboard ko saved test results bhi de. |
| `rules.py` | Positive whole PKR check kare. Deal ka gap, filtered shortlist aur do estimates ka farq calculate kare. | Label, ordered matches, comparison ya input error. |
| `history.py` | Python `sqlite3` se table tayyar kare. Record save, list, fetch aur confirmed ID delete kare. | Saved ID, rows ya operation ka error. |
| `tests/test_core.py` | Standard library `unittest` se data, training, leakage, predictions aur rules verify kare. | T01–T07 ke Python checks aur missing file cases. |
| `tests/test_history.py` | Temporary SQLite files par save, restart, reuse, retry aur delete check kare. | T08 aur T09 ke storage checks. |

Sirf `app.py` ko Streamlit ka pata hoga. Baqi functions ko terminal aur tests se bhi call kar sakte hain. Training ya sample prediction import par nahi chalegi. Ek hi kaam ke liye alag service, class ya folder banane ki zaroorat nahi hai.

## 4. Frontend aur backend ki communication

Streamlit mein widget badalne par page ka Python dobara chal sakta hai. Isay **rerun** kehte hain. `st.session_state` mein current screen aur drafts rakhenge. Model fitting aur database writes ko rerun se alag rakhenge.

| User ka action | Python ko kya milega | UI par kya wapas aayega |
| --- | --- | --- |
| Brand ya year badle | Ab tak ki compatible choices aur eligible data | Agle dropdown ke valid options. Purana result foran hat jayega. |
| Estimate Price | Sirf saat validated fields aur current model | Estimate, units, summary, MAE aur version. |
| Check Deal | Whole PKR estimate aur seller demand | Signed gap, percentage aur label. |
| Find Cars | Eligible listings, maximum budget aur optional filters | Total count aur ordered rows. UI das rows ka page dikhayegi. |
| Compare Cars | A aur B ke alag inputs aur optional demands | Dono estimates, absolute difference aur agar mumkin ho to lower gap. |
| Save / View / Delete | Verified result ya record ID | Confirmation, original record ya Retry. |

**State ke rules**

- Current car, A aur B ki apni copies hongi. Widget keys alag hongi. Screen badalne par drafts rahenge, chahe purana widget screen se hat jaye.
- Kisi car ki saat fields mein tabdeeli par sirf uski prediction aur deal hatengi. Purani listing ki demand doosri car ko transfer nahi hogi. Sirf demand badalne par estimate rahega aur deal clear hogi.
- Current estimate tabhi use hoga jab inputs aur model version match karein. Model badalne par dobara estimate mangenge. History mein pehle se saved values waise hi rahengi.
- Eligible data aur model ko file ki pehchan ke saath cache kar sakte hain. File replace ho ya Retry dabaya jaye to fresh read karein. File missing ho to purani cache se result na dikhayein. Browser session khatam hone par unsaved drafts ja sakte hain.

## 5. SQLite history design

`carwise.sqlite3` mein aik table `predictions` kaafi hai. Har row Save ke waqt ka **snapshot** hai, yani us waqt ki gaari, estimate aur rule ki copy. CSV database mein dobara store nahi hogi.

| Column | SQLite type | Rule |
| --- | --- | --- |
| `id` | TEXT PRIMARY KEY NOT NULL | Har naye successful result ki unique ID. Ek hi Save retry par wahi ID. |
| `saved_at` | TEXT NOT NULL | UTC mein ISO 8601 time. Buyer ko local date aur time. |
| `brand`, `model` | TEXT NOT NULL each | Valid pair. |
| `year`, `engine_cc` | INTEGER NOT NULL each | Eligible combination ka year aur cc. |
| `fuel_type`, `transmission` | TEXT NOT NULL each | Isi combination ki values. |
| `mileage_km` | INTEGER NOT NULL | Model ki allowed range mein whole km. |
| `estimate_pkr` | INTEGER NOT NULL | Positive whole rupees. |
| `demand_pkr` | INTEGER NULL | Checked deal ki positive demand. |
| `gap_pkr` | INTEGER NULL | Demand minus estimate, sign ke saath. |
| `gap_percent` | REAL NULL | Do decimal tak displayed percentage. |
| `deal_label` | TEXT NULL | Below estimate, Near estimate ya Above estimate. |
| `threshold_percent` | REAL NOT NULL | Save ke waqt rule ki limit, shuru mein 5. |
| `test_mae_pkr` | REAL NOT NULL | Us model ki test MAE. |
| `data_date`, `model_version` | TEXT NOT NULL each | Source date aur trained run ki pehchan. |

Sirf estimate save karne par chaaron deal fields NULL rahengi. Checked deal save karne par chaaron ikatthi bhari jayengi. Naya checked result nayi ID le sakta hai. Repeated click ke liye wahi ID use karein aur successful Save ke baad button disable karein. Seller ki personal information store nahi hogi.

```mermaid
flowchart TD
    R["Valid estimate or checked deal"] -->|Save| W["Write snapshot with result ID"]
    W -->|Commit| DB[("SQLite predictions")]
    W -->|Failure| Retry["Keep result visible and offer Retry"]
    Retry -->|Same ID| W
    DB --> L["History · newest first"]
    L --> V["View original snapshot"]
    V -->|Use Again| D["Copy inputs to a fresh draft"]
    D --> P["Validate and estimate with current model"]
    L -->|Delete| Q{"Confirm selected ID?"}
    Q -->|Cancel| L
    Q -->|Confirm| X["Delete only that ID and commit"]
    X --> DB
```

Har operation mein parameterized SQL aur short connection use hoga. Nayi database pehli baar create hogi. Existing database kharab ho to delete ya replace nahi karenge. Write fail hone par rollback, message aur Retry milega. Save ki confirmation commit ke baad hogi. View purane estimate ko dobara calculate nahi karega.

## 6. Dataset preprocessing

**D01–D04, A01** · Preprocessing ka pehla hissa rows saaf karna hai. Doosra hissa, yani encoding aur scaling seekhna, split ke baad hoga.

```mermaid
flowchart TD
    CSV[("Original cars.csv")] --> Check{"Required columns and numeric formats valid?"}
    Check -->|No| Stop["Identify file or field and stop affected work"]
    Check -->|Yes| Eight["Select eight columns and preserve row order"]
    Eight --> Clean["Remove incomplete rows and exact duplicates"]
    Clean --> Filter["Check brand-model pairs, year and engine"]
    Filter --> Rows["Eligible listings"]
    Rows --> Train["Training and test split"]
    Rows --> UI["Dropdowns and mileage limits"]
    Rows --> Market["Market charts and budget search"]
```

1. Original file ko read-only kholein. `brand`, `model`, `year`, `engine_cc`, `fuel_type`, `transmission`, `mileage_km` aur `price_pkr` check karein. Sorting ties ke liye original order bachayein.
2. In aath columns mein incomplete rows hatayein. Phir sirf woh duplicates hatayein jinki aath values same hain. Do identical specs ki alag asking prices ho sakti hain.
3. Honda City aur Civic, Suzuki Alto, Cultus, Mehran, Swift aur Wagon R, Toyota Corolla, Vitz aur Yaris rakhein. Year 2010–2026 aur engine 600–2,000 cc, dono limits samait.
4. Har step ka count report karein. Supplied file par 10,589 rows se 203 incomplete aur 12 duplicates nikal kar 10,374 bachti hain. Filters ke baad 4,175 eligible rows aati hain. Ye sanity checks hain. App har run mein actual rows ginegi.
5. Isi eligible table se six-field combinations aur har model ki minimum aur maximum mileage nikalein. Unusual listings review ke liye flag karein. Misal ke taur par sirf aik eligible Diesel ad se poori Diesel market ka andaza lagana mushkil hai.

## 7. AI training, evaluation aur model file

### Starter ki achi baatein aur kamiyaan

| File | Phase 1 mein kya mila | Agla design |
| --- | --- | --- |
| `train.py` | Split ke baad encoder aur scaler fit hote hain. Import par training chalti hai. Metrics sirf print hote hain. | Sahi split aur pipeline barqarar. Explicit training command, missing data checks, baseline, model version aur chart ke test pairs save honge. |
| `predict.py` | Sample car code mein fixed hai. Sirf chaar text fields ki compatibility check hoti hai. Fractional km, 2,000 cc Civic aur manfi price accept hue. | CLI aur UI aik hi prediction function use karenge. Exact data match, mileage, model compatibility aur positive output lazmi honge. |

### Training flow

```mermaid
flowchart TD
    E["Eligible listings in original order"] --> XY["X = seven features, y = price_pkr"]
    XY --> Split["80 / 20 split with seed 42"]
    Split --> Tr["Training rows"]
    Split --> Te["Untouched test rows"]
    Tr -->|Four text fields| Enc["Fit one-hot encoder"]
    Tr -->|Three numeric fields| Scale["Fit standard scaler"]
    Enc --> Mat["Join transformed training columns"]
    Scale --> Mat
    Mat --> Reg["Fit multiple linear regression"]
    Tr -->|Training prices| Reg
    Reg --> Pipe["Fitted scikit-learn pipeline"]
    Te -->|Test features only| Apply["Transform and predict without fitting"]
    Pipe --> Apply
    Tr -->|Training median| Eval["MAE, R² and baseline comparison"]
    Te -->|Test prices only for scoring| Eval
    Apply --> Eval
    Eval -->|Metrics and test pairs| File[("car_model.joblib")]
    Pipe --> File
```

- **Features X** — Brand, model, fuel type aur transmission ko one-hot encoding se 0/1 columns mein badlein. Year, mileage aur engine cc ko training mean aur standard deviation se scale karein. `ColumnTransformer` in dono groups ko jorega.
- **Target y** — `price_pkr` woh asking price hai jo model seekhta hai. Linear Regression weights aise choose karti hai ke training par squared errors ka sum kam se kam ho.
- **Leakage se bachao** — 3,340 training aur 835 test rows ka split pehle karein. Encoder, scaler aur model sirf training data par fit hon. Test par sirf transform, predict aur evaluation karein. Test data dekh kar features ya model tune na karein. Agar kabhi experiments approve hon to training rows ke andar validation karein.
- **Price ka role** — Listing price, seller ki demand, budget, dashboard ka median, history aur row number kabhi X mein nahi jayenge. Full eligible data UI choices ke liye theek hai. Us se model ke learned statistics nahi banenge. Unknown text se encoder crash na kare, magar unsupported car ko validation pehle rok de.

### Evaluation ka matlab

| Check | Kaise niklega | Phase 1 reference |
| --- | --- | --- |
| MAE | Har test ad par predicted aur listed price ka absolute farq lein, phir average. | PKR 416,799, taqreeban 4.17 lakh. |
| R² | Har prediction error ka square le kar jorein. Is sum ko test prices ke apne mean se squared differences ke sum par divide karein. Jawab ko 1 se minus karein. | 0.868. Model test prices ki taqreeban 86.8% variation explain karta hai. Isay percent accuracy kehna ghalat hoga. |
| Median baseline | Har test car ke liye training median PKR 3,397,500 lagayein. Usi test set par MAE nikalein. | PKR 1,238,347. Regression ka average error taqreeban 66.3% kam tha. |
| ±5% check | Count karein jahan absolute gap estimate ke 5% ya us se kam ho. | 235 / 835, taqreeban 28.1%. Ye deal rule ki limit samjhata hai. |

MAE aur R² ke liye tamam test rows ki unrounded predictions use hongi. Buri predictions hata kar score behtar nahi dikhayenge. Civic ki 141 test rows par MAE taqreeban 7.53 lakh thi. Is liye har model ka sample count aur error dekhna useful hai. Aik car ke liye overall MAE ko guaranteed range na batayein. Trim, condition, repairs aur city dataset ke inputs mein nahi hain.

### Joblib mein kya store hoga

Aik local `car_model.joblib` mein fitted pipeline, feature order, training time se bana model version, source date, CSV ki file pehchan (checksum), library versions, split settings, row counts, MAE, R², median baseline, ±5% count aur held-out listed/predicted pairs rahenge. Is se Dashboard aur Predict Price aik hi run ke results dikhayenge.

Successful evaluation ke baad hi nayi file publish karein. Failed training par pichli working file mehfooz rahe. Sirf apne laptop par train ki hui trusted file load karein. Purani starter file mein metadata missing ho to student ko naya training run karne ka message dein. App missing file ko khud train nahi karegi.

## 8. Prediction aur seller deal ka flow

```mermaid
flowchart TD
    In["Selected car"] --> Valid{"Valid inputs?"}
    Valid -->|No| Fix["Keep valid inputs and show first error"]
    Valid -->|Yes| Load{"Model ready?"}
    Load -->|No| Msg["Show training instructions"]
    Load -->|Yes| P["Saved pipeline predicts from seven fields"]
    P --> OK{"Valid price?"}
    OK -->|No| Block["Block deal, ranking and save"]
    OK -->|Yes| Card["Estimate, lakh, MAE and model version"]
    Card -->|Optional Save| Save["Save estimate"]
    Card -->|Check Deal| Ask{"Valid demand?"}
    Ask -->|No| Repair["Correct demand and keep estimate"]
    Ask -->|Yes| Deal["Apply threshold, show gap and label"]
    Deal -->|Optional Save| Both["Save checked deal"]
    Card -->|Select A or B| Compare["Compare Cars"]
```

`predict.py` ko user ki saat values milengi. Woh sahi column names aur order mein aik pandas row banayega. Saved pipeline usi tarah data transform karegi jaisa training mein seekha tha. NumPy se finite result check karke nearest whole PKR dikhayenge. Model kisi valid input par bhi manfi price de sakta hai. Usay zero ya fabricated price mein nahi badalenge.

**Deal ka hisaab** — Whole estimate ko E aur demand ko D samjhein. Gap `D − E` hai. Percentage `100 × (D − E) / E` hai. Rounding se pehle ±5% ka rule lagayenge. Dono boundaries Near estimate hain. Display par do decimal places dikhayenge. Border par confusion ho to actual PKR gap bhi saath dikhayenge.

**Viva example** — 2019 Honda Civic, 1,800 cc, Petrol, Automatic aur 75,000 km par starter ne PKR 5,441,753 diya. PKR 5,800,000 ki demand se farq +358,247 ya +6.58% tha. Label Above estimate banta hai. Gap average error se chhota hai, is liye car ki condition aur variant bhi check karein. Ye test example hai. App hamesha current pipeline se price nikalegi.

## 9. Navigation aur shortlist ka flow

Sidebar se har core screen khul sakti hai. Neeche arrows un shortcuts ko dikhate hain jo buyer ki current car saath le kar jate hain.

```mermaid
flowchart TD
    Home["Dashboard · first screen"] -->|Estimate| Price["Predict Price"]
    Price -->|Current estimate| Deal["Check Deal"]
    Deal -->|Edit car| Price
    Home -->|Sidebar| Search["Find Cars"]
    Search -->|Review listing| Price
    Search -->|Send to A or B| Compare["Compare Cars"]
    Price -->|Send to A or B| Compare
    Deal -->|Send with demand| Compare
    Price -->|Save| Hist["History"]
    Deal -->|Save result| Hist
    Hist -->|Use Again| Price
    Compare -->|Edit one slot| Compare
```

### Budget-Based Car Recommendations

```mermaid
flowchart TD
    B["Maximum budget and optional filters"] --> V{"Valid whole PKR?"}
    V -->|No| Err["Correct budget"]
    V -->|Yes| F["Apply budget and all selected filters"]
    D[("Eligible ads")] --> F
    F --> Any{"Any matches?"}
    Any -->|No| Empty["Keep filters and offer Reset"]
    Any -->|Yes| Sort["Sort and show up to ten per page"]
    Sort -->|Review| Draft["Prefill car and separate seller demand"]
    Sort -->|Send| AB["Replace A or B only"]
    Draft -->|Estimate Price| Card["Show result in Predict Price"]
    Card -->|Send to A or B| AB
    AB --> Estimate["Estimate each comparison car"]
    Estimate --> Pair{"Two valid estimates?"}
    Pair -->|No| Missing["Keep other slot and request missing car"]
    Pair -->|Yes| Diff["Show absolute PKR difference"]
    Diff --> Both{"Two valid demands?"}
    Both -->|No| Hide["Keep estimates and hide deal ranking"]
    Both -->|Yes| Rank["Show lower signed gap or tie"]
```

- **Selection** — Listed demand budget ke barabar ya kam ho. Brand, model, transmission, fuel aur engine ke jitne filters select hon woh sab match karein. Yeh purane ads ka shortlist hai. Koi live availability ya second AI model assume nahi karenge.
- **Order** — Budget ke andar sab se zyada price pehle, phir kam mileage, phir naya year, phir brand aur model alphabetically, aakhir mein original file order. Pagination sorting ke baad hogi.
- **Comparison** — Dono slots ka estimate alag niklega. Absolute difference hamesha positive ya zero hoga. Dono demands milne par chhota signed percentage gap batayein. Misal ke taur par −6% ka gap +1% se chhota hai. Do displayed percentages barabar hon to tie dikhayein. Is se gaari ki overall quality ka faisla nahi hota.

## 10. Frontend plan

[Design sample](CarWise_Design.html) ke pehle teen views se sidebar, spacing aur result cards ki direction li hai. Baqi teen screens bhi isi style mein hongi. Sample ka HTML ya prices app mein embed nahi honge.

### Shared visual style

| Hissa | Screen par kaise dikhega |
| --- | --- |
| Sidebar | Dark petrol `#102F36`, off-white labels aur mint `#B9F4D9` active row. Upar CarWise AI, beech mein chhe labels, neeche Pakistan aur September 2026. |
| Canvas aur cards | Cool grey `#F3F6F7` background. White panels, `#D9E3E6` border, 10–12 px corners. |
| Text | Local Segoe UI ya system sans serif. Heading 28–32 px, body 15–16 px, main price 30–36 px. Dark text `#102F36` aur secondary text `#506870`. Numbers aligned hon. |
| Buttons | Har section ka aik main action green `#006951` aur white text mein. Reset, Save aur Compare outline mein. Delete alag aur confirmation ke saath. Keyboard focus visible ho. |
| Spacing | Outer margin 24–32 px, sections ke darmiyan 16–20 px, controls 40–44 px high. |
| Status | Label aur signed number pehle. Rang sirf extra ishara hai. PKR poore rupees mein, lakh aur percentage do decimals mein. |
| Responsive layout | 1366 × 768 par main action aasani se mile. Chhoti width par sidebar collapse ho, columns stack hon aur charts width ke saath resize hon. Horizontal page scroll se bachein. |

Streamlit ke apne widgets aur theme ko pehli preference dein. CSS thori aur stable rakhein. Remote fonts, online icons aur internet se chart data ki zaroorat nahi hogi.

### Dashboard · F01–F04

- Upar **Market overview**, data month aur Estimate Price shortcut. Neeche Brand, Model Year aur Reset filters.
- Pehli row mein listings aur model count, median aur min–max asking price ke cards. Zero matches par clear message aur Reset.
- **Market** section mein interactive Plotly charts. Brand ka average bar chart, year ka median line chart, mileage aur price ka scatter plot, transmission counts ka bar chart. Axes par units aur hover par exact values dikhayenge. Scatter par zoom aur reset available honge.
- **Model performance** mein MAE, R², baseline aur test count. Scatter plot par x-axis listed PKR, y-axis predicted PKR aur diagonal equality line. Market filters sirf Market section ko badlenge.

### Predict Price · F05–F06

Left panel mein **Car details** ki do columns, neeche full-width mileage aur allowed range. Brand → Model → Year → Engine → Fuel → Transmission ki chain mein agla dropdown valid choice ke baad khulega. Change foran register ho taake stale price screen par na rahe. Estimate Price aur Reset form ke neeche honge.

Right panel mein shuru mein short guidance hogi. Success par dark result card mein PKR sab se bara, mint lakh amount, car summary aur data month. Neeche MAE aur limitations ke saath Check Deal, Compare aur Save. Chhoti screen par card inputs ke baad aayega.

### Check Deal · F07

Left par selected car, Edit Car, seller demand in PKR, lakh preview aur Check Deal. Right par neutral label, signed difference, percentage, seller demand, estimate aur test MAE. Neeche ±5% ki short explanation, Compare Cars aur Save Result. Estimate missing ho to Predict Price ka button. Sirf demand change ho to purana label hat jaye.

### Find Cars · F08–F09

Maximum Budget sab se upar, phir optional filters, Search aur Reset. Count ke saath **September 2026 listings** aur sorting ki wajah likhein. Har row mein saat details, listed demand, Review, Send to A aur Send to B. Previous aur Next sirf valid page par active hon. Narrow screen par rows compact cards ban jayengi. Zero matches par filters preserve hon.

### Compare Cars · F10–F11

A aur B ke do labelled panels. Har slot mein manual car ya selected listing, same order mein fields, estimate aur optional demand. Neeche common comparison mein estimated difference, deal gaps aur tie ya missing demand ka message. Replace A se B ki details nahi badlengi. Small window par A aur B headings ke saath panels stack honge.

### History · F12–F13

Newest entry pehle. Har entry mein date, car, estimate aur available deal label. View mein saved inputs, MAE, data date aur model version dikhayenge. Use Again naya draft banayega. Delete ke saath selected car aur time dikha kar Confirm aur Cancel denge. Khali list par Predict Price shortcut hoga.

## 11. Validation aur error handling

Pehle dropdown user ko sahi choices dega, phir Python dobara check karega. Loading ke waqt short status aur disabled submit hoga. Error par pehli problem aur uska hal batayenge. Correct fields preserve hongi. Success par fresh result ya save confirmation milegi.

| Situation | Buyer ko kya dikhega | Kya available rahega |
| --- | --- | --- |
| Unsupported six-field combination | “Choose an engine listed for this model year.” | Valid choices aur correction. |
| Blank, fractional, negative ya out-of-range km | Selected model ki actual minimum aur maximum range. | Baqi car details. |
| Budget ya demand zero, fractional ya missing | “Enter a positive whole amount in PKR.” | Demand optional ho to estimate alag se chalega. |
| Missing CSV, malformed data ya missing field | File ya column ka naam aur supplied CSV restore karne ka tareeqa. | Saved history ka View. Affected search, dashboard data aur new estimates disabled. |
| Model missing, corrupt ya data se mismatch | “Train the model in VS Code, then retry.” | Valid market charts, search aur History. |
| Invalid prediction | “An estimate is unavailable for these details. Review the inputs.” | Edit aur Reset. Is result ko save, rank ya classify nahi karenge. |
| DB locked, unreadable ya write fail | Issue aur Retry. Save fail ho to success message nahi aayega. | Current estimate aur independent screens kaam karengi. |

Training mein valid split na ban sake to terminal par reason dein. Buyer ko Python traceback nahi dikhayenge. Missing file aur failed write tests disposable copies mein honge.

## 12. Testing strategy

Ye future app ke checks hain. Phase 2 mein application test pass hone ka daawa nahi hai. [Reference cases](reference_cases.json) sirf expected values compare karne ke liye hain. Buyer ke screens par in se data load nahi hoga.

| Test | Kaise verify karenge | Expected result |
| --- | --- | --- |
| T01 · D01, A01–A05 | Seed 42 se do fresh runs. Feature names, split, training-only categories aur scaler averages check karein. Test prices badal kar verify karein ke fitted predictions same rehti hain. Saved model reload karein. | 3,340 / 835 split. MAE 416,799 ±1,000 PKR. R² 0.868 ±0.002. Baseline se kam MAE. Reload par same outputs aur chart mein 835 actual pairs. |
| T02 · F01–F04 | Dashboard par Honda select, year filter, hover aur Reset. | Honda 1,280, Reset par 4,175 ads aur PKR 3,375,000 median. Model chart aur metrics unchanged. |
| T03 · F05–F06, B01 | Sample Civic par 75,000 ko 100,000 km karein. | PKR 5,441,753 ke ±100 mein pehla estimate. Edit par result clear. Dobara calculate karne par taqreeban PKR 5,402,687. |
| T04 · D02–D04, B01 | Toyota Civic, Civic 2,000 cc, 2009, −1, 125.5 aur 720,001 km try karein. Civic ke 9 aur 720,000 km bhi check karein. 2012 manual petrol Mehran 800 cc, 760,000 km aur forced invalid model outputs test karein. | Invalid inputs reject, valid mileage limits accept. NaN, infinity, zero ya manfi estimate par no deal, ranking ya Save. Demand blank ho to estimate allowed. |
| T05 · F07, B02 | PKR 5,000,000 estimate par 4,749,999, 4,750,000, 5,250,000 aur 5,250,001 ki demands. | Below, Near, Near, Above. Demand change se estimate same. Civic case mein +6.58%. |
| T06 · F08–F09, B03 | 30 lakh, Automatic, Petrol. Pages aur A/B transfer. Phir PKR 1 budget. | 382 results. Pehli car 2021 Cultus, 69,300 km. Listed demand transfer ho. PKR 1 par empty state. |
| T07 · F10–F11, B04 | Reference Civic aur Corolla, equal displayed gaps, missing demand aur Replace A. | Estimates ka farq PKR 363,001. Corolla +0.42% lower. Phir tie, phir ranking hide. B unchanged. |
| T08 · F12–F13, B05 | Temporary DB mein Save, repeated click, restart, View, retrain, Use Again, failed write, Retry, Cancel aur confirmed Delete. | Duplicate nahi bane. Original snapshot preserve ho. Sirf selected ID delete ho. |
| T09 · Q01–Q08 | Clean Windows setup, second run, offline demo, missing files, keyboard, 1366 × 768 at 100% zoom aur narrower width. | No clipped controls. Data loss ke baghair recovery. Model load ke baad 10 predictions aur 10 searches mein har group ke kam az kam 9 results 2 seconds ke andar. |
| T10 · O01–O02 | Deferred | Release 1 ka hissa nahi hai. |

**Evidence** — Python checks ke saath real browser mein poora flow chalana hai. [TESTS.md](TESTS.md) mein date, OS, package versions, data date, seed, model version, input, actual output, status aur screenshot ya terminal evidence record karein. Windows laptop par jo check na ho sake usay pending rakhein. T01–T09 pass hon to core demo ready hoga.

## 13. Implementation roadmap

| Phase | Kaam | Agle step se pehle kya dekhna hai |
| --- | --- | --- |
| 2 · Abhi | Requirements, decisions aur design review. | Student architecture aur Phase 3 approve kare. |
| 3 · Data aur AI | `car_data.py`, existing training aur prediction scripts aur core tests. CLI barqarar. | T01 aur T03–T04 ke Python checks. Repeatable training, saved model reload aur invalid inputs ka proof. |
| 4 · Dashboard aur Predict Price | Streamlit navigation, shared form, Plotly charts, result card aur responsive layout. | T02, T03 aur relevant T04 browser checks. Sirf working screens sidebar mein dikhayein. |
| 5 · Deal aur shortlist | `rules.py` ke saath Check Deal, Find Cars aur Compare Cars connect karein. | T04–T07, exact thresholds, search order, paging aur A/B state. |
| 6 · History | `history.py` ke saath local Save, View, Use Again, Delete aur failure handling. | T08 aur T09 ke storage aur recovery checks. Ab chhe screens available hon. |
| 7 · Full demo | Puri buyer journey, offline, timing, layout aur regression checks. | T01–T09 ki evidence aur outstanding issues. |
| 8 · Submission | Tested dependency versions, Windows guide, dataset credit, viva notes aur permitted clean package. | Fresh extraction aur saved model ke saath repeat run. Personal history, secrets aur local model ZIP mein nahi jayenge. |

**Future Windows workflow** — VS Code terminal mein project root aur configured Python environment se student training ke liye `python train.py`, CLI example ke liye `python predict.py` aur UI banne ke baad `python -m streamlit run app.py` use karega. Tests banne par `python -m unittest discover -s tests` chalega. Repeat demo mein compatible model milne par training skip hogi.

**Short English viva answer**

> CarWise uses one local Streamlit app. A linear regression pipeline trained on seven car features estimates the advertised price. Python rules compare the seller's demand and filter historical listings by budget. SQLite stores only the results the buyer chooses to save.

**Phase 2 yahan khatam hota hai.** Phase 3 aur application code student ki approval ke baad shuru honge.
