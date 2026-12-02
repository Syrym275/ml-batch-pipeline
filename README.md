# Batch Prediction Pipeline (Practical Task 7)

A small, realistic batch ML system: a database holds input rows, a script runs a trained model on the
rows that have no prediction yet and writes the results back, and a scheduler repeats this
automatically every 5 minutes.

Dataset and model come from Practical Task 6: the Heart Disease dataset (`heart.csv`) and a
`StandardScaler + LogisticRegression` pipeline (`model.joblib`, trained by `train.py`).

```
database (SQLite)                batch_predict.py                    scheduler.py
┌────────────┐  rows without   ┌───────────────────────────┐   every 5 minutes
│ input_data │ ─ prediction ─► │ load model → predict      │ ◄──────────────────
└────────────┘                 │ write results             │
┌────────────┐ ◄────────────── └───────────────────────────┘
│ predictions│
└────────────┘
```

## Project structure

```
├── db.py                  # database path, table definitions, connection helper
├── init_db.py             # creates the tables and loads heart.csv into input_data
├── batch_predict.py       # THE BATCH JOB: read -> load model -> predict -> write
├── scheduler.py           # runs the batch job every 5 minutes (APScheduler)
├── simulate_new_data.py   # adds new rows to input_data (to see the scheduler pick them up)
├── show_results.py        # prints row counts and the latest predictions
├── train.py               # (from Practical 6) trains the model and saves model.joblib
├── model.joblib           # trained model
├── heart.csv              # dataset
├── requirements.txt
├── Dockerfile
├── data/                  # batch.db is created here
└── logs/                  # batch.log is written here by the scheduler
```

## Database

SQLite (a single file, `data/batch.db`, no server needed).

**`input_data`**: `id` + one column per feature

| id | age | sex | cp | trestbps | chol | fbs | restecg | thalach | exang | oldpeak | slope | ca | thal |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|

**`predictions`**

| id | prediction | prediction_timestamp |
|---|---|---|
| id of the row in `input_data` (primary + foreign key) | predicted class, 0 or 1 | when it was predicted (UTC) |

## How to run

```bash
# 1. install dependencies (optional: create a virtual environment first)
pip install -r requirements.txt

# 2. create the database and load the data (302 unique patients)
python init_db.py

# 3. run the batch job once, by hand
python batch_predict.py

# 4. look at the results
python show_results.py
```

### Run it automatically (scheduler)

```bash
python scheduler.py                        # every 5 minutes (runs once immediately)
INTERVAL_MINUTES=10 python scheduler.py    # every 10 minutes
```

Windows PowerShell: `$env:INTERVAL_MINUTES=10; python scheduler.py`

To watch it work, leave the scheduler running and in a second terminal add new data:

```bash
python simulate_new_data.py --n 10    # 10 new rows arrive without a prediction
python show_results.py                # after the next run they have predictions
```

Every run is printed to the console and written to `logs/batch.log`.

### Alternative: cron (Linux / macOS)

Instead of `scheduler.py`, let cron run the batch job every 5 minutes (`crontab -e`):

```cron
*/5 * * * * cd /path/to/batch-prediction-pipeline && /usr/bin/python3 batch_predict.py >> logs/cron.log 2>&1
```

### Docker (optional)

```bash
docker build -t batch-pipeline .
docker run -v batch-data:/app/data batch-pipeline
```

## How the batch job works (`batch_predict.py`)

1. connects to the database (creates the tables if they are missing)
2. reads the rows of `input_data` that have **no prediction yet** (`LEFT JOIN predictions ... WHERE p.id IS NULL`)
3. loads the trained model from `model.joblib`
4. generates predictions (feature columns in the same order as in training)
5. writes `id`, `prediction` and a UTC `prediction_timestamp` into `predictions`, in one transaction

Because only unpredicted rows are selected, each run processes only new data, and running the job twice
in a row never creates duplicate predictions. The scheduler runs only one batch at a time, and an error
in one run does not stop the following runs.

> Educational project only. Not for medical use.
