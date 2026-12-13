"""Runs the real graph with a fake model: no API key spend, no network."""
import os

os.environ["LANGSMITH_TRACING"] = "false"
os.environ["OPENROUTER_API_KEY"] = "test-key"
os.environ["QUALITY_THRESHOLD"] = "6"
os.environ["MAX_IMPROVEMENTS"] = "3"

from types import SimpleNamespace

from fastapi.testclient import TestClient

from app.agent import nodes
from app.main import app

client = TestClient(app)


class FakeLLM:
    def invoke(self, _prompt):
        return SimpleNamespace(content="fake text")


def post(monkeypatch, score):
    monkeypatch.setattr(nodes, "get_llm", lambda: FakeLLM())
    monkeypatch.setattr(nodes.random, "randint", lambda a, b: score)
    return client.post("/api/v1/descriptions", json={"product_name": "Smart Water Bottle"})


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_good_score_skips_loop(monkeypatch):
    response = post(monkeypatch, 7)
    assert response.status_code == 200
    assert response.json()["improvement_count"] == 0


def test_low_score_stops_at_cap(monkeypatch):
    response = post(monkeypatch, 3)
    assert response.status_code == 200
    assert response.json()["improvement_count"] == 3


def test_blank_name_rejected():
    assert client.post("/api/v1/descriptions", json={"product_name": "  "}).status_code == 422
