# Task 07: four distinct models for the advocates

Agent/tool: Claude · Autonomy: level 2 (config change only)

1. **Frame:** `config/panel.yaml` only.
2. **Outcome:** each advocate runs on a different model from a different provider, so the two sides are not one model arguing with itself (course: "from 1 model for all roles toward several distinct models"). Judges unchanged from run 5.
3. **Context:** run 5 review — all four advocates on gpt-4o-mini gave short, similar arguments. Ids and prices from OpenRouter's model list (2027-01-01), all low-cost: meta/muse-glimmer-1.5 ($0.30/$1.20 per M), mistralai/mistral-5-flash ($0.08/$0.24), deepseek/deepseek-v4.1-flash-1214 ($0.15/$0.60), qwen/qwen4-35b-a3b ($0.02/$0.15).
4. **Limits:** prompts stay v0.3; no code change.
5. **Final check:** pytest/ruff clean; run 6 compared with run 5: do the advocates now state must-admit points and stress their own key evidence, and are all outputs complete?

## Result
- What came back:
- Merge-readiness:
- Spec changes this caused:
