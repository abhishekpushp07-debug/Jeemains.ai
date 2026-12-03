# Skills in this project (JEELIVE.AI, and NEET Life when it is forked from here)

Installed 2026-12-01 from the owner's Tribe bundle (download verified: 108/108 files match MANIFEST SHA-256).
Files are kept **verbatim** (written for Tribe and Claude Code); this page says how each one applies here.
**Always on (owner, Dec 2026):** follow `lean-context/SKILL.md` in every task of this project, without being asked.

## Read order on resume
1. `/app/memory/PRD.md` top block (owner's golden rules for JEELIVE) and `golden-rules.md` here (same owner, same spirit).
2. `lean-context/SKILL.md`, then this page's mapping below.
3. A skill from the table only when its job is in play.

## Lean-context, mapped to this harness
| Bundle says | Here |
|---|---|
| `/home/claude/lean` or `~/.lean` | `LEAN` = `/root/.lean` (outside the repo; vault chmod 600). Import: `sys.path.insert(0, "/app/memory/skills/lean-context"); from ctx import *` |
| ToolSearch `select:A,B` | `tool_search` with `select:` for deferred tools only; built-in tools need no loading |
| `Read` with offset/limit | `view_file` with `view_range`; `grep -n` / `rg -n` first; never `cat` source files |
| `| head -c 3000`, `run(cmd)` | same in `execute_bash`; start pipelines with `set -o pipefail;` |
| foreground `poll` <= 600 s | `execute_bash` foreground max 300 s: long jobs run with `setsid nohup ... &` and are polled with short `sleep` + `tail` |
| Explore / haiku subagent | none here: index in code (`rg --files`, `wc -l`), then open only hotspots |
| e2e tester, design review | `testing_agent` (full context each call, report in `/app/test_reports/iteration_N.json`) |
| `keep(name, code, doc)` | in-session: `~/.lean/skills/`. To keep across forks: save the script under `/app/memory/skills/kept/<name>.py` with a line in `kept/SKILLS.md` (file tools, not shell writes) |
| mask PII | always before printing anything from real data; test data is fake (TEST_ names, throw-away phones) |
| "suggest a fresh chat" | the platform forks with a handoff; keep `/app/memory` complete instead |

Quality floor and "measured / inferred / guessed" labels apply unchanged. Every claim to the owner says what was run.

## Which skill for which job here
| Job in JEELIVE / NEET Life | Load | Note |
|---|---|---|
| Any task | `lean-context/SKILL.md` (+ `ctx.py` for data) | always on |
| Clarify, plan pockets, judge a test report, debug a failed fix | `skills/build-method/SKILL.md` | owner approves plans via ask_human here (Tribe's "full delegation" rule 7 does NOT apply unless the owner says so) |
| Website code (React 19 CRA + Shadcn) | `skills/react-web/SKILL.md` | its "parity with mobile" section = parity with the JEELIVE app contracts |
| Auth (phone + PIN), permissions, uploads, owner-only routes, config | `skills/app-security/SKILL.md` | with the platform's `backend-authorization` / `clerk-auth` skills when those apply |
| Screen sign-off, "looks AI-made" | `skills/design-review/SKILL.md` | apply to screenshots |
| NEET / JEELIVE Android app (other job, branch App) | `skills/expo-engineering/SKILL.md` | for guides written for the app team |
| Saving a new reusable skill | `skills/skill-authoring/SKILL.md` | save into `/app/memory/skills/kept/` |
| Tribe screens only | `skills/tribe-design/SKILL.md` | Tribe's own look; read its craft rules for ideas, never its tokens for JEELIVE / NEET Life |
| Video | `skills/media-video/SKILL.md` | only if the owner asks |

## Differences from Tribe that matter
- Pockets here: one feature slice in the existing files (`backend/tejas/<module>.py`, `frontend/src/features|components/...`), additive routes under `/api/...`, never edit a shared contract without a regression run of its users.
- Commits: the platform commits each step; the agent never writes to git. The owner uses Save to GitHub.
- Tests: isolated `tejas_isolated_*` databases only, run serially through `backend/tests/runners/solo.sh`; never the customer's data; newer harnesses leave their throw-away DB in place (no drop).
