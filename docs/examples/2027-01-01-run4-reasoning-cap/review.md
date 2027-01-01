# Review of run 4 — distinct judge models, reasoning capped at 2,000 tokens, 6,000 output tokens

Same prompts (v0.3) and models as run 3. Cost $0.240.

## Better than run 3
- All three judges answered, each from its own profile: A NOT JUSTIFIED (Jon's rule, "I may secretly kill a ruler I judge will kill again", cannot be universal), B JUSTIFIED (likely harm of leaving unchecked dragon-fire outweighs the risks of killing her), C JUSTIFIED.
- No empty answers; the R8a path was not needed.

## Found only by reading
1. **Judge B's answer is cut off mid-sentence** in its Doubt part. It used all 6,000 output tokens, about 1,200 on the visible answer, so most went to hidden reasoning: the 2,000-token reasoning cap did not hold for this model. The format check still said "all parts present", because the Doubt label exists.
2. **The question counter reported 6/5 for Judge A**: it labelled its own reasons "Q6". The gate counted any Q-number, not just the profile's Q1–Q5.

## Changes this causes (task 06)
- Flag any answer that stopped at the token limit (finish reason "length") as truncated in the format check (R8b).
- Count only Q1–Q5.
- Limit reasoning by effort level instead of a token count, which providers apply more consistently.
