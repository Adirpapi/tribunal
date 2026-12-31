"""Renders the 2 output files of a run: protocol.md and budget.json."""
from __future__ import annotations

import json
import re
from pathlib import Path

from app.trial import CASE_ID, AgentResult, TrialResult


def verdict_line(judge: AgentResult) -> str:
    if not judge.completion:
        return f"— ({judge.skipped_reason})"
    m = re.search(r"verdict\s*:\s*\**\s*([A-Z][A-Z ]+[A-Z])", judge.completion.text, re.IGNORECASE)
    return m.group(1).strip().upper() if m else "(see reasoning)"


def principle_line(judge: AgentResult) -> str:
    if not judge.completion:
        return "—"
    m = re.search(r"principle[^:\n]*:\s*(.+)", judge.completion.text, re.IGNORECASE)
    return m.group(1).strip().strip("*")[:120] if m else "(see reasoning)"


def _cell(s: str) -> str:
    return s.replace("|", "\\|")


def _body(agent: AgentResult) -> str:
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
            "ran": c is not None,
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
