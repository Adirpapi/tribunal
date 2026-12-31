# Decisions

| Date | Decision | Reason | Alternatives considered |
|------|----------|--------|-------------------------|
| YYYY-MM-DD | | | |
| 2026-12-31 | Advocates run in parallel, then all 3 judges in parallel on one identical input | Judges cannot see each other's verdicts by construction (R3), and a run takes the time of 2 calls, not 7 | Sequential judges (slower, risk of leaking verdicts) |
| 2026-12-31 | Cost limit checked before each call, not mid-call | A call's cost is only known after it returns; checking before each call keeps the overrun to at most one round of parallel calls | Estimating cost from max_tokens before each call (more code, still approximate) |
| 2026-12-31 | Verdict and principle in the side-by-side table are parsed from the judge's text; the full text is always kept | The table is for comparison only; if parsing fails it shows "(see reasoning)" instead of guessing | Asking judges for JSON (harder to read in the protocol) |
