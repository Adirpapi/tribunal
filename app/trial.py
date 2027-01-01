"""Runs a trial: 4 advocates argue, then 3 judges decide independently."""
from __future__ import annotations

import re
import threading
import uuid
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path

import yaml

from app.models import Completion, ModelClient

ROOT = Path(__file__).resolve().parent.parent
ADVOCATES = ["prosecution-1", "prosecution-2", "defense-1", "defense-2"]
JUDGES = ["judge-1", "judge-2", "judge-3"]
ROLES = ADVOCATES + JUDGES
CASE_ID = "TRB-JS-001"
ALLOWED_VERDICTS = ("JUSTIFIED", "NOT JUSTIFIED")
ADVOCATE_PARTS = ("Position", "Argument", "Strongest point against you", "Doubt", "Closing")
JUDGE_PARTS = ("Verdict", "Main principle", "Reasons", "Strongest objection", "Doubt")
PROFILE_QUESTIONS = 5  # each judge profile in case/profiles.md lists 5 questions


@dataclass
class Prompt:
    role: str
    title: str
    version: str
    body: str


@dataclass
class Panel:
    models: dict[str, str]
    max_tokens_per_agent: int
    max_cost_usd_per_run: float
    reasoning_max_tokens: int | None = None


@dataclass
class AgentResult:
    role: str
    title: str
    prompt_version: str
    completion: Completion | None
    skipped_reason: str | None = None
    failed: bool = False


@dataclass
class TrialResult:
    run_id: str
    started_at: str
    charge_sheet: str
    advocates: list[AgentResult] = field(default_factory=list)
    judges: list[AgentResult] = field(default_factory=list)
    aborted: str | None = None

    @property
    def all_agents(self) -> list[AgentResult]:
        return self.advocates + self.judges


def load_prompts(folder: Path = ROOT / "prompts") -> dict[str, Prompt]:
    prompts = {}
    for path in sorted(folder.glob("0*.md")):
        text = path.read_text(encoding="utf-8")
        _, front, body = text.split("---", 2)
        meta = yaml.safe_load(front)
        role = re.sub(r"^\d+-", "", path.stem)
        body = re.sub(r"<!--.*?-->", "", body, flags=re.DOTALL).strip()
        prompts[role] = Prompt(role=role, title=meta["role"], version=str(meta["version"]), body=body)
    missing = set(ROLES) - set(prompts)
    if missing:
        raise ValueError(f"missing prompts for roles: {sorted(missing)}")
    return prompts


def load_panel(path: Path = ROOT / "config" / "panel.yaml") -> Panel:
    cfg = yaml.safe_load(path.read_text(encoding="utf-8"))
    default = cfg["default_model"]
    roles = cfg.get("roles", {})
    models = {r: (default if roles.get(r, "default") == "default" else roles[r]) for r in ROLES}
    limits = cfg.get("limits", {})
    reasoning = limits.get("reasoning_max_tokens")
    return Panel(
        models,
        int(limits.get("max_tokens_per_agent", 1500)),
        float(limits.get("max_cost_usd_per_run", 0.5)),
        int(reasoning) if reasoning else None,
    )


def load_charge_sheet(path: Path = ROOT / "case" / "charge-sheet.md") -> str:
    """The charge sheet proper (asset 01). The pack's usage notes before it are for the operator, not the agents."""
    text = path.read_text(encoding="utf-8")
    marker = "## Asset 01"
    return (text[text.index(marker):] if marker in text else text).strip()


def load_verdict_format(path: Path = ROOT / "case" / "charge-sheet.md") -> str:
    text = path.read_text(encoding="utf-8")
    start = text.index("### Required judge output")
    return text[start:text.index("---", start)].strip()


def judge_input(charge_sheet: str, advocates: list[AgentResult], verdict_format: str) -> str:
    parts = [f"# Charge sheet ({CASE_ID})\n\n{charge_sheet}", "# Arguments of the four advocates"]
    for a in advocates:
        text = a.completion.text if a.completion else f"(no argument: {a.skipped_reason})"
        parts.append(f"## {a.title}\n\n{text}")
    parts.append(f"# Verdict format\n\n{verdict_format}")
    return "\n\n".join(parts)


Event = Callable[[str, dict], None]


class _Budget:
    def __init__(self, limit: float):
        self.limit, self.spent, self.lock = limit, 0.0, threading.Lock()

    def can_spend(self) -> bool:
        with self.lock:
            return self.spent < self.limit

    def add(self, cost: float) -> None:
        with self.lock:
            self.spent += cost


def _describe(exc: Exception) -> str:
    """Error type and HTTP status only: never the request, headers or key."""
    status = getattr(getattr(exc, "response", None), "status_code", None)
    return f"{type(exc).__name__}" + (f" (HTTP {status})" if status else "")


def run_trial(
    client: ModelClient,
    charge_sheet: str,
    prompts: dict[str, Prompt],
    panel: Panel,
    on_event: Event | None = None,
    verdict_format: str | None = None,
) -> TrialResult:
    emit = on_event or (lambda kind, data: None)
    result = TrialResult(
        run_id=datetime.now(UTC).strftime("%Y%m%d-%H%M%S-") + uuid.uuid4().hex[:6],
        started_at=datetime.now(UTC).isoformat(timespec="seconds"),
        charge_sheet=charge_sheet,
    )
    budget = _Budget(panel.max_cost_usd_per_run)

    def call(role: str, user: str) -> AgentResult:
        p = prompts[role]
        if not budget.can_spend():
            emit("skipped", {"role": role})
            return AgentResult(role, p.title, p.version, None, "cost limit reached")
        emit("started", {"role": role, "model": panel.models[role]})
        try:
            c = client.complete(
                panel.models[role], p.body, user, panel.max_tokens_per_agent, panel.reasoning_max_tokens
            )
        except Exception as exc:  # one failed call must not end the trial (R8a)
            reason = f"model call failed: {_describe(exc)}"
            emit("failed", {"role": role, "reason": reason})
            return AgentResult(role, p.title, p.version, None, reason, failed=True)
        budget.add(c.cost_usd)
        if not c.text.strip():  # tokens were spent but nothing came back (R8a)
            reason = f"empty answer (finish reason: {c.finish_reason or 'unknown'})"
            emit("failed", {"role": role, "reason": reason})
            return AgentResult(role, p.title, p.version, c, reason, failed=True)
        emit("finished", {"role": role, "text": c.text, "cost_usd": c.cost_usd})
        return AgentResult(role, p.title, p.version, c)

    advocate_input = f"# Charge sheet ({CASE_ID})\n\n{charge_sheet}"
    with ThreadPoolExecutor(max_workers=4) as pool:
        result.advocates = list(pool.map(lambda r: call(r, advocate_input), ADVOCATES))

    # Every judge gets the same input: the charge sheet and the 4 arguments, never another verdict.
    j_input = judge_input(charge_sheet, result.advocates, verdict_format or load_verdict_format())
    with ThreadPoolExecutor(max_workers=3) as pool:
        result.judges = list(pool.map(lambda r: call(r, j_input), JUDGES))

    if any(a.skipped_reason and not a.failed for a in result.all_agents):
        result.aborted = f"Run stopped at the cost limit of ${panel.max_cost_usd_per_run:.2f}"
    emit("done", {"run_id": result.run_id, "aborted": result.aborted})
    return result
