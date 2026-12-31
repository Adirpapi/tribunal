"""Tests written from docs/definition.md (R1–R6, R8). No network, no key."""
import json
import re

from app.models import FakeClient
from app.protocol import render_budget, render_protocol, write_run
from app.trial import ADVOCATES, JUDGES, ROLES, Panel, load_panel
from tests.conftest import CHARGE


def test_r1_all_seven_agents_run_from_the_charge_sheet(run):
    client, result = run()
    assert [a.role for a in result.all_agents] == ROLES
    assert len(client.calls) == 7
    assert all(CHARGE in c["user"] for c in client.calls)


def test_r2_advocates_argue_before_judges_and_judges_get_all_four(run):
    client, result = run()
    order = [c["system"] for c in client.calls]
    first_judge = next(i for i, s in enumerate(order) if "Judge" in s.split(" in the Tribunal")[0])
    assert first_judge == 4
    for call in client.calls[4:]:
        for a in result.advocates:
            assert a.completion.text in call["user"]


def test_r3_no_judge_sees_another_judges_verdict(run):
    client, result = run()
    judge_calls = client.calls[4:]
    for j in result.judges:
        for call in judge_calls:
            assert j.completion.text not in call["user"]
            assert "Verdict" not in call["user"]


def test_r4_protocol_has_three_separate_verdicts_and_no_combined_one(run):
    _, result = run()
    text = render_protocol(result)
    assert "## The 3 verdicts, side by side" in text
    for j in result.judges:
        assert f"### {j.title}" in text
    header = next(line for line in text.splitlines() if line.startswith("| |"))
    assert header.count("|") == len(JUDGES) + 2
    combined = r"\b(majority|overall verdict|final verdict|consensus|combined verdict)\b"
    assert not re.search(combined, text, re.IGNORECASE)


def test_r5_budget_sums_per_agent_and_total(run):
    _, result = run(FakeClient(cost_per_call=0.02))
    b = render_budget(result)
    assert len(b["agents"]) == 7
    assert b["total"]["input_tokens"] == 700
    assert b["total"]["output_tokens"] == 350
    assert abs(b["total"]["cost_usd"] - 0.14) < 1e-9


def test_r5_run_writes_both_files(run, tmp_path):
    _, result = run()
    folder = write_run(result, tmp_path)
    assert (folder / "protocol.md").read_text(encoding="utf-8").startswith("# Protocol")
    assert json.loads((folder / "budget.json").read_text(encoding="utf-8"))["case"] == "TRB-JS-001"


def test_r6_models_come_from_config(prompts, tmp_path):
    cfg = tmp_path / "panel.yaml"
    cfg.write_text("default_model: a/one\nroles:\n  judge-2: b/two\n", encoding="utf-8")
    panel = load_panel(cfg)
    assert panel.models["judge-2"] == "b/two"
    assert {panel.models[r] for r in ROLES if r != "judge-2"} == {"a/one"}
    client = FakeClient()
    from app.trial import run_trial
    run_trial(client, CHARGE, prompts, panel)
    assert [c["model"] for c in client.calls].count("b/two") == 1


def test_r8_run_stops_at_cost_limit_and_says_so(run):
    panel = Panel({r: "test/model" for r in ROLES}, 500, 0.03)
    _, result = run(FakeClient(cost_per_call=0.02), panel)
    assert result.aborted
    assert any(a.skipped_reason for a in result.judges)
    assert "cost limit" in render_protocol(result)
    assert render_budget(result)["aborted"]


def test_every_prompt_is_versioned(prompts):
    assert set(prompts) == set(ROLES)
    assert all(p.version for p in prompts.values())
    assert set(ADVOCATES) | set(JUDGES) == set(ROLES)
