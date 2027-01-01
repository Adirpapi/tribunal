# Task 03: make judges reason from their own profile (R4c)

Agent/tool: Claude · Autonomy: level 3

1. **Frame:** `prompts/*.md` (bump to v0.3 with changelog), `app/protocol.py` (R4c check in the format section), `tests/`. Do not touch `case/` or the panel.
2. **Outcome:** each judge answers every question in its own profile (marked Q1…Q5) inside its Reasons, then gives its fact-based reasons, and names a main principle from its own profile. Each advocate states, under "Strongest point against you", at least one point from its profile's "Must admit". The protocol reports, per judge, how many of its profile's questions it answered.
3. **Context:** docs/examples/2026-12-31-run1-single-model/review.md explains why: in run 1 all judges gave the same reasons and Judge B argued from Judge A's principle.
4. **Limits:** keep the 5 required output parts and the 2 allowed verdicts from the asset pack; only add instructions, never change the profile text; tests stay offline.
5. **Final check:** tests for the R4c check pass; ruff clean. Then one real run with the same single model, compared with run 1. The test counts answered questions; only reading shows whether the reasoning is really different — I will read it.

## Result
- What came back:
- Merge-readiness:
- Spec changes this caused:
