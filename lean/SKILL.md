# Lean context: code does the bulk work, the chat sees only results

Adapted to this workspace from Anthropic's "Code execution with MCP" (Nov 2025). Rule: every byte that enters the chat must
be one the answer needs.

1. Tools by need: open a skill or guide only when its task is in play; never "just in case".
2. Read in slices: `rg -n`, `wc -l`, view ranges. Never read the same file twice; notes go in /app/lean/notes.md.
3. Filter in code: `shape()` for a JSON's shape, `stats()` for timings, `suites()` for a regression log. Every bash output
   ends with `| head -c 3000` (or a grep for the lines that matter). Numbers are computed, never estimated.
4. Loops in code: N items = one script, not N calls. Waiting = `poll()` inside one call (≤ 280 s), or a background job
   whose log is read with `suites()`.
5. Personal data: `mask()` before printing anything with phones/emails; real values stay in /app/lean/pii_vault.json.
6. Save what works: scripts that worked stay in /app/lean/ (and /app/tests/ for checks) and are rerun, not rewritten.

Workflow for big jobs: turn the ask into 3-6 measurable checks; build; prove with a real run; after 3 failed tries on one
check, stop and explain; label every claim measured / inferred / guessed (guessed = not done).

Saved scripts: /app/tests/regress_all.sh (all earlier checks, 390 + 340), /app/lean/speed_probe.py (API timings).
