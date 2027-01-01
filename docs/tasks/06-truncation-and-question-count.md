# Task 06: flag truncated answers, count only Q1–Q5, limit reasoning by effort

Agent/tool: Claude · Autonomy: level 3

1. **Frame:** `app/models.py`, `app/trial.py`, `app/protocol.py`, `config/panel.yaml`, `tests/`.
2. **Outcome:** the format check marks any answer with finish reason "length" as truncated (R8b); the question counter counts only Q1–Q5 (R4c); reasoning is limited with an effort level from the config (`reasoning_effort`), sent to OpenRouter as `reasoning.effort`.
3. **Context:** run 4 review.
4. **Limits:** prompts and models unchanged; tests offline.
5. **Final check:** tests for truncation and for "Q6" not counted; pytest and ruff clean; run 5 read for a complete Judge B answer.

## Result (2027-01-01)
- What came back: truncation flag (R8b), Q1–Q5-only counter, reasoning effort from config. 21 tests pass, ruff clean; planted bug (flag removed) caught by `test_r8b_truncated_answer_is_flagged`.
- Real run 5 (docs/examples/2027-01-01-run5-reasoning-effort-low): all judges complete, 5/5 questions each, no truncation; cost $0.19.
- Merge-readiness: ready.
- Spec changes this caused: none.
