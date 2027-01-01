# Task 04: three distinct models for the judges; survive a failed model call

Agent/tool: Claude · Autonomy: level 3

1. **Frame:** `config/panel.yaml`, `app/trial.py`, `app/protocol.py`, `tests/`.
2. **Outcome:** judge-1, judge-2 and judge-3 run on 3 distinct, stronger models from 3 providers through OpenRouter; advocates stay on openai/gpt-4o-mini (R6, spec turn 3). If a model call fails, the run goes on and the protocol and budget show that agent as failed, with the error type and never the key (R8a).
3. **Context:** runs 1 and 2 in docs/examples/ (same small model for all roles). Model ids and prices taken from OpenRouter's model list on 2027-01-01: anthropic/claude-sonnet-5.6 ($2/$10 per M tokens), google/gemini-4-neon ($3/$15), openai/gpt-6.3-astra ($8/$40). Expected cost per run: about $0.20, under the $0.50 cap.
4. **Limits:** prompts stay at v0.3 so only the models change; no new dependencies; tests offline.
5. **Final check:** a test with a client that fails for one role; ruff and pytest clean. Then one real run, read and compared with run 2: questions answered (gate), own principle, factual errors, and whether the 3 judges now differ.

## Result
- What came back:
- Merge-readiness:
- Spec changes this caused:
