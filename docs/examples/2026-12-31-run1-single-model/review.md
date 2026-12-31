# Review of run 1 — one model for all 7 roles (openai/gpt-4o-mini, prompts v0.2)

Run: GitHub Actions "run trial" #2, 2026-12-31. Cost $0.0036, 19,717 input + 2,745 output tokens.

## What the gates confirmed
- All 7 agents ran; judges got the identical input; no judge saw another's verdict.
- All 3 verdicts valid (R4a); every agent produced all required parts (R4b).

## What only reading the protocol shows (tests cannot judge this)
1. **The judges do not reason from different principles.** All three rule NOT JUSTIFIED for the same two reasons: no immediate threat at the moment of the stabbing, and untried alternatives. Each answers with the same "due process" argument.
2. **Judge B ignores its own profile.** It names "the necessity of lawful authority" as its main principle — that is Judge A's ground. It never compares likely outcomes of acting vs not acting, which is the core of its profile, and does not describe likelihoods in words.
3. **Judges skip their profile's questions.** Judge A never states the general rule Jon followed or tests it against Grey Worm using the same rule. Judge C quotes a book summary as its principle but does not ask who still had power or a voice after King's Landing.
4. **Advocates are close to the profiles but generic.** None of them states what they "must admit" from their profile (e.g. Tyrion's own responsibility, Grey Worm executing prisoners).
5. The protocol table cuts long principle lines; acceptable for now.

## Likely causes
- A small model given long prompts follows the format but not the substance.
- The prompts ask for the output parts but not for the profile's questions to be answered.
- All judges share one model, so they share its default reasoning (the course's "1 model → several" step addresses exactly this).

## What to change (spec turn 2 → task 03)
- Judges must answer each question in their profile before the verdict, and name a main principle that appears in their own profile.
- Advocates must state at least one "must admit" point from their profile.
- Then compare the same prompts on several distinct models.
