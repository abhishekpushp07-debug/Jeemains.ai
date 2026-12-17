"""Root (speed-up): run a batch's chapters in 2 lanes at once - two engine processes (the gold module keeps one chapter's state per
process), each with its own checkpoints and per-chapter waste guard; the bucket ledger is shared (atomic reservations, core.guard),
guard / report files are written under a lock (rollout.locked_json); proxy 502 / 429 back off (core._chat_backoff).
Usage: python -m features.witcards.engine.p62_lanes --per-card 0.0105 ch1 ch2 ch3 ..."""
import subprocess
import sys

args = sys.argv[1:]
per = args[args.index("--per-card") + 1] if "--per-card" in args else "0.0105"
chs = [a for a in args if a.startswith("jee-")]
lanes = [chs[0::2], chs[1::2]]
procs = [subprocess.Popen([sys.executable, "-u", "-m", "features.witcards.engine.rollout", *lane, "--per-card", per],
                          stdout=open(f"/tmp/lane{i}.log", "w"), stderr=subprocess.STDOUT, cwd="/app/backend") for i, lane in enumerate(lanes) if lane]
sys.exit(max(p.wait() for p in procs))
