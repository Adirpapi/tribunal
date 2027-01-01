# Task 05: cap the reasoning budget; treat an empty answer as a failure

Agent/tool: Claude · Autonomy: level 3

1. **Frame:** `app/models.py`, `app/trial.py`, `app/protocol.py`, `config/panel.yaml`, `tests/`.
2. **Outcome:** each request asks OpenRouter to keep hidden reasoning under `reasoning_max_tokens`, leaving room for the answer. An answer with no text is reported as failed with its finish reason (R8a); its tokens and cost still count in the budget (R5).
3. **Context:** run 3 review — Judge B (Gemini) spent all 4,000 output tokens on reasoning and answered nothing.
4. **Limits:** prompts and judge models unchanged, so run 4 can be compared with run 3; tests offline.
5. **Final check:** a test with an empty judge answer; pytest and ruff clean; then run 4 and read whether Judge B now answers and follows its profile.

## Result
- What came back:
- Merge-readiness:
- Spec changes this caused:
