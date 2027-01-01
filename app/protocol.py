"""Renders the 2 output files of a run: protocol.md and budget.json."""
from __future__ import annotations

import json
import re
from pathlib import Path

from app.trial import (
    ADVOCATE_PARTS,
    ALLOWED_VERDICTS,
    CASE_ID,
    JUDGE_PARTS,
    PROFILE_QUESTIONS,
    AgentResult,
    TrialResult,
)


def _label_value(text: str, label: str) -> str | None:
    """Value after a `**Label:**` / `Label:` line start, or None if the label is missing."""
    pattern = rf"^[\s>*#-]*\**{re.escape(label)}\**\s*:\s*\**\s*(.*)$"
    m = re.search(pattern, text, re.IGNORECASE | re.MULTILINE)
    return m.group(1).strip().strip("*").strip() if m else None


def verdict_line(judge: AgentResult) -> str:
    """The verdict exactly as allowed (R4a). Anything else is reported as invalid, never guessed."""
    if judge.failed or not judge.completion:
        return f"— ({judge.skipped_reason})"
    raw = _label_value(judge.completion.text, "Verdict")
    if raw is None:
        return "INVALID (no verdict line)"
    value = raw.rstrip(".").strip().upper()
    return value if value in ALLOWED_VERDICTS else f"INVALID ({raw[:40]})"


def principle_line(judge: AgentResult) -> str:
    if judge.failed or not judge.completion:
        return "—"
    value = _label_value(judge.completion.text, "Main principle")
    return value[:120] if value else "(missing)"


def questions_answered(judge: AgentResult) -> int:
    """How many distinct profile questions (Q1, Q2, ...) the judge marked in its answer (R4c)."""
    if not judge.completion:
        return 0
    found = {int(n) for n in re.findall(r"\bQ([0-9]+)\b", judge.completion.text)}
    return len(found & set(range(1, PROFILE_QUESTIONS + 1)))


def missing_parts(agent: AgentResult, is_judge: bool) -> list[str]:
    """Required output parts (R4b) that the agent's text does not contain."""
    if agent.failed or not agent.completion:
        return []
    parts = JUDGE_PARTS if is_judge else ADVOCATE_PARTS
    return [p for p in parts if _label_value(agent.completion.text, p) is None]


def _cell(s: str) -> str:
    return s.replace("|", "\\|")


def _body(agent: AgentResult) -> str:
    if agent.failed:
        return f"_Failed: {agent.skipped_reason}._"
    return agent.completion.text if agent.completion else f"_Did not run: {agent.skipped_reason}._"


def render_protocol(result: TrialResult) -> str:
    lines = [
        f"# Protocol of the Tribunal — case {CASE_ID}",
        "",
        f"- Run: `{result.run_id}`",
        f"- Started: {result.started_at}",
    ]
    if result.aborted:
        lines.append(f"- **{result.aborted}.** Agents that did not run are marked below.")
    lines += ["", "## Panel", "", "| Role | Model | Prompt version |", "|---|---|---|"]
    for a in result.all_agents:
        model = a.completion.model if a.completion else "—"
        lines.append(f"| {a.title} | {model} | {a.prompt_version} |")

    lines += ["", "## The 3 verdicts, side by side", "",
              "Each judge decided alone. The verdicts are reported separately and are not combined.", "",
              "| | " + " | ".join(j.title for j in result.judges) + " |",
              "|---|" + "---|" * len(result.judges),
              "| Verdict | " + " | ".join(_cell(verdict_line(j)) for j in result.judges) + " |",
              "| Principle | " + " | ".join(_cell(principle_line(j)) for j in result.judges) + " |"]

    lines += ["", "## Arguments of the advocates", ""]
    for a in result.advocates:
        lines += [f"### {a.title}", "", _body(a), ""]

    lines += ["## Reasoned verdicts", ""]
    for j in result.judges:
        lines += [f"### {j.title}", "", _body(j), ""]

    lines += ["## Format check", "", "Required parts from the asset pack that an agent's output is missing.", ""]
    for a in result.all_agents:
        missing = missing_parts(a, a in result.judges)
        if a.failed or not a.completion:
            status = a.skipped_reason or "did not run"
        else:
            status = "all parts present" if not missing else "missing: " + ", ".join(missing)
        if a.completion and not a.failed and a.completion.finish_reason == "length":
            status += "; TRUNCATED at the token limit"
        if a in result.judges and a.completion and not a.failed:
            status += f"; profile questions answered: {questions_answered(a)}/{PROFILE_QUESTIONS}"
        lines.append(f"- {a.title}: {status}")
    return "\n".join(lines).rstrip() + "\n"


def render_budget(result: TrialResult) -> dict:
    agents = []
    for a in result.all_agents:
        c = a.completion
        agents.append({
            "role": a.role,
            "model": c.model if c else None,
            "input_tokens": c.input_tokens if c else 0,
            "output_tokens": c.output_tokens if c else 0,
            "cost_usd": round(c.cost_usd, 6) if c else 0.0,
            "ran": c is not None and not a.failed,
            "error": a.skipped_reason if a.failed else None,
        })
    return {
        "case": CASE_ID,
        "run_id": result.run_id,
        "aborted": result.aborted,
        "agents": agents,
        "total": {
            "input_tokens": sum(a["input_tokens"] for a in agents),
            "output_tokens": sum(a["output_tokens"] for a in agents),
            "cost_usd": round(sum(a["cost_usd"] for a in agents), 6),
        },
    }


def write_run(result: TrialResult, out_dir: Path) -> Path:
    folder = out_dir / result.run_id
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "protocol.md").write_text(render_protocol(result), encoding="utf-8")
    (folder / "budget.json").write_text(json.dumps(render_budget(result), indent=2), encoding="utf-8")
    return folder
