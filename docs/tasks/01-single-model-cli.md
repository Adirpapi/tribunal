# Task 01: single-model trial from the command line

Agent/tool: <your coding agent> · Autonomy: level 3 (plans and edits several files; I approve the plan first)

1. **Frame:** create `app/models.py`, `app/trial.py`, `app/protocol.py`, `app/cli.py`, `requirements.txt`, and tests in `tests/`. Do not touch `case/`, `prompts/`, `config/` or the web app (that's task 02).
2. **Outcome:** `python -m app.cli` runs a full trial with the model in `config/panel.yaml` and writes `runs/<run-id>/protocol.md` and `budget.json` meeting R1–R6 and R8 in docs/definition.md.
3. **Context:** read CLAUDE.md, docs/definition.md and docs/design.md first. OpenRouter is OpenAI-compatible at https://openrouter.ai/api/v1/chat/completions; request `usage: {include: true}` to get cost.
4. **Limits:** no key in code; tests must run without network; never combine the 3 verdicts; no new dependencies beyond fastapi, httpx, pyyaml, pytest, ruff without asking.
5. **Final check:** tests written from R1–R6, R8 pass with a FakeClient; ruff is clean. I will then do one real run and read the protocol myself to check the judges actually reason from their different principles and that no judge saw another's verdict — tests alone don't show that.

## Result
- What came back:
- Merge-readiness:
- Spec changes this caused:
