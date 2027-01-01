# Task 06: flag truncated answers, count only Q1–Q5, limit reasoning by effort

Agent/tool: Claude · Autonomy: level 3

1. **Frame:** `app/models.py`, `app/trial.py`, `app/protocol.py`, `config/panel.yaml`, `tests/`.
2. **Outcome:** the format check marks any answer with finish reason "length" as truncated (R8b); the question counter counts only Q1–Q5 (R4c); reasoning is limited with an effort level from the config (`reasoning_effort`), sent to OpenRouter as `reasoning.effort`.
3. **Context:** run 4 review.
4. **Limits:** prompts and models unchanged; tests offline.
5. **Final check:** tests for truncation and for "Q6" not counted; pytest and ruff clean; run 5 read for a complete Judge B answer.

## Result
- What came back:
- Merge-readiness:
- Spec changes this caused:
