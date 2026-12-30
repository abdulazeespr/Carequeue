"""Voice passes. Signing one needs no network, so nothing here calls LiveKit."""

import datetime as dt

import jwt
import pytest

from app.infrastructure import usage
from app.infrastructure.config import Settings, settings
from app.voice import AGENT_NAME
from tests.test_auth import ADMIN, PATIENT, make_admin

SECRET = "voice-secret-voice-secret-voice-secret"


@pytest.fixture(autouse=True)
def livekit(monkeypatch):
    monkeypatch.setattr(settings, "livekit_url", "wss://voice.example")
    monkeypatch.setattr(settings, "livekit_api_key", "voice-key")
    monkeypatch.setattr(settings, "livekit_api_secret", SECRET)


def get_pass(client) -> dict:
    response = client.post("/voice/token")
    assert response.status_code == 200, response.text
    assert SECRET not in response.text
    assert response.json()["url"] == "wss://voice.example"
    return jwt.decode(response.json()["token"], SECRET, algorithms=["HS256"])


def test_a_patient_gets_a_pass_for_their_own_id(client):
    user = client.post("/auth/login", json=PATIENT).json()
    # An id sent by the browser is ignored.
    client.post("/voice/token", json={"user_id": 999})
    claims = get_pass(client)
    assert claims["sub"] == f"patient-{user['id']}"
    assert PATIENT["phone"] not in str(claims) and PATIENT["name"] not in str(claims)


def test_a_pass_opens_one_private_room_for_a_short_time(client):
    client.post("/auth/login", json=PATIENT)
    first, second = get_pass(client), get_pass(client)
    assert first["video"]["room"] != second["video"]["room"]
    assert first["video"]["canPublishSources"] == ["microphone"]  # no camera or screen
    assert not first["video"].get("roomAdmin") and not first["video"].get("roomCreate")
    assert first["exp"] - first["nbf"] <= 120
    assert [a["agentName"] for a in first["roomConfig"]["agents"]] == [AGENT_NAME]


def test_signed_out_users_and_admins_get_no_pass(client):
    assert client.post("/voice/token").status_code == 401
    make_admin()
    client.post("/auth/admin/login", json=ADMIN)
    assert client.post("/voice/token").status_code == 403


def test_calls_per_minute_are_limited(client, monkeypatch):
    monkeypatch.setattr(settings, "voice_calls_per_minute", 1)
    client.post("/auth/login", json=PATIENT)
    get_pass(client)
    refused = client.post("/voice/token")
    assert refused.status_code == 429 and "wait a minute" in refused.json()["detail"]


def test_calls_per_day_are_limited(client, monkeypatch):
    monkeypatch.setattr(settings, "voice_calls_per_day", 2)
    clock = [usage.utc_now()]
    monkeypatch.setattr(usage, "utc_now", lambda: clock[0])
    client.post("/auth/login", json=PATIENT)
    get_pass(client)
    clock[0] += dt.timedelta(hours=1)
    get_pass(client)
    refused = client.post("/voice/token")
    assert refused.status_code == 429 and "for today" in refused.json()["detail"]
    clock[0] += dt.timedelta(hours=23, seconds=1)  # the first call is now a day old
    get_pass(client)


def test_a_startup_error_does_not_show_secrets():
    with pytest.raises(ValueError) as error:
        Settings(jwt_secret="short-secret-value")
    assert "short-secret-value" not in str(error.value)


def test_without_livekit_keys_voice_says_it_is_not_set_up(client, monkeypatch):
    monkeypatch.setattr(settings, "livekit_api_secret", "")
    client.post("/auth/login", json=PATIENT)
    refused = client.post("/voice/token")
    assert refused.status_code == 503 and "not set up" in refused.json()["detail"]
