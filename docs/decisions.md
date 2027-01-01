# Decisions

| Date | Decision | Reason | Alternatives considered |
|------|----------|--------|-------------------------|
| YYYY-MM-DD | | | |
| 2026-12-31 | Advocates run in parallel, then all 3 judges in parallel on one identical input | Judges cannot see each other's verdicts by construction (R3), and a run takes the time of 2 calls, not 7 | Sequential judges (slower, risk of leaking verdicts) |
| 2026-12-31 | Cost limit checked before each call, not mid-call | A call's cost is only known after it returns; checking before each call keeps the overrun to at most one round of parallel calls | Estimating cost from max_tokens before each call (more code, still approximate) |
| 2026-12-31 | Verdict and principle in the side-by-side table are parsed from the judge's text; the full text is always kept | The table is for comparison only; if parsing fails it shows "(see reasoning)" instead of guessing | Asking judges for JSON (harder to read in the protocol) |
| 2026-12-31 | Advocates receive only asset 01 (the charge sheet proper); the pack's operator notes stay out of their input | The pack says to give advocates "the same charge sheet"; the notes include the judges' verdict format, which advocates should not need | Sending the whole pack file to everyone |
| 2026-12-31 | Prompts copy the profiles word for word and add only a role line, task line, output format and a safety note | The profiles are written "ready to use as prompts"; paraphrasing would lose content and is hard to audit | Shorter rewritten profiles (cheaper, but not faithful) |
| 2026-12-31 | An invalid verdict is shown as INVALID in the protocol, not corrected | Correcting it would put our words in a judge's mouth; the course fixes the 2 allowed verdicts | Mapping close answers ("partly justified") to the nearest allowed verdict |
| 2027-01-01 | Host on Render as a long-running Python service instead of Netlify | A trial takes 1–2 minutes and streams events; Netlify's recommended setup is static pages plus short functions | Netlify functions with polling (timeouts, rewrite of the engine) |
| 2027-01-01 | A passcode is needed to start a live trial; viewing results is open | Each trial costs about $0.21 of a $5 key; an open button could drain it. The passcode goes to the lecturer with the submission | Open start with only rate limits (one visitor could still use the daily budget) |
| 2027-01-01 | Agent output shown as plain text (light formatting only through CSS) | Model output is untrusted; rendering Markdown as HTML would open the page to script injection | A Markdown renderer with a sanitizer (extra dependency) |
