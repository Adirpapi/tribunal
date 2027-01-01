# Task 08: public web app that runs a full live trial (R7, R9)

Agent/tool: Claude · Autonomy: level 3

1. **Frame:** new `app/main.py` (FastAPI), `app/web.py` (trial manager), `app/static/index.html`, `render.yaml`, tests in `tests/test_web.py`. The trial engine (`app/trial.py`, `app/protocol.py`) is reused, not changed.
2. **Outcome:**
   - `GET /` — one page: what the Tribunal is, the panel and models, a "Start a live trial" form (passcode), a live view where each agent's output appears as it finishes, and links to the protocol and budget. Past runs of this server are listed; the reference run from docs/examples is shown when there are none.
   - `POST /api/trials` starts a trial (passcode required); `GET /api/trials/{id}/events` streams events (server-sent events, replaying what already happened); `GET /api/trials/{id}/protocol.md` and `/budget.json` return the 2 files; `GET /api/trials` lists runs; `GET /healthz`.
3. **Context:** R7 and R9 in docs/definition.md; docs/security.md (cost abuse, secret leakage, prompt injection).
4. **Limits / security:**
   - The OpenRouter key stays in the server's environment; it never reaches the page, logs or files.
   - Starting a trial needs `TRIAL_PASSCODE` (compared in constant time); one trial at a time (409 while one runs); at most `MAX_TRIALS_PER_DAY` (default 10) per server per UTC day; the per-run cost cap still applies.
   - Model output is shown as plain text (`textContent`), never as HTML, so an agent's output cannot inject script into the page.
   - No new dependencies beyond uvicorn (already listed).
5. **Final check:** tests with a fake client for: passcode missing/wrong (403), one-at-a-time (409), daily limit (429), events replay in order and end with "done", both files downloadable, no key in any response. Then run the server locally with the fake client and look at the page. A real live trial is checked after deploy.

## Result (2027-01-01)
- What came back: `app/main.py`, `app/web.py`, `app/static/index.html`, `render.yaml`, 9 web tests (30 tests in all), ruff clean. Gate check: removed the passcode check → 2 tests failed, then reverted.
- Looked at the page: served locally with a slow fake client and driven in headless Chrome — the 7 cards fill as agents finish, the verdict table appears with download links, the reference run shows below. Fixed one thing seen there: the list of trials joined the 3 verdicts with "/", which read like a combined result; each is now labelled with its judge.
- Merge-readiness: ready; waiting for deployment on Render and one real live trial on the public address.
- Spec changes this caused: none.
