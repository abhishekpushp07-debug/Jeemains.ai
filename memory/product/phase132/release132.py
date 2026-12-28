"""Phase 132 REQ-13206 / REQ-13207: release manifest + Object Storage backup + ledger + rollback note for the rank track release.
  - data/rank/neet_state/release_manifest_p132.json: sha256 + bytes of every file the state quota feature serves (data, flags, tables)
  - a tar.gz of exactly those files -> Object Storage research-cache/backups/rank_p132/<stamp>.tar.gz, put_verified (read back + sha)
  - rollback note phase132/rollback.md naming the previous release files (git commit before P130 + the flag files to remove)
    cd /app/backend && set -a && . ./.env && set +a && python3 /app/memory/product/phase132/release132.py"""
import hashlib
import io
import json
import subprocess
import sys
import tarfile
import time
from pathlib import Path

sys.path.insert(0, "/app/backend")
from features.storage import supa  # noqa: E402

D = Path("/app/backend/data/rank/neet_state")
files = sorted(p for p in D.iterdir() if p.is_file() and p.name != "release_manifest_p132.json")
man = {"format": "neet-state-release.v1", "phase": "P132", "made": time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime()),
       "files": {p.name: {"sha256": hashlib.sha256(p.read_bytes()).hexdigest(), "bytes": p.stat().st_size} for p in files},
       "flags": {p.name: json.loads(p.read_text()) for p in files if p.name.startswith("release_")}}
buf = io.BytesIO()
with tarfile.open(fileobj=buf, mode="w:gz") as t:
    for p in files:
        t.add(p, arcname=f"neet_state/{p.name}")
data = buf.getvalue()
stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
path = f"backups/rank_p132/{stamp}.tar.gz"
ok = supa.put_verified("research-cache", path, data, "application/gzip")
man["backup"] = {"bucket": "research-cache", "path": path, "sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data), "verified": bool(ok)}
(D / "release_manifest_p132.json").write_text(json.dumps(man, indent=1))
prev = subprocess.run(["git", "log", "--format=%h %s", "-1", "b4452a85"], cwd="/app", capture_output=True, text=True).stdout.strip()
Path("/app/memory/product/phase132/rollback.md").write_text(f"""# Rollback note (P132 rank release)

Previous release before the P130–P131 rank work: `{prev}` (MP Mop-up two-value fix; P129 states ON).

## Fastest rollback (no code change): switch the flags OFF
- `data/rank/neet_state/release_p131.json`: remove it (or set "on": false). "Meri chances" disappears and the State quota card loses its button.
- `data/rank/neet_state/release_p130c.json`: remove it. Names-only college pages and the row links switch off.
- `data/rank/neet_state/release_p130.json`: remove it. Delhi, Rajasthan, andaza, rank-type engine and marks table switch off. The P129 picture comes back
  byte for byte (tests/test_phase130.py::test_official_snapshot_diff_zero).
Then Deploy again.

## Full rollback
Use the platform **Rollback** to the checkpoint of commit `{prev.split()[0]}`. Do not use git reset.

## Data copy
Backup in Object Storage: `research-cache/{path}` (sha256 {man['backup']['sha256'][:16]}…, {len(data):,} bytes, read back and verified: {bool(ok)}).
It holds every file in `data/rank/neet_state/` as released. Their checksums are in `release_manifest_p132.json`.
""")
print(json.dumps(man["backup"]), len(files), "files")
