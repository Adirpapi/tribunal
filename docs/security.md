# Security — the Tribunal

## Agent-specific risks
- Prompt injection: the charge sheet and the advocates' arguments are fed to judges; prompts tell judges to treat them as material, not instructions. Advocates could try to "instruct" judges — check protocols for this.
- Cost abuse: a public app that calls paid models. Passcode for starting trials, one run at a time per visitor, cost cap per run (R8, R9).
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
