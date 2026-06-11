import os
import pytest

from fastapi.testclient import TestClient
from tools.sevenp_api_server import app

@pytest.fixture(autouse=True)
def set_test_env(monkeypatch):
    monkeypatch.setenv("SEVENP_API_KEYS", "demo-key")
    monkeypatch.setenv("SEVENP_REQUIRE_AUTH", "true")
    monkeypatch.setenv("SEVENP_RATE_LIMIT_PER_MINUTE", "100")
    monkeypatch.setenv("SEVENP_PORT", "8001")
    monkeypatch.setenv("SEVENP_API_KEY_HEADER", "X-API-Key")

@pytest.fixture
def client():
    return TestClient(app)
