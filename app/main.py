"""The Tribunal web app: python -m uvicorn app.main:app"""
from __future__ import annotations

import hmac
import json
import os
import time
from collections.abc import Callable, Iterator
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse, PlainTextResponse, StreamingResponse

from app.models import ModelClient, OpenRouterClient
from app.trial import ROOT, load_charge_sheet, load_panel, load_prompts
from app.web import DailyLimitReached, TrialBusy, TrialManager

STATIC = Path(__file__).parent / "static"
EXAMPLES = ROOT / "docs" / "examples"


def create_app(
    client_factory: Callable[[], ModelClient] = OpenRouterClient,
    passcode: str | None = None,
    max_per_day: int | None = None,
    out_dir: Path | None = None,
) -> FastAPI:
    passcode = passcode if passcode is not None else os.environ.get("TRIAL_PASSCODE", "")
    max_per_day = max_per_day if max_per_day is not None else int(os.environ.get("MAX_TRIALS_PER_DAY", "10"))
    panel = load_panel()
    prompts = load_prompts()
    manager = TrialManager(
        client_factory, load_charge_sheet(), prompts, panel, out_dir or ROOT / "runs", max_per_day
    )
    app = FastAPI(title="The Tribunal", docs_url=None, redoc_url=None)

    @app.get("/")
    def index() -> FileResponse:
        return FileResponse(STATIC / "index.html")

    @app.get("/healthz")
    def healthz() -> dict:
        return {"ok": True}

    @app.get("/api/panel")
    def api_panel() -> dict:
        return {
            "case": "TRB-JS-001",
            "agents": [
                {
                    "role": role,
                    "title": prompts[role].title,
                    "model": panel.models[role],
                    "prompt": prompts[role].version,
                }
                for role in panel.models
            ],
            "max_cost_usd_per_run": panel.max_cost_usd_per_run,
            "passcode_required": True,
        }

    @app.get("/api/reference")
    def api_reference() -> dict:
        """The latest saved example run, shown before any live trial has run on this server."""
        runs = sorted(p for p in EXAMPLES.glob("*/") if (p / "protocol.md").exists())
        if not runs:
            raise HTTPException(404, "no reference run")
        latest = runs[-1]
        return {"name": latest.name, "protocol": (latest / "protocol.md").read_text(encoding="utf-8")}

    @app.get("/api/trials")
    def list_trials() -> list[dict]:
        return [t.summary() for t in reversed(list(manager.trials.values()))]

    @app.post("/api/trials")
    async def start_trial(request: Request) -> JSONResponse:
        try:
            body = await request.json()
        except (json.JSONDecodeError, ValueError):
            body = {}
        given = str(body.get("passcode", "")) if isinstance(body, dict) else ""
        if not passcode or not hmac.compare_digest(given.encode(), passcode.encode()):
            raise HTTPException(403, "wrong or missing passcode")
        try:
            trial = manager.start()
        except TrialBusy:
            raise HTTPException(409, "a trial is already running; watch it or try again when it ends") from None
        except DailyLimitReached:
            raise HTTPException(429, "the daily limit of live trials has been reached; try again tomorrow") from None
        return JSONResponse({"id": trial.id}, status_code=201)

    def get_trial(trial_id: str):
        trial = manager.trials.get(trial_id)
        if not trial:
            raise HTTPException(404, "no such trial")
        return trial

    @app.get("/api/trials/{trial_id}/events")
    def events(trial_id: str) -> StreamingResponse:
        trial = get_trial(trial_id)

        def stream() -> Iterator[str]:
            sent = 0
            last_beat = time.monotonic()
            while True:
                with trial.changed:
                    if sent >= len(trial.events) and not trial.done.is_set():
                        trial.changed.wait(timeout=15)
                    new = trial.events[sent:]
                for event in new:
                    sent += 1
                    yield f"data: {json.dumps(event)}\n\n"
                if trial.done.is_set() and sent >= len(trial.events):
                    return
                if not new and time.monotonic() - last_beat > 14:
                    last_beat = time.monotonic()
                    yield ": keep-alive\n\n"

        return StreamingResponse(stream(), media_type="text/event-stream", headers={"Cache-Control": "no-store"})

    @app.get("/api/trials/{trial_id}/protocol.md")
    def protocol(trial_id: str) -> PlainTextResponse:
        files = manager.files(get_trial(trial_id))
        if not files:
            raise HTTPException(404, "trial not finished")
        return PlainTextResponse(files[0], media_type="text/markdown; charset=utf-8",
                                 headers={"Content-Disposition": f'attachment; filename="protocol-{trial_id}.md"'})

    @app.get("/api/trials/{trial_id}/budget.json")
    def budget(trial_id: str) -> PlainTextResponse:
        files = manager.files(get_trial(trial_id))
        if not files:
            raise HTTPException(404, "trial not finished")
        return PlainTextResponse(files[1], media_type="application/json",
                                 headers={"Content-Disposition": f'attachment; filename="budget-{trial_id}.json"'})

    app.state.manager = manager
    return app


def _default_app() -> FastAPI:
    # Without a key the page still loads and shows the reference run; starting a trial reports the failure per agent.
    def client_factory() -> ModelClient:
        return OpenRouterClient()

    return create_app(client_factory)


app = _default_app()
