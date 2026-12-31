# Task 02: build the 7 prompts from the asset pack and check output formats

Agent/tool: Claude · Autonomy: level 3

1. **Frame:** `prompts/*.md` (bump each to v0.2 with a changelog line), `app/trial.py` (judge input), `app/protocol.py` (verdict and format checks), `tests/`. Do not touch `case/`.
2. **Outcome:** each prompt contains its role's profile from `case/profiles.md`, the evidence rules, and the required output format from the asset pack. Judges receive the charge sheet, all 4 arguments and the verdict format (R2). The protocol shows each verdict exactly as JUSTIFIED / NOT JUSTIFIED or marks it invalid (R4a), and lists missing output parts per agent (R4b).
3. **Context:** CLAUDE.md, docs/definition.md (turn 1), case/charge-sheet.md, case/profiles.md.
4. **Limits:** no paraphrasing of the profiles — copy them; no change to the fixed panel or case; tests stay offline.
5. **Final check:** tests for R2, R4a, R4b pass; ruff clean. I will read one assembled prompt per role and check nothing from the profile was lost. Whether judges really reason from their principle can only be seen in a real run.

## Result
- What came back:
- Merge-readiness:
- Spec changes this caused:
