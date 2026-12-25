from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_only_existing_cohorts_are_listed():
    assert client.get("/api/cohorts").json()["cohorts"] == [1, 2]


def test_summary_gain_matches_averages():
    data = client.get("/api/summary?cohort=1").json()
    assert data["students"] == 30
    assert abs(data["after"] - data["before"] - data["gain"]) <= 0.02


def test_student_match_is_exact():
    assert client.get("/api/summary?cohort=1&student=Student 1-0").status_code == 404
    assert client.get("/api/summary?cohort=1&student=Student 1-01").json()["students"] == 1


def test_unknown_cohort():
    assert client.get("/api/summary?cohort=9").status_code == 404


def test_report_is_csv():
    response = client.get("/api/report?cohort=2")
    assert response.text.startswith("skill,before,after,gain")
