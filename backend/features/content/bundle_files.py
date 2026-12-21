"""Root (21 Dec): a data file listed in data/bundle/files.json is never written without its checksum in the same write.
Bootstrap compares every listed file with files.json (/api/health/content files_ok); a writer that skips the refresh makes it false.
$0, no model calls. Writers use write_json(); BACKEND is a module global so tests can point it at a temp copy."""
import hashlib
import json
import os
from pathlib import Path

BACKEND = Path("/app/backend")
FILES = "data/bundle/files.json"


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _atomic(p: Path, text: str) -> None:
    tmp = p.with_name(p.name + ".tmp")
    tmp.write_text(text)
    os.replace(tmp, p)


def refresh(*rels: str) -> None:
    """Re-hash the listed files in files.json (only files it already lists or that are given here)."""
    fp = BACKEND / FILES
    files = json.loads(fp.read_text())
    for rel in rels:
        files[rel] = sha(BACKEND / rel)
    _atomic(fp, json.dumps(files, indent=0) + "\n")


def write_json(rel: str, data, **dump_kw) -> None:
    """Write a bundled JSON data file and refresh its checksum in the same step."""
    _atomic(BACKEND / rel, json.dumps(data, **dump_kw))
    refresh(rel)


def bad() -> list[str]:
    """Listed files that are missing or whose bytes differ from files.json (the bootstrap files_ok check)."""
    files = json.loads((BACKEND / FILES).read_text())
    return [p for p, h in files.items() if not (BACKEND / p).exists() or sha(BACKEND / p) != h]
