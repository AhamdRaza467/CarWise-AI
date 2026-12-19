CarWise AI | Used car asking prices in Pakistan
AI lab starter for VS Code on Windows

First run
---------
1. Install Python (3.12 recommended) and Microsoft's Python extension in VS Code.
2. Extract the ZIP. Choose File > Open Folder and select the inner CarWise
   folder that contains train.py, predict.py, cars.csv and .vscode.
3. Press Ctrl+Shift+B. If prompted, choose CarWise - First run.
   This task creates .venv inside this folder using the Windows py launcher,
   installs the packages from requirements.txt, runs train.py and then predict.py.
   Internet access is needed to install the packages. No CSV download is needed.
4. The terminal should show about 54.42 lakh for the sample 2019 Honda Civic.
   The saved training output is car_model.joblib in this folder.

Try another car
----------------
In predict.py change mileage_km from 75000 to 100000 and save with Ctrl+S.
Press Ctrl+Shift+D, select CarWise - Predict and click the green play button.
You can also use Terminal > Run Task > CarWise - Predict.
To train again after editing train.py, use CarWise - Train.
For the editor's Run Python File button, press Ctrl+Shift+P, choose
Python: Select Interpreter and select the .venv inside this project.
Only load the model you trained yourself.

Manual setup or troubleshooting
-------------------------------
If VS Code cannot find the tasks, open the folder containing .vscode.
If the py launcher is missing, use python instead of py on the first line.
If neither works, install Python from https://www.python.org/downloads/windows/
and restart VS Code. Run these commands in Terminal > New Terminal.

    py -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    .\.venv\Scripts\python.exe train.py
    .\.venv\Scripts\python.exe predict.py

These commands run the project's Python directly. You can leave PowerShell
execution policy unchanged. If an import fails, repeat the installation line
and select the .venv interpreter for the editor.

What the model learns
---------------------
The inputs are brand, model, fuel type, transmission, year, distance driven
in kilometres and engine size in cc. The target is price_pkr. The price is
kept out of the inputs. The encoder changes text into 0/1 columns. The scaler
puts the numeric columns on similar scales. Linear regression learns weights
that minimize the sum of the squared errors on the training rows.

The CSV contains 10,589 listings. The starter uses 4,175 rows after removing
incomplete and identical eight-column rows and selecting these models.

    Honda    Civic, City
    Suzuki   Alto, Cultus, Mehran, Swift, Wagon R
    Toyota   Corolla, Vitz, Yaris

Model years are 2010 to 2026 and engine sizes are 600 to 2000 cc.
These choices keep the first demo focused. The model cannot estimate every
car in the CSV. Valid combinations and ranges may differ for each model.

How to check the result
-----------------------
Training uses 3,340 rows. The other 835 rows are held back for testing.
With random_state=42, the reference run gave MAE of PKR 416,799 and R
squared of 0.868. Small numeric differences across versions are possible.
MAE is the average absolute difference between a prediction and a listing.
R squared is a measure of fit on the test data, not percentage accuracy.

Try changing only mileage_km in predict.py. Observe the change and explain
which input changed. Compare the first held-out example in train.py with its
recorded asking price. The test prices were hidden during training.

Limitations and credit
----------------------
Prices are seller demands from 28 September 2026. Actual sale prices and
current market conditions can differ. Condition, repairs and exact trim are
outside this starter model. Some listing data may contain errors. Results are
for learning and do not establish whether a seller's price is fair.

For education and research only. Dataset by Danish Javaid Meo, based on
PakWheels listings. Original content belongs to PakWheels and its users.
Pakistan Used Cars Dataset: Prices & Specs 2026
https://www.kaggle.com/datasets/danishjmeo/pakistan-used-cars-dataset-prices-and-specs-2026

cars.csv contains eight columns of pakwheels_used_cars_2026_clean.csv.
All original rows are retained. Ad URLs and titles are omitted. To rerun
with the original file, save a copy of that CSV as cars.csv in this folder.
