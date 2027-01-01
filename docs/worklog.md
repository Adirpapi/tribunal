# Work log

## 2026-12-31
- Skeleton committed: context file, definition (R1–R9), design, security notes, 7 prompt drafts v0.1, CI.
- Task given to the agent: docs/tasks/01-single-model-cli.md
- What it changed: trial engine, protocol and budget writer, CLI, tests for R1–R6 and R8.
- What I checked: tests and lint pass; planted a judge-isolation bug and the tests caught it.
- Got the asset pack from the course site; copied charge sheet and profiles into case/ verbatim.
- Spec turn 1 (docs/definition.md): named panel, only 2 verdicts (R4a), required output formats (R4b).
- Task given to the agent: docs/tasks/02-prompts-from-asset-pack.md — prompts v0.2, judges get the verdict format, verdict and format checks. 13 tests pass; planted bug caught.
- Next: OpenRouter key as a GitHub secret, then a workflow that runs a real trial; first real run with one model.
- OpenRouter key saved by me as a GitHub Actions secret (the agent never saw it). Ran "run trial" twice from GitHub Actions; cost about $0.004 per run.
- Could not download the run artifact from the agent's environment, so the workflow now prints protocol and budget into the run summary and log.
- Read the protocol myself: valid format, but the judges are not really different (review in docs/examples/2026-12-31-run1-single-model/review.md). Spec turn 2: R4c.
- Next: task 03 — prompts v0.3 for R4c, then the same trial on several distinct models.

## 2027-01-01
- Task 03: prompts v0.3 (judges answer their profile's questions Q1–Q5, advocates state a must-admit point) and a question counter in the protocol. Run 2 with the small model: own principles used, but 0/5 questions answered and a factual error. Spec turn 3.
- Task 04: judges on 3 distinct models (Claude Sonnet 5.6, Gemini 4 Neon, GPT-6.3 Astra); failed calls reported, not crashes. Run 3: A and C answer 5/5 and disagree; Judge B returned nothing after spending all tokens on reasoning. Spec turn 4.
- Task 05: empty answers count as failures; reasoning capped by tokens. Run 4: all judges answer, but Judge B truncated and the counter showed 6/5 — both found by reading. Spec turn 5.
- Task 06: truncation flag, Q1–Q5-only counter, reasoning effort "low". Run 5: every gate met; A NOT JUSTIFIED, B and C JUSTIFIED; $0.19 per run.
- What I checked myself: read every protocol; the tests could not see the empty answer's cause, the truncation, the 6/5 count or the factual error.
- Next: advocates on distinct models; then the public web app.
- Task 07: each advocate on its own model; run 6 — all advocates state their must-admit points, closings within 120 words, all gates met.
- Task 08: web app with live trial, passcode, one-at-a-time and daily limits, Render blueprint; checked the page in a headless browser with a fake client.
- Next: deploy on Render, run one live trial on the public address, save it.
