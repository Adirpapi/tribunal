# Review of run 3 — distinct models for the judges, prompts v0.3

Advocates: openai/gpt-4o-mini. Judges: A anthropic/claude-sonnet-5.6, B google/gemini-4-neon, C openai/gpt-6.3-astra. Cost $0.223 (judges $0.221).

## Compared with run 2 (same prompts, one small model)
- **Judges A and C now follow their profiles**: both answered 5/5 profile questions (R4c gate). Judge C weighs each alternative in a table (negotiation, arrest, withdrawal, public opposition), as the charge sheet's evidence rules ask.
- **The verdicts differ for the first time**: A NOT JUSTIFIED (private authority to kill cannot be a universal rule), C JUSTIFIED (a narrowly limited act to stop an established capacity for mass violence). This is the point of the Tribunal.
- Judge C quotes a line from the series ("They don't get to choose"); the asset pack allows the TV series as evidence.

## New failure
- **Judge B returned an empty answer.** It used all 4,000 output tokens ($0.073) and produced no text: the model spent its budget on hidden reasoning. The protocol marked the verdict INVALID (the R4a gate worked), but the run treated the empty answer as a success.

## Changes this causes (task 05)
- Cap the reasoning budget so a model keeps room for its answer.
- Treat an empty answer as a failed call (R8a) and report the finish reason, while still counting its tokens and cost in the budget.
