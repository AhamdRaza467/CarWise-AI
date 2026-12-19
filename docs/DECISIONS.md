# CarWise AI · Phase 2 decisions

**19 December 2026 · Requirements v1.0**
Student ne six features aur technology stack approve kar diye hain. [Requirements](REQUIREMENTS.md) final hain. [Architecture](ARCHITECTURE.md) review ke liye tayyar hai. Phase 3 ki approval abhi baqi hai.

## Scope decisions

“Retained” ka matlab hai ke pehle draft ka rule is version mein bhi use hoga. Student ne Phase 2 mein in numbers ko alag se approve ya change nahi kiya.

| ID | Faisla | Status | Release 1 mein kya hoga |
| --- | --- | --- | --- |
| S1 | Core screens | Approved | Interactive Analytics Dashboard, AI Car Price Prediction, Seller Deal Evaluation, Budget-Based Car Recommendations, Side-by-Side Car Comparison aur Prediction History. Sidebar ke chhote naam SRS section 1 mein hain. |
| S2 | Dataset aur units | Retained | 28 September 2026 ki PakWheels listings. Honda, Suzuki aur Toyota ke 10 models. Year 2010–2026, engine 600–2,000 cc aur dataset mein maujood combinations. PKR aur lakh dono dikhayenge. Original CSV mehfooz rahegi. |
| S3 | Deal labels | Retained | Estimate se −5% se +5% tak dono limits samait “Near estimate”. Neeche “Below estimate”, upar “Above estimate”. Saath average test error dikhayenge. Ye rule hai, price ki guarantee nahi. |
| S4 | Prediction History | Approved | Local SQLite mein user ki marzi se Save. View, Use Again aur confirmation ke baad Delete. Purani entry ka estimate aur model version retraining ke baad bhi wohi rahenge. |
| S5 | Depreciation prediction | Deferred | Core app mein iska tab, model ya workflow nahi hoga. O01, O02 aur T10 future options hain. Purani gaariyon ka comparison future resale ka proof nahi deta. |
| S6 | AI aur viva | Approved | scikit-learn ki aik Multiple Linear Regression. Budget par filtering aur sorting, deal aur comparison par simple maths. Koi extra algorithm ya report format instructor ki taraf se abhi share nahi hua. |

## Technology decisions

| Kaam | Approved choice | Wajah |
| --- | --- | --- |
| App aur screens | Python, Streamlit | Student aik local app mein har screen ka flow samjha sakta hai. |
| Data aur numbers | pandas, NumPy | CSV ko saaf karna, filter lagana aur numerical results check karna. |
| Training aur prediction | scikit-learn, Multiple Linear Regression | Saat inputs se PKR mein aik numeric estimate milta hai. |
| Charts | Plotly | Buyer hover aur zoom se market aur test prices dekh sakta hai. |
| Model save karna | Joblib | Fitted preprocessing aur regression dobara use ho sakte hain. |
| History | SQLite through Python `sqlite3` | Records laptop par rehte hain aur restart ke baad bhi milte hain. |

## Phase 1 se kya badla

| Finding | Faisla aur test |
| --- | --- |
| Starter ne 2,000 cc Civic, 125.5 km aur model ki maximum mileage se zyada value accept ki. | D02–D03 aur T04 mein exact configuration aur whole kilometres ki checks. |
| Aik eligible Mehran ki prediction manfi thi. | B01 aur T03–T04 mein invalid price ko deal, ranking aur Save tak pohanchne se rokna hai. |
| Average error 4.17 lakh tha. 835 mein se 235 listings hi ±5% mein thin. | A05 aur F07 mein MAE saath dikhana hai. T01 mein original split, baseline aur tolerances barqarar rahenge. |
| README aur purane prompts mein VS Code tasks ka zikr hai. Student ne folder hata diya hai. | Q08 ke mutabiq terminal commands use hongi. `.vscode` dobara nahi banega. Ye faisla purani task instructions par lagu hai. |
| Design mein teen static views hain. | F01–F13 ke mutabiq tamam chhe screens real data se chalengi. HTML aur test examples sirf reference hain. |

## Review history

- **19 December 2026 · Phase 1** — Starter aur data review hua. Test results ki reference values verify hui thin. Working UI ka acceptance test baqi hai.
- **19 December 2026 · Phase 2** — S1–S6 aur stack upar record hain. Requirements, decisions aur architecture ki documentation ki gayi. Original Word draft aur dataset unchanged hain. Dataset ka credit Danish Javaid Meo aur PakWheels ko dena hai. Public sharing se pehle education / research notice, permission aur personal details check karni hain.

## Architecture review

File split, SQLite table, model file ka format aur roadmap design proposals hain. Inki tafseel [ARCHITECTURE.md](ARCHITECTURE.md) mein hai. **Phase 3 student ki approval ke baad hi shuru hoga.**
