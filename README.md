# The Tribunal

A panel of 7 agents — 2 prosecution and 2 defense advocates, and 3 judges with different principles — tries case TRB-JS-001: was Jon Snow justified in killing Daenerys Targaryen? Each run produces a protocol of 3 separate, reasoned verdicts and a budget of tokens and cost.

Live app: <URL>

## Requirements
- Python 3.12
- An OpenRouter API key in the `OPENROUTER_API_KEY` environment variable

## Setup
```bash
pip install -r requirements.txt
```

## Run
```bash
python -m app.cli   # needs OPENROUTER_API_KEY; writes runs/<run-id>/protocol.md and budget.json
```

## Run the web app locally
```bash
export OPENROUTER_API_KEY=...   # never commit it
export TRIAL_PASSCODE=choose-one
uvicorn app.main:app --reload
```
Open http://127.0.0.1:8000, enter the passcode and start a live trial. Each agent's text appears when it finishes; the protocol and budget can be downloaded at the end.

## Deploy (Render)
`render.yaml` describes the service. On render.com: New → Blueprint → this repository, then enter `OPENROUTER_API_KEY` and `TRIAL_PASSCODE`. Limits: one trial at a time, `MAX_TRIALS_PER_DAY` (default 10), and the per-run cost cap in `config/panel.yaml`.

## Run a trial on GitHub
Add the `OPENROUTER_API_KEY` repository secret, then Actions → **run trial** → Run workflow. The protocol and budget are attached to the run as `trial-output`.

## Test
```bash
pytest
ruff check .
```

## Documents
- [Charge sheet](case/charge-sheet.md)
- [Prompts](prompts/)
- [Definition](docs/definition.md): what the project must do
- [Design](docs/design.md): how it is built
- [Decisions](docs/decisions.md): why it is built that way
- [Security](docs/security.md): agent risks, permissions, audit trail
- [Tasks](docs/tasks/): the task spec given to the agent for each run
- [Work log](docs/worklog.md): what was done, day by day
