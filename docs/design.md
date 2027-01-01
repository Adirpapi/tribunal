# Design — the Tribunal

## Flow of a run
1. Load `case/charge-sheet.md`, the 7 prompts and `config/panel.yaml`.
2. Advocates: prosecution-1, prosecution-2, defense-1, defense-2 each get the charge sheet (in parallel).
3. Judges: each gets charge sheet + the 4 arguments, in a separate call (in parallel, no shared state).
4. Writer builds `protocol.md` and `budget.json` into `runs/<run-id>/`.

## Components
- `app/models.py` — `ModelClient` interface; `OpenRouterClient` (real) and `FakeClient` (tests). Returns text + usage (tokens, cost).
- `app/trial.py` — runs the flow above; emits events (agent started / chunk / finished).
- `app/protocol.py` — renders protocol.md and budget.json.
- `app/main.py` — FastAPI: `GET /` (one page), `GET /api/panel`, `GET /api/reference` (latest saved run), `POST /api/trials` (start, passcode), `GET /api/trials/{id}/events` (server-sent events, replayed for late subscribers), `GET /api/trials/{id}/protocol.md` and `/budget.json`, `GET /healthz`.
- `app/web.py` — TrialManager: one trial at a time, a daily limit, and the events of each trial kept for replay.
- `app/static/index.html` — the page; agent output is inserted as text only.
- CLI: `python -m app.cli` runs a trial locally.

## Cost and usage
OpenRouter returns token counts and cost in each response's `usage`; the budget sums them per agent. A run aborts before a call that would pass `max_cost_usd_per_run`.

## Hosting
Render (free web service), described in `render.yaml`. The course recommends Netlify; a trial runs for 1–2 minutes and streams events, which does not fit short serverless functions, so a long-running Python service is used (see docs/decisions.md). Secrets: `OPENROUTER_API_KEY`, `TRIAL_PASSCODE` as host environment variables.

## Verification gates
- Unit tests with FakeClient: flow order (R2), judge isolation (R3: a judge's input contains no other verdict), protocol has 3 verdicts and no combined verdict (R4), budget sums (R5), config drives models (R6), cost limit (R8).
- CI runs ruff + pytest on every push.
- Manual check after each real run: read the protocol; are the verdicts really reasoned from different principles? (tests can't judge this)
