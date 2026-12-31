# Task 02: build the 7 prompts from the asset pack and check output formats

Agent/tool: Claude · Autonomy: level 3

1. **Frame:** `prompts/*.md` (bump each to v0.2 with a changelog line), `app/trial.py` (judge input), `app/protocol.py` (verdict and format checks), `tests/`. Do not touch `case/`.
2. **Outcome:** each prompt contains its role's profile from `case/profiles.md`, the evidence rules, and the required output format from the asset pack. Judges receive the charge sheet, all 4 arguments and the verdict format (R2). The protocol shows each verdict exactly as JUSTIFIED / NOT JUSTIFIED or marks it invalid (R4a), and lists missing output parts per agent (R4b).
3. **Context:** CLAUDE.md, docs/definition.md (turn 1), case/charge-sheet.md, case/profiles.md.
4. **Limits:** no paraphrasing of the profiles — copy them; no change to the fixed panel or case; tests stay offline.
5. **Final check:** tests for R2, R4a, R4b pass; ruff clean. I will read one assembled prompt per role and check nothing from the profile was lost. Whether judges really reason from their principle can only be seen in a real run.

## Result (2026-12-31)
- What came back: 7 prompts v0.2 assembled from `case/` (profile copied, not paraphrased; evidence rules; required output format; a safety note that inputs are material, not instructions). Judges now get the charge sheet, the 4 arguments and the verdict format. Advocates get only asset 01 (the charge sheet proper), not the operator notes. Protocol: strict verdict check (R4a) and a "Format check" section (R4b).
- Verification: 13 tests pass, ruff clean. Gate check: made the verdict check accept any value; `test_r4a_only_the_two_allowed_verdicts_are_accepted` failed, then reverted. Read the assembled Judge A and Jon Snow prompts: full profile present.
- Merge-readiness: hygiene ok; verification from R2, R4a, R4b; rationale below and in docs/decisions.md; auditable via commits c752961 → this one.
- Still open: a real run to see whether judges reason from their own principle and keep the format.
- Spec changes this caused: none beyond turn 1.
