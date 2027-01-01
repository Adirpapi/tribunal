# Definition — the Tribunal

> Revise each time a run shows something new. Log it in the spiral log at the bottom.

## Problem statement
Hard moral decisions get flattened into one answer. The Tribunal shows how different principles lead to different, reasoned verdicts on the same case, by running a panel of agents and keeping their verdicts separate.

## Fixed by the course
Case TRB-JS-001, its charge sheet (`case/charge-sheet.md`), the panel, the protocol, and that the 3 verdicts are never combined.

The panel (profiles in `case/profiles.md`):

| Role key | Agent | Side / principle |
|---|---|---|
| prosecution-1 | Daenerys Targaryen | Prosecution, speaks for herself |
| prosecution-2 | Grey Worm | Prosecution, speaks for Daenerys |
| defense-1 | Jon Snow | Defense, speaks for himself |
| defense-2 | Tyrion Lannister | Defense, speaks for Jon |
| judge-1 | Judge A — Duty and Right | Based on Kant |
| judge-2 | Judge B — Harm and Liberty | Based on Mill |
| judge-3 | Judge C — Power and Responsibility | Based on Arendt |

## Requirements
- R1: A run takes the charge sheet as input and runs all 7 agents.
- R2: Each advocate runs separately with the same charge sheet. Each judge then receives the charge sheet, all 4 arguments and the verdict format.
- R3: Each judge decides independently and never sees another judge's verdict.
- R4: The run writes `protocol.md`: case header, the 4 arguments, and the 3 verdicts side by side (a comparison table + each full reasoned verdict). No combined or majority verdict anywhere.
- R4a: A verdict is exactly `JUSTIFIED` or `NOT JUSTIFIED`. Anything else is shown in the protocol as invalid, never guessed or corrected.
- R4b: Advocate output has the 5 required parts (Position, Argument, Strongest point against you, Doubt, Closing); judge output has the 5 required parts (Verdict, Main principle, Reasons, Strongest objection, Doubt). The protocol lists any missing part for each agent.
- R4c: Each judge works through the questions in its own profile before its verdict, and its main principle is one named in its own profile. Each advocate states at least one point its profile says it must admit.
- R5: The run writes `budget.json`: model, input tokens, output tokens and cost per agent, plus totals.
- R6: Every role's model comes from `config/panel.yaml`; changing a model needs no code change.
- R7: The web app lets a visitor start a full live trial, watch each agent's output as it arrives, and download both files.
- R8a: If one agent's model call fails or returns no text, the run continues; the protocol and budget show that agent as failed with the error type or finish reason. Tokens already spent still count in the budget.
- R8b: An answer that stopped at the token limit is flagged as truncated in the protocol's format check.
- R8: A run stops cleanly when it would pass the cost limit, and says so in the protocol and budget.
- R9: The OpenRouter key stays on the server; the public app limits who can start runs (passcode and/or rate limit).

## Definition of done
- [ ] R1–R9 (incl. R4a, R4b) each covered by a test that uses a fake model client
- [ ] One full live run on the hosted app; its protocol and budget saved in docs/examples/
- [ ] Runs with 1 model and with several distinct models, compared in docs/decisions.md
- [ ] CI green; README explains setup, run and deploy

## Out of scope
- Other cases, user-supplied cases, accounts, a database, combining verdicts.

## Spiral log
| Date | Turn | What the output revealed | What changed in this spec |
|------|------|--------------------------|---------------------------|
| 2026-12-31 | 1 | Course asset pack: only 2 allowed verdicts (v0.1 prompts also allowed PARTLY JUSTIFIED); fixed output formats for advocates and judges; judges must also get the verdict format; named panel with 3 principles | Added panel table, R4a, R4b; R2 now says judges get the verdict format |
| 2026-12-31 | 2 | First real run (docs/examples/2026-12-31-run1-single-model): format perfect, but all 3 judges give the same reasons; Judge B argues from Judge A's principle and never weighs outcomes; no advocate states what it must admit | Added R4c (judges answer their profile's questions and use their own principle; advocates state a must-admit point). Different models per role moves up |
| 2027-01-01 | 3 | Run 2 with prompts v0.3: own principles now used, but 0/5 profile questions answered and a factual error — the small model ignores long instructions | R6 extended: the 3 judges run on 3 distinct, stronger models from different providers; advocates stay on one model so the comparison has a single cause. Added R8a: a failed model call is reported in the protocol, not a crash |
| 2027-01-01 | 4 | Run 3: judges on distinct models answer their profile questions and disagree (A NOT JUSTIFIED, C JUSTIFIED); Judge B (Gemini) spent its whole budget on hidden reasoning and answered nothing | R8a covers empty answers; reasoning budget capped per request (task 05) |
| 2027-01-01 | 5 | Run 4: all 3 judges answer from their own profiles (A NOT JUSTIFIED, B and C JUSTIFIED); Judge B cut off at the token limit without any warning; question counter counted a \"Q6\" | Added R8b (flag truncated answers); R4c count limited to Q1–Q5; reasoning limited by effort level (task 06) |
