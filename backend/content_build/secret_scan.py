"""P117 REQ-11707 scan: secrets in the web export / phone bundle, secrets and personal data in the logs. Prints counts and file
names only, never a value. Usage: python secret_scan.py <export_dir> [<more dirs>...]"""
import os
import re
import sys
from pathlib import Path

from dotenv import dotenv_values

env = {k: v for k, v in dotenv_values("/app/backend/.env").items() if v and len(v) >= 12 and k not in ("DB_NAME", "APP_SHARE_URL")}  # APP_SHARE_URL is the public share link, not a secret
env.update({k: v for k, v in os.environ.items() if v and len(v) >= 16 and re.search(r"KEY|TOKEN|SECRET|PASSWORD", k)})
PATTERNS = {"openai_key": r"sk-[A-Za-z0-9_-]{20,}", "aws_key": r"AKIA[0-9A-Z]{16}", "private_key": r"-----BEGIN [A-Z ]*PRIVATE KEY",
            "mongo_uri_with_password": r"mongodb(\+srv)?://[^/\s:@]+:[^@\s]+@", "google_key": r"AIza[0-9A-Za-z_-]{35}",
            "stripe_secret": r"sk_(live|test)_[0-9a-zA-Z]{16,}", "bearer_literal": r"Bearer [A-Za-z0-9._-]{30,}", "emergent_key": r"sk-emergent-[A-Za-z0-9]{8,}"}
PII = {"indian_mobile": r"(?<![\w.:/-])[6-9]\d{9}(?![\w-])", "email": r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"}
TEXT = {".js", ".html", ".json", ".css", ".map", ".txt", ".log", ".hbc", ".xml"}


def scan(paths, pii: bool):
    hits = {}
    for root in paths:
        for f in Path(root).rglob("*"):
            if not f.is_file() or (f.suffix not in TEXT and not f.name.endswith(".log")) or f.stat().st_size > 60_000_000:
                continue
            s = f.read_text(errors="ignore")
            for k, v in env.items():
                if v in s:
                    hits.setdefault(f"env:{k}", []).append(str(f))
            for name, rx in PATTERNS.items():
                if re.search(rx, s):
                    hits.setdefault(name, []).append(str(f))
            if pii:
                for name, rx in PII.items():
                    n = len(set(re.findall(rx, s)) - {"support@witcards.app"})
                    if n:
                        hits.setdefault(name, []).append(f"{f} ({n} distinct)")
    return hits


if __name__ == "__main__":
    bundles = [a for a in sys.argv[1:] if not a.startswith("--logs")]
    b = scan(bundles, pii=False)
    print("BUNDLE secrets:", {k: v[:5] for k, v in b.items()} or "none")
    logs = [p for p in ("/var/log/supervisor",) if Path(p).exists()]
    lg = scan(logs, pii=True)
    print("LOGS:", {k: v[:8] for k, v in lg.items()} or "none")
