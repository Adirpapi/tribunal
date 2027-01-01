"""Web app tests (R7, R9) with a fake model client: no network, no key."""
import json
import time

import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from app.models import FakeClient


class SlowClient(FakeClient):
    def complete(self, *args, **kwargs):
        time.sleep(0.05)
        return super().complete(*args, **kwargs)


@pytest.fixture
def make(tmp_path):
    def _make(client_cls=FakeClient, passcode="open-sesame", max_per_day=10):
        return TestClient(create_app(client_cls, passcode=passcode, max_per_day=max_per_day, out_dir=tmp_path))
    return _make


def _events(client, trial_id):
    with client.stream("GET", f"/api/trials/{trial_id}/events") as r:
        return [json.loads(line[6:]) for line in r.iter_lines() if line.startswith("data: ")]


def test_page_and_panel_load(make):
    c = make()
    assert "The Tribunal" in c.get("/").text
    panel = c.get("/api/panel").json()
    assert [a["role"] for a in panel["agents"]][-3:] == ["judge-1", "judge-2", "judge-3"]
    assert c.get("/healthz").json() == {"ok": True}


def test_r9_passcode_required(make):
    c = make()
    assert c.post("/api/trials", json={}).status_code == 403
    assert c.post("/api/trials", json={"passcode": "wrong"}).status_code == 403
    assert c.post("/api/trials", content=b"not json").status_code == 403


def test_r9_no_passcode_configured_means_no_trials(make):
    c = make(passcode="")
    assert c.post("/api/trials", json={"passcode": ""}).status_code == 403


def test_r7_full_trial_streams_events_and_serves_both_files(make):
    c = make()
    r = c.post("/api/trials", json={"passcode": "open-sesame"})
    assert r.status_code == 201
    trial_id = r.json()["id"]
    events = _events(c, trial_id)
    kinds = [e["kind"] for e in events]
    assert kinds[0] == "trial_started" and kinds[-1] == "done"
    assert kinds.count("finished") == 7
    finished = [e["role"] for e in events if e["kind"] == "finished"]
    assert set(finished[:4]) == {"prosecution-1", "prosecution-2", "defense-1", "defense-2"}
    assert len(events[-1]["verdicts"]) == 3
    protocol = c.get(f"/api/trials/{trial_id}/protocol.md")
    assert protocol.status_code == 200 and protocol.text.startswith("# Protocol")
    assert json.loads(c.get(f"/api/trials/{trial_id}/budget.json").text)["case"] == "TRB-JS-001"
    # replay: a late subscriber gets the same events
    assert [e["kind"] for e in _events(c, trial_id)] == kinds


def test_r9_one_trial_at_a_time(make):
    c = make(SlowClient)
    first = c.post("/api/trials", json={"passcode": "open-sesame"})
    assert first.status_code == 201
    assert c.post("/api/trials", json={"passcode": "open-sesame"}).status_code == 409
    _events(c, first.json()["id"])  # wait for it to finish
    assert c.post("/api/trials", json={"passcode": "open-sesame"}).status_code == 201


def test_r9_daily_limit(make):
    c = make(max_per_day=1)
    first = c.post("/api/trials", json={"passcode": "open-sesame"}).json()["id"]
    _events(c, first)
    assert c.post("/api/trials", json={"passcode": "open-sesame"}).status_code == 429


def test_r9_key_never_reaches_the_client(make, monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "sk-or-test-secret")
    c = make()
    trial_id = c.post("/api/trials", json={"passcode": "open-sesame"}).json()["id"]
    streamed = json.dumps(_events(c, trial_id))
    bodies = [streamed, c.get("/api/panel").text, c.get("/api/trials").text,
              c.get(f"/api/trials/{trial_id}/protocol.md").text, c.get(f"/api/trials/{trial_id}/budget.json").text]
    assert all("sk-or-test-secret" not in b for b in bodies)


def test_unknown_trial_is_404(make):
    c = make()
    assert c.get("/api/trials/nope/protocol.md").status_code == 404


def test_page_never_inserts_agent_text_as_html():
    from pathlib import Path
    page = (Path(__file__).parent.parent / "app" / "static" / "index.html").read_text(encoding="utf-8")
    assert "innerHTML" not in page and "insertAdjacentHTML" not in page
    assert "c.out.textContent = ev.text" in page
