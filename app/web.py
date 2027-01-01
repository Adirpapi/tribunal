"""Runs trials for the web app: one at a time, with a daily limit, and keeps each trial's events for replay."""
from __future__ import annotations

import json
import threading
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path

from app.models import ModelClient
from app.protocol import render_budget, render_protocol, verdict_line, write_run
from app.trial import Panel, Prompt, TrialResult, run_trial


class TrialBusy(Exception):
    """A trial is already running."""


class DailyLimitReached(Exception):
    """The server has run its maximum number of trials today."""


@dataclass
class LiveTrial:
    id: str
    started_at: str
    events: list[dict] = field(default_factory=list)
    result: TrialResult | None = None
    done: threading.Event = field(default_factory=threading.Event)
    changed: threading.Condition = field(default_factory=threading.Condition)

    def add(self, kind: str, data: dict) -> None:
        with self.changed:
            self.events.append({"kind": kind, **data})
            self.changed.notify_all()

    def summary(self) -> dict:
        r = self.result
        return {
            "id": self.id,
            "started_at": self.started_at,
            "done": self.done.is_set(),
            "verdicts": {j.title: verdict_line(j) for j in r.judges} if r else {},
            "cost_usd": render_budget(r)["total"]["cost_usd"] if r else None,
        }


class TrialManager:
    def __init__(
        self,
        client_factory: Callable[[], ModelClient],
        charge_sheet: str,
        prompts: dict[str, Prompt],
        panel: Panel,
        out_dir: Path,
        max_per_day: int = 10,
    ):
        self._client_factory = client_factory
        self._charge_sheet, self._prompts, self._panel = charge_sheet, prompts, panel
        self._out_dir = out_dir
        self._max_per_day = max_per_day
        self._lock = threading.Lock()
        self._running: LiveTrial | None = None
        self._count_day: tuple[str, int] = ("", 0)
        self.trials: dict[str, LiveTrial] = {}

    def start(self) -> LiveTrial:
        with self._lock:
            if self._running and not self._running.done.is_set():
                raise TrialBusy
            today = datetime.now(UTC).strftime("%Y-%m-%d")
            day, count = self._count_day
            count = count if day == today else 0
            if count >= self._max_per_day:
                raise DailyLimitReached
            self._count_day = (today, count + 1)
            trial = LiveTrial(id="pending", started_at=datetime.now(UTC).isoformat(timespec="seconds"))
            self._running = trial
        ready = threading.Event()

        def work() -> None:
            def on_event(kind: str, data: dict) -> None:
                if kind == "done":
                    return  # sent below, after the files exist
                trial.add(kind, data)

            try:
                trial.add("trial_started", {"models": self._panel.models})
                ready.set()
                result = run_trial(self._client_factory(), self._charge_sheet, self._prompts, self._panel, on_event)
                trial.result = result
                write_run(result, self._out_dir)
                trial.add("done", {"run_id": result.run_id, "aborted": result.aborted, **trial.summary()})
            except Exception as exc:  # never leak details such as request headers
                trial.add("error", {"message": f"trial failed: {type(exc).__name__}"})
            finally:
                trial.done.set()
                with trial.changed:
                    trial.changed.notify_all()

        # The public id is fixed before the thread starts so the page can subscribe at once.
        trial.id = datetime.now(UTC).strftime("%Y%m%d-%H%M%S-") + f"{len(self.trials) + 1:03d}"
        self.trials[trial.id] = trial
        threading.Thread(target=work, daemon=True).start()
        ready.wait(timeout=5)
        return trial

    def files(self, trial: LiveTrial) -> tuple[str, str] | None:
        if not trial.result:
            return None
        return render_protocol(trial.result), json.dumps(render_budget(trial.result), indent=2)
