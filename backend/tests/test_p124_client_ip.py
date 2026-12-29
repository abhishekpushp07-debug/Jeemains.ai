# P124 security check (root): X-Real-IP names the network ONLY in the preview's test mode (not production AND DEV_ROUTES=1).
# In production a spoofed X-Real-IP on a local call never changes the caps' key (reset_ip / create_ip / pin...).
import asyncio
import os
import uuid

import pytest
from dotenv import load_dotenv
from pymongo import MongoClient
from starlette.requests import Request

load_dotenv("/app/backend/.env")
DB = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"].strip('"')]


def req(headers: dict, host: str = "127.0.0.1") -> Request:
    return Request({"type": "http", "method": "POST", "path": "/api/account/forgot-pin", "client": (host, 50000), "server": ("127.0.0.1", 8001),
                    "headers": [(k.lower().encode(), v.encode()) for k, v in headers.items()], "query_string": b""})


@pytest.fixture
def production(monkeypatch):
    monkeypatch.setenv("COLLEGES_MODE", "production")
    monkeypatch.setenv("DEV_ROUTES", "1")  # even a stray test flag opens nothing in production
    yield


def test_production_ignores_spoofed_x_real_ip(production):
    from features.accounts.router import client_ip
    assert client_ip(req({"X-Real-IP": "10.66.6.6"})) == "127.0.0.1"  # local call: the socket address, as before P117
    assert client_ip(req({"X-Real-IP": "10.66.6.6", "X-Forwarded-For": "1.2.3.4"})) == "1.2.3.4"  # one hop: that hop
    assert client_ip(req({"X-Real-IP": "10.66.6.6", "X-Forwarded-For": "5.6.7.8, 34.1.1.1"})) == "5.6.7.8"  # through the LB


def test_preview_without_flag_ignores_it(monkeypatch):
    from features.accounts.router import client_ip
    monkeypatch.setenv("COLLEGES_MODE", "preview")
    monkeypatch.delenv("DEV_ROUTES", raising=False)
    assert client_ip(req({"X-Real-IP": "10.66.6.6"})) == "127.0.0.1"


def test_preview_test_mode_honours_it_off_the_public_path(monkeypatch):
    from features.accounts.router import client_ip
    monkeypatch.setenv("COLLEGES_MODE", "preview")
    monkeypatch.setenv("DEV_ROUTES", "1")
    assert client_ip(req({"X-Real-IP": "10.66.6.6"})) == "10.66.6.6"
    assert client_ip(req({"X-Real-IP": "10.66.6.6", "X-Forwarded-For": "5.6.7.8, 34.1.1.1"})) == "5.6.7.8"  # never through the edge


def test_production_reset_cap_key_not_changed_by_spoof(production):
    """the real forgot-pin handler in production mode: the reset cap is booked on the socket address, never on the spoofed one"""
    from features.accounts.router import ForgotIn, forgot_pin
    spoof, host, phone = f"10.66.{uuid.uuid4().int % 250}.9", f"127.66.{uuid.uuid4().int % 250}.1", "69" + str(uuid.uuid4().int)[:8]
    try:
        r = asyncio.run(forgot_pin(ForgotIn(phone=phone, pin="1593", pin2="1593"), req({"X-Real-IP": spoof}, host)))
        assert getattr(r, "status_code", 200) == 200
        assert DB.auth_limits.find_one({"key": f"reset_ip:{spoof}"}) is None
        assert DB.auth_limits.find_one({"key": f"reset_ip:{host}"})["count"] == 1
    finally:
        DB.auth_limits.delete_many({"key": {"$in": [f"reset_ip:{spoof}", f"reset_ip:{host}", f"reset:{phone}"]}})
