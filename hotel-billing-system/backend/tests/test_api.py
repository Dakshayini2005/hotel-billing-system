import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from main import create_app
from services.billing_service import process_csv

SAMPLE = Path(__file__).resolve().parents[2] / "sample_stays.csv"


@pytest.fixture
def client(tmp_path):
    """A fresh temporary SQLite database for every test."""
    with TestClient(create_app(tmp_path / "test.db")) as test_client:
        yield test_client


def upload(client, data=None, name="sample_stays.csv"):
    data = SAMPLE.read_bytes() if data is None else data
    return client.post("/api/upload", files={"file": (name, data, "text/csv")})


def test_health(client):
    assert client.get("/api/health").json() == {"status": "ok"}


def test_upload(client):
    body = upload(client).json()
    assert body["valid_count"] == 7
    assert body["rejected_count"] == 8


def test_bill_retrieval_search_and_filter(client):
    upload(client)
    assert len(client.get("/api/bills").json()) == 7
    assert len(client.get("/api/bills", params={"property": " mlr "}).json()) == 3
    assert [b["booking_id"] for b in client.get("/api/bills", params={"search": "kr004"}).json()] == ["KR004"]
    assert client.get("/api/bills", params={"search": "%"}).json() == []
    assert client.get("/api/bills/KR001").json()["total_paise"] == 903_000
    assert client.get("/api/bills/NOPE").status_code == 404


def test_property_summary(client):
    upload(client)
    summary = client.get("/api/summary").json()
    assert [p["property"] for p in summary["properties"]] == ["BLR", "GOA", "MLR"]
    totals = summary["totals"]
    assert totals["bookings"] == 7
    assert totals["total_paise"] == sum(p["total_paise"] for p in summary["properties"])
    assert totals["total_paise"] == (
        totals["taxable_paise"] + totals["gst_paise"] + totals["round_off_paise"])


def test_second_upload_never_overwrites(client):
    upload(client)
    original = client.get("/api/bills").json()
    changed = SAMPLE.read_bytes().replace(b"450000,10", b"999900,0")
    assert upload(client, changed).json()["valid_count"] == 0
    assert client.get("/api/bills").json() == original


def test_records_survive_a_restart(tmp_path):
    database = tmp_path / "keep.db"
    with TestClient(create_app(database)) as first:
        upload(first)
    with TestClient(create_app(database)) as second:
        assert len(second.get("/api/bills").json()) == 7
        assert len(second.get("/api/rejects").json()) == 8


def test_downloads(client):
    upload(client)
    bills = client.get("/api/download/bills")
    assert "bills.json" in bills.headers["content-disposition"]
    assert json.loads(bills.text) == process_csv(SAMPLE.read_bytes())[0]  # same as the CLI
    rejects = client.get("/api/download/rejects").text.splitlines()
    assert rejects[0] == "line_number,booking_id,reason,source_file"
    assert len(rejects) == 9


@pytest.mark.parametrize("data, name", [
    (b"", "empty.csv"), (b"a,b\n1,2", "columns.csv"), (b"x", "notes.txt"),
])
def test_bad_files(client, data, name):
    response = upload(client, data, name)
    assert response.status_code == 400
    assert isinstance(response.json()["detail"], str)


def test_missing_file(client):
    response = client.post("/api/upload")
    assert response.status_code == 422
    assert "file" in response.json()["detail"]


def test_single_bill_is_calculated_but_not_saved(client):
    stay = {"booking_id": "X1", "property": "mlr", "check_in": "2026-01-01",
            "check_out": "2026-01-02", "rate_paise": 750_100}
    assert client.post("/api/bill", json=stay).json()["total_paise"] == 885_100
    assert client.get("/api/bills").json() == []
    assert client.post("/api/bill", json={**stay, "rate_paise": 10.5}).status_code == 422
    assert client.post("/api/bill", json={**stay, "check_out": "2026-01-01"}).status_code == 422


def test_database_error_is_reported(client, monkeypatch):
    from sqlalchemy.exc import OperationalError
    from repositories import billing_repository

    def broken(*args, **kwargs):
        raise OperationalError("select", {}, Exception("disk error"))

    monkeypatch.setattr(billing_repository, "list_bills", broken)
    response = client.get("/api/bills")
    assert response.status_code == 500
    assert "Database error" in response.json()["detail"]
