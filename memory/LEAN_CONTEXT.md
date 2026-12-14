# Lean context (owner's standing rule, Dec 2026: every chat, every project, without being asked)
Every byte that enters the chat must be one the answer needs. Code does the bulk work; the chat sees only results.

Adapted to this Emergent pod (no /home/claude, no ToolSearch/haiku subagents):
- Helpers: `/app/memory/lean/ctx.py` (cap, peek, show, mask, unmask, poll). Use:
  `python3 -c "import sys; sys.path.insert(0,'/app/memory/lean'); from ctx import *; ..."`. PII vault: /root/lean/pii_vault.json (never in /app).
1. Load only the tools / skills the step needs.
2. Read files in slices: `grep -n`, `wc -l`, view_file with view_range. Never read a file twice; notes go in /app/memory.
3. Filter in code, show the minimum: counts + top rows; end bash output with `| head -c 3000`. Totals computed in code, never estimated.
4. Loops live in code: one script for N items. Waiting: poll() inside one foreground call (tool cap ~290 s); long jobs in background
   with a log under /root/p2 and check the log.
5. Mask phones / emails before printing (mask()). Live data only through the deployer (read-only) and summarised.
6. Save working scripts (tests/, /root/p2, /app/memory/lean) and rerun them.
- Big jobs: turn the ask into 3-6 checks (a count, a test, a number), build, prove with a real run; after 3 failed tries on one check, stop and
  explain. Finish with what changed + how checked; label claims measured / inferred / guessed (guessed = not done).
- Anti-patterns: cat of a whole file, full JSON / DataFrame dumps, one tool call per row, pasting tool output into the reply, re-reading.
- Suggest a fresh fork when the chat gets long or the task changes.
