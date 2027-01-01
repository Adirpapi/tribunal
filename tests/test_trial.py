"""Tests written from docs/definition.md (R1–R6, R8). No network, no key."""
import json
import re

from app.models import FakeClient
from app.protocol import render_budget, render_protocol, verdict_line, write_run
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
        assert "# Verdict format" in call["user"]
        assert "JUSTIFIED or NOT JUSTIFIED" in call["user"]
    for call in client.calls[:4]:
        assert "# Verdict format" not in call["user"]


def test_r3_no_judge_sees_another_judges_verdict(run):
    client, result = run()
    judge_calls = client.calls[4:]
    assert len({c["user"] for c in judge_calls}) == 1  # every judge gets the identical input
    for j in result.judges:
        for call in judge_calls:
            assert j.completion.text not in call["user"]
            assert "**Verdict:** NOT JUSTIFIED" not in call["user"]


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


class _ScriptedClient(FakeClient):
    """Fake client whose judges answer with a given text."""

    def __init__(self, judge_text):
        super().__init__()
        self.judge_text = judge_text

    def complete(self, model, system, user, max_tokens, reasoning_effort=None):
        c = super().complete(model, system, user, max_tokens, reasoning_effort)
        if "Judge" in system.split(" in the Tribunal")[0]:
            c.text = self.judge_text
        return c


def test_r4a_only_the_two_allowed_verdicts_are_accepted(run):
    _, result = run(_ScriptedClient("**Verdict:** PARTLY JUSTIFIED\n**Main principle:** x"))
    text = render_protocol(result)
    assert "INVALID (PARTLY JUSTIFIED)" in text
    assert verdict_line(result.judges[0]).startswith("INVALID")


def test_r4a_verdict_line_reads_allowed_values_exactly():
    from app.models import Completion
    from app.trial import AgentResult

    def judge(text):
        return AgentResult("judge-1", "Judge A", "0.2", Completion(text, "m", 1, 1, 0.0))

    assert verdict_line(judge("**Verdict:** JUSTIFIED")) == "JUSTIFIED"
    assert verdict_line(judge("- Verdict: not justified.")) == "NOT JUSTIFIED"
    assert verdict_line(judge("I think it was justified")) == "INVALID (no verdict line)"


def test_r4b_missing_output_parts_are_listed(run):
    _, result = run(_ScriptedClient("**Verdict:** JUSTIFIED\n**Reasons:** a, b"))
    text = render_protocol(result)
    assert "missing: Main principle, Strongest objection, Doubt" in text
    assert text.count("all parts present") == 4  # the 4 fake advocates are complete


def test_prompts_carry_profile_evidence_rules_and_format(prompts):
    for role, p in prompts.items():
        assert "**Rules for using evidence**" in p.body
        assert "Not allowed as evidence" in p.body
        expected = "Required judge output" if role.startswith("judge") else "Required advocate output"
        assert expected in p.body
    assert "Judge profile based on Kant" in prompts["judge-1"].body
    assert "The reluctant protector" in prompts["defense-1"].body


def test_r4c_protocol_counts_profile_questions_answered(run):
    _, result = run(_ScriptedClient("**Verdict:** JUSTIFIED\n**Reasons:** Q1 a. Q2 b. Q2 again. Q3 c."))
    assert "profile questions answered: 3/5" in render_protocol(result)


def test_r4c_each_judge_profile_has_five_questions(prompts):
    from app.trial import PROFILE_QUESTIONS
    for role in ("judge-1", "judge-2", "judge-3"):
        body = prompts[role].body
        section = body.split("**Questions this judge must ask**")[1].split("**What matters most**")[0]
        assert section.count("\n- ") == PROFILE_QUESTIONS


def test_r4c_prompts_v03_ask_for_questions_and_must_admit(prompts):
    for role, p in prompts.items():
        assert p.version == "0.3"
        if role.startswith("judge"):
            assert "marked **Q1**" in p.body
        else:
            assert 'profile\'s "Must admit" list' in p.body


class _FailingClient(FakeClient):
    def complete(self, model, system, user, max_tokens, reasoning_effort=None):
        if "Judge B" in system.split(" in the Tribunal")[0]:
            import httpx
            url = "https://openrouter.ai/api/v1/chat/completions"
            req = httpx.Request("POST", url, headers={"Authorization": "Bearer sk-secret"})
            raise httpx.HTTPStatusError("boom", request=req, response=httpx.Response(404, request=req))
        return super().complete(model, system, user, max_tokens, reasoning_effort)


def test_r8a_failed_model_call_is_reported_and_run_continues(run):
    _, result = run(_FailingClient())
    assert result.aborted is None
    assert [j.completion is not None for j in result.judges] == [True, False, True]
    text = render_protocol(result)
    assert "model call failed: HTTPStatusError (HTTP 404)" in text
    budget = render_budget(result)
    failed = [a for a in budget["agents"] if a["role"] == "judge-2"][0]
    assert failed["ran"] is False and "HTTP 404" in failed["error"]
    assert "sk-secret" not in text and "sk-secret" not in json.dumps(budget)


class _EmptyJudgeBClient(FakeClient):
    def complete(self, model, system, user, max_tokens, reasoning_effort=None):
        c = super().complete(model, system, user, max_tokens, reasoning_effort)
        if "Judge B" in system.split(" in the Tribunal")[0]:
            c.text, c.finish_reason, c.output_tokens = "", "length", 4000
        return c


def test_r8a_empty_answer_is_a_failure_but_its_cost_counts(run):
    client, result = run(_EmptyJudgeBClient(cost_per_call=0.01))
    judge_b = result.judges[1]
    assert judge_b.failed and "empty answer (finish reason: length)" in judge_b.skipped_reason
    text = render_protocol(result)
    assert "empty answer (finish reason: length)" in text
    budget = render_budget(result)
    b = [a for a in budget["agents"] if a["role"] == "judge-2"][0]
    assert b["ran"] is False and b["output_tokens"] == 4000 and b["cost_usd"] == 0.01
    assert abs(budget["total"]["cost_usd"] - 0.07) < 1e-9
    assert result.aborted is None


def test_reasoning_effort_from_config_reaches_every_call(prompts, tmp_path):
    from app.trial import run_trial
    cfg = tmp_path / "panel.yaml"
    cfg.write_text("default_model: a/one\nlimits:\n  reasoning_effort: low\n", encoding="utf-8")
    client = FakeClient()
    run_trial(client, CHARGE, prompts, load_panel(cfg))
    assert {c["reasoning_effort"] for c in client.calls} == {"low"}


def test_r4c_counts_only_q1_to_q5(run):
    _, result = run(_ScriptedClient("**Verdict:** JUSTIFIED\n**Reasons:** Q1 Q2 Q3 Q4 Q5 Q6 Q12"))
    assert "profile questions answered: 5/5" in render_protocol(result)


class _TruncatedJudgeCClient(FakeClient):
    def complete(self, model, system, user, max_tokens, reasoning_effort=None):
        c = super().complete(model, system, user, max_tokens, reasoning_effort)
        if "Judge C" in system.split(" in the Tribunal")[0]:
            c.finish_reason = "length"
        return c


def test_r8b_truncated_answer_is_flagged(run):
    _, result = run(_TruncatedJudgeCClient())
    lines = [line for line in render_protocol(result).splitlines() if "TRUNCATED" in line]
    assert len(lines) == 1 and lines[0].startswith("- Judge C")
