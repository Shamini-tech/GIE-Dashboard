"""Rubric dashboard: compare student skill scores before and after training."""
import csv
import io
import re
from pathlib import Path

import pandas as pd
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import Response
from fastapi.staticfiles import StaticFiles

BASE = Path(__file__).parent
DATA = BASE / "data"
app = FastAPI(title="Rubric Dashboard")


def cohort_ids():
    """Return the numbers of the cohort files that actually exist."""
    found = (re.fullmatch(r"cohort_(\d+)\.csv", p.name) for p in DATA.glob("cohort_*.csv"))
    return sorted(int(m.group(1)) for m in found if m)


def load(cohort: int) -> pd.DataFrame:
    """One row per student and skill, with before, after and gain."""
    if cohort not in cohort_ids():
        raise HTTPException(404, f"Cohort {cohort} not found")
    wide = pd.read_csv(DATA / f"cohort_{cohort}.csv")
    skills = [c[len("before_"):] for c in wide.columns if c.startswith("before_")]
    rows = pd.concat(
        [pd.DataFrame({"name": wide["name"], "skill": s,
                       "before": wide[f"before_{s}"], "after": wide[f"after_{s}"]}) for s in skills],
        ignore_index=True,
    )
    rows["gain"] = rows["after"] - rows["before"]
    return rows


def averages(rows: pd.DataFrame):
    table = rows.groupby("skill", sort=False)[["before", "after", "gain"]].mean().round(2)
    return table.reset_index().to_dict(orient="records")


def pick(cohort: int, student: str | None) -> pd.DataFrame:
    rows = load(cohort)
    if student:
        rows = rows[rows["name"] == student]  # exact match only
        if rows.empty:
            raise HTTPException(404, "Student not found")
    return rows


@app.get("/api/cohorts")
def cohorts():
    return {"cohorts": cohort_ids()}


@app.get("/api/students")
def students(cohort: int = 1):
    return {"students": load(cohort)["name"].drop_duplicates().tolist()}


@app.get("/api/summary")
def summary(cohort: int = 1, student: str | None = None):
    rows = pick(cohort, student)
    skills = averages(rows)
    by_gain = sorted(skills, key=lambda s: s["gain"])
    return {
        "students": int(rows["name"].nunique()),
        "before": round(float(rows["before"].mean()), 2),
        "after": round(float(rows["after"].mean()), 2),
        "gain": round(float(rows["gain"].mean()), 2),
        "most_improved": by_gain[-1]["skill"],
        "least_improved": by_gain[0]["skill"],
        "skills": skills,
    }


@app.get("/api/comparison")
def comparison():
    return {"cohorts": [{"cohort": c, "skills": averages(load(c))} for c in cohort_ids()]}


@app.get("/api/support")
def support(
    cohort: int = 1,
    min_after: float = Query(2.5, ge=0, le=5),
    min_gain: float = Query(0.7, ge=0, le=5),
):
    """Students whose final average or improvement is below the threshold."""
    means = load(cohort).groupby("name")[["after", "gain"]].mean().round(2)
    flagged = means[(means["after"] < min_after) | (means["gain"] < min_gain)]
    return {"students": flagged.sort_values(["after", "gain"]).reset_index().to_dict(orient="records")}


@app.get("/api/report")
def report(cohort: int = 1, student: str | None = None):
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=["skill", "before", "after", "gain"])
    writer.writeheader()
    writer.writerows(averages(pick(cohort, student)))
    return Response(out.getvalue(), media_type="text/csv",
                    headers={"Content-Disposition": f'attachment; filename="cohort_{cohort}_report.csv"'})


app.mount("/", StaticFiles(directory=BASE / "static", html=True), name="static")
