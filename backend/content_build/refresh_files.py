"""Re-hash every data/static file listed in data/bundle/files.json (run after any intended edit of a listed file, e.g. the syllabus),
so /api/health/content keeps reporting files_ok: true. Prints what changed."""
import hashlib
import json
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[1]
FILES = BACKEND / "data" / "bundle" / "files.json"

if __name__ == "__main__":
    files = json.loads(FILES.read_text())
    changed = {p: h for p, h in files.items() if (BACKEND / p).exists() and hashlib.sha256((BACKEND / p).read_bytes()).hexdigest() != h}
    for p in changed:
        files[p] = hashlib.sha256((BACKEND / p).read_bytes()).hexdigest()
    FILES.write_text(json.dumps(files, indent=0) + "\n")
    print("refreshed", sorted(changed))
