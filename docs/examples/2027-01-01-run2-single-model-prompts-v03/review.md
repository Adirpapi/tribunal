# Review of run 2 — one model (openai/gpt-4o-mini), prompts v0.3

Cost $0.0048. Compared with run 1 (prompts v0.2, same model).

## Better than run 1
- Each judge now names a main principle taken from its own profile (A: private goodness vs a just legal order; B: the most good for everyone, counted fairly; C: a good future cannot excuse a violent method).
- Judge B now weighs consequences of acting (power vacuum, civil war) instead of arguing from lawful authority.

## Still wrong
- **No judge answered its profile's questions**: the R4c gate reports 0/5 for all three. The model kept the 5 required parts but ignored the new instruction to mark Q1…Q5.
- **A factual error**: Judge B says Daenerys had "previous intentions to liberate others peacefully". The charge sheet says her speech announced freeing other lands *in the same way* as King's Landing. No gate catches this; only reading does.
- All three verdicts are again NOT JUSTIFIED with overlapping reasons (no immediate threat, untried alternatives).

## Conclusion
Prompt wording alone does not get this small model to follow long instructions. The next step is the course's own progression: distinct, stronger models for the judges, keeping the advocates on the same model so the change has one cause.
