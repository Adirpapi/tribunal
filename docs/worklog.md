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
