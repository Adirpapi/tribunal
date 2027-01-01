# Security — the Tribunal

## Agent-specific risks
- Prompt injection: the charge sheet and the advocates' arguments are fed to judges; prompts tell judges to treat them as material, not instructions. Advocates could try to "instruct" judges — check protocols for this.
- Cost abuse: a public app that calls paid models. Starting a trial needs the passcode (constant-time compare; no passcode set → no trials), one trial at a time on the server, at most MAX_TRIALS_PER_DAY per UTC day, a cost cap per run (R8), and a credit limit on the OpenRouter key itself. Reading past results needs no passcode.
- Output injection: model text could contain HTML or script. The page inserts agent output with textContent only; a test fails if innerHTML appears in the page.
- Secret leakage: the key lives only in host env vars; never logged or written to runs/.

## Least privilege
| Actor | Allowed | Not allowed |
|-------|---------|-------------|
| Coding agent | edit app/, tests/, prompts/ (with version bump), docs/ | edit case/, read .env, push to main, deploy |
| Running app | call OpenRouter with the key; write runs/ | anything else on the host |
| Visitor | start a trial with the passcode; read/download results | change prompts, config or case |

## Audit trail
- Commit before every agent run; task spec in docs/tasks/; result in docs/worklog.md.
- Each run's folder keeps protocol, budget and the exact prompt versions and models used.
