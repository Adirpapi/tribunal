# Definition — the Tribunal

> Revise each time a run shows something new. Log it in the spiral log at the bottom.

## Problem statement
Hard moral decisions get flattened into one answer. The Tribunal shows how different principles lead to different, reasoned verdicts on the same case, by running a panel of agents and keeping their verdicts separate.

## Fixed by the course
Case TRB-JS-001, its charge sheet, the panel (4 advocates: 2 defense, 2 prosecution; 3 judges with different principles), the protocol, and that the 3 verdicts are never combined.

## Requirements
- R1: A run takes the charge sheet as input and runs all 7 agents.
- R2: The 4 advocates argue first; each judge then receives the charge sheet and all 4 arguments.
- R3: Each judge decides independently and never sees another judge's verdict.
- R4: The run writes `protocol.md`: case header, the 4 arguments, and the 3 verdicts side by side (a comparison table + each full reasoned verdict). No combined or majority verdict anywhere.
- R5: The run writes `budget.json`: model, input tokens, output tokens and cost per agent, plus totals.
- R6: Every role's model comes from `config/panel.yaml`; changing a model needs no code change.
- R7: The web app lets a visitor start a full live trial, watch each agent's output as it arrives, and download both files.
- R8: A run stops cleanly when it would pass the cost limit, and says so in the protocol and budget.
- R9: The OpenRouter key stays on the server; the public app limits who can start runs (passcode and/or rate limit).

## Definition of done
- [ ] R1–R9 each covered by a test that uses a fake model client
- [ ] One full live run on the hosted app; its protocol and budget saved in docs/examples/
- [ ] Runs with 1 model and with several distinct models, compared in docs/decisions.md
- [ ] CI green; README explains setup, run and deploy

## Out of scope
- Other cases, user-supplied cases, accounts, a database, combining verdicts.

## Spiral log
| Date | Turn | What the output revealed | What changed in this spec |
|------|------|--------------------------|---------------------------|
| YYYY-MM-DD | 1 | | |
