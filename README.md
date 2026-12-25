# Rubric Dashboard

A web dashboard that compares student skill scores before and after training, across cohorts.

**All data in this repository is made up.** It does not describe real students.

![Dashboard](images/dashboard.png)

## Features

- Average score before, after and gain, for a cohort or a single student
- Most and least improved skill
- Gain comparison between cohorts
- List of students needing support (final average below 2.5 or gain below 0.7)
- CSV report download

## Tech stack

Python, FastAPI, pandas, JavaScript, Chart.js

## Run it

```bash
pip install -r requirements.txt
python -m uvicorn main:app --reload
```

Open http://127.0.0.1:8000

## Test

```bash
pip install -r requirements-dev.txt
python -m pytest
```

## API

| Endpoint | Returns |
|---|---|
| `/api/cohorts` | Available cohorts |
| `/api/students?cohort=1` | Student names |
| `/api/summary?cohort=1&student=` | Averages and gains |
| `/api/comparison` | Skill averages for every cohort |
| `/api/support?cohort=1` | Students needing support |
| `/api/report?cohort=1` | CSV download |

## Data format

Add a file named `data/cohort_<number>.csv` with a `name` column and a `before_<Skill>` and `after_<Skill>` column for each skill. Scores run from 1 to 5. Run `python generate_data.py` to recreate the demo files.

## Deploy on Render

- Build command: `pip install -r requirements.txt`
- Start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`

## Author

**Shamini S**
