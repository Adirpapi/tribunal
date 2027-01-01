# CLAUDE.md — context for agents working on the Tribunal

> Keep this file current. Update it in the same commit as the change that made it out of date.

## What this project is
The Tribunal puts case TRB-JS-001 (was Jon Snow justified in killing Daenerys Targaryen, Game of Thrones) before a panel of 7 agents:
4 advocates (2 defense, 2 prosecution) and 3 judges who reason from different principles.
Each run starts from the charge sheet and produces 2 files: a protocol with the 3 separate, reasoned verdicts side by side, and a budget (tokens and cost per agent and in total).
It is a publicly hosted web app that can run a full live trial.

## Fixed — never change without the course saying so
- The case, the charge sheet (`case/charge-sheet.md`), the panel of 7, and the protocol format.
- The 3 verdicts are NEVER combined, averaged, voted on or summarised into one answer.
- Judges do not see each other's verdicts.

## Stack and commands
- Python 3.12, FastAPI, httpx; models reached through OpenRouter (OpenAI-compatible API)
- Install: `pip install -r requirements.txt`
- Run a trial (CLI): `python -m app.cli`
- Run the web app: `TRIAL_PASSCODE=... uvicorn app.main:app --reload`
- Test: `pytest`
- Lint: `ruff check .`

## Structure
- `case/` — charge sheet and profiles, copied verbatim from the course asset pack (advocates get only asset 01 of charge-sheet.md)
- `prompts/` — the 7 versioned agent prompts, one file per role (version in the header)
- `config/panel.yaml` — which model plays each role
- `app/` — application code
- `tests/` — tests written from docs/definition.md; no test calls a real model (use a fake client)
- `runs/` — output of runs (protocol + budget), git-ignored except examples in `docs/examples/`
- `docs/` — definition, design, decisions, security, tasks, work log

## Rules for agents
- Work only within the scope the task names.
- Never put the OpenRouter key in code, prompts, logs or output files. It comes from the `OPENROUTER_API_KEY` env var.
- Never edit files in `case/`.
- A change to a prompt bumps its version and adds a line to its changelog.
- Tests must not need network access or a key.
- Before finishing: run `pytest` and `ruff check .` and report the results.
- Record design decisions in docs/decisions.md with the reason.

## Current state
- Task 01 done: `python -m app.cli` runs a full trial with one model and writes runs/<id>/protocol.md and budget.json.
- Asset pack in case/; spec turn 1 done; task 02 done: prompts v0.2 built from the pack, verdict check (R4a) and format check (R4b). 13 tests pass.
- Panel: prosecution-1 Daenerys, prosecution-2 Grey Worm, defense-1 Jon Snow, defense-2 Tyrion, judge-1 A (Kant), judge-2 B (Mill), judge-3 C (Arendt).
- OPENROUTER_API_KEY is a GitHub Actions secret; trials run with Actions → "run trial" (protocol + budget in the run summary).
- Runs 1–5 saved in docs/examples/, each with a review; spec turns 1–5 in docs/definition.md.
- Tasks 03–06 done: prompts v0.3; judges on 3 distinct models (config/panel.yaml); failed, empty and truncated answers reported (R8a, R8b); reasoning effort "low". 21 tests pass.
- Reference run: docs/examples/2027-01-01-run5-reasoning-effort-low (all gates met, $0.19).
- Task 07 done: all 7 roles on distinct models (run 6). Task 08 done in code: web app (`uvicorn app.main:app`), 30 tests; `render.yaml` for deployment.
- Waiting for: deployment on Render (OPENROUTER_API_KEY and TRIAL_PASSCODE set there by the owner), then one live trial on the public address.
