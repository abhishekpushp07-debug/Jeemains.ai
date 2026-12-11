#!/usr/bin/env python3
"""Runs a Phase 1 browser tool with the TEST account the partner book's pictures used (a 90000042xx number), read from
memory/test_credentials.md. The phone and PIN go only into the child's environment and are never printed.
    python3 tools/with_test.py tools/shots.py g h i"""
import os
import re
import subprocess
import sys
from pathlib import Path

text = Path("/app/memory/test_credentials.md").read_text()
pairs = re.findall(r"phone `?(90000042\d\d)`?[^\n]*?PIN `?(\d{4})`?", text)


def section_of(phone):
    heads = re.findall(r"^## (.+)$", text[: text.index(phone)], re.M)
    return heads[-1] if heads else "(top)"


# The store review logins (App Store / Google Play) are kept for the stores' reviewers: never used for our pictures.
pairs = [(p, n) for p, n in pairs if "review" not in section_of(p).lower()]
if not pairs:
    sys.exit("no TEST account (90000042xx, not a store review login) with a PIN in memory/test_credentials.md")
phone, pin = pairs[0]
print(f"TEST account from: {section_of(phone)}  (number ends ..{phone[-2:]})", flush=True)
env = dict(os.environ, TEST_PHONE=phone, TEST_PIN=pin)
sys.exit(subprocess.run([sys.executable, *sys.argv[1:]], env=env, cwd=Path(__file__).resolve().parents[1]).returncode)
