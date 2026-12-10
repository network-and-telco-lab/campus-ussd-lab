import os
os.environ["DATABASE_PATH"] = "/tmp/campus-ussd-test.sqlite3"
from pathlib import Path
Path(os.environ["DATABASE_PATH"]).unlink(missing_ok=True)
from fastapi.testclient import TestClient
from app.main import app
from app.db import connect
import pytest

client = TestClient(app)

@pytest.fixture(autouse=True)
def clean_operational_data():
    with connect() as con:
        con.execute("DELETE FROM registrations")
        con.execute("DELETE FROM requests")
        con.execute("DELETE FROM sessions")

def post(sid, phone, text=""):
    return client.post("/ussd", data={"sessionId": sid, "serviceCode": "*000#", "phoneNumber": phone, "text": text})

def test_health_and_home():
    assert client.get("/health").json()["status"] == "ok"
    assert post("home", "+237690000001").text.startswith("CON")

def test_invalid_choice_recovers():
    assert "Choix invalide" in post("invalid", "+237690000001", "9").text

def test_invalid_cumulative_choice_recovers_on_next_main_choice():
    assert "Choix invalide" in post("invalid-cumulative", "+237690000001", "99").text
    assert "Filière" in post("invalid-cumulative", "+237690000001", "99*1").text

def test_schedule_and_back_home():
    assert "Journée" in post("schedule", "+237690000001", "1*1*1").text
    assert "Campus USSD Lab" in post("schedule", "+237690000001", "1*1*1*0*00").text

def test_registration_is_idempotent_for_repeated_callback():
    first = post("reg", "+237690000001", "3*1*1")
    second = post("reg", "+237690000001", "3*1*1")
    assert first.text == second.text and "AT-" in first.text

def test_request_owner_isolation_and_followup():
    created = post("request", "+237690000002", "4*1*1").text
    ref = created.split("Réf: ", 1)[1].strip()
    assert "REÇUE" in post("follow", "+237690000002", "5*" + ref).text
    assert "introuvable" in post("other", "+237690000003", "5*" + ref).text

def test_capacity_is_enforced():
    assert "confirmée" in post("c1", "+237690000010", "3*1*1").text
    assert "confirmée" in post("c2", "+237690000011", "3*1*1").text
    assert "complet" in post("c3", "+237690000012", "3*1*1").text

def test_missing_fields_rejected():
    r = client.post("/ussd", data={"sessionId": "x", "serviceCode": "*0#"})
    assert r.status_code == 422

