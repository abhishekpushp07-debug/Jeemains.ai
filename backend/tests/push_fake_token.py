# Helper (iteration 178): `on` registers ONE fake android token for TEST account B (9000004282); `off` turns every token
# saved in /tmp/pushqa_tokens.txt off again. Deletes nothing. Usage: python3 push_fake_token.py on|off
import random
import string
import sys
import uuid
from pathlib import Path

import requests

BASE = [l.split("=", 1)[1].strip().strip('"') for l in Path("/app/frontend/.env").read_text().splitlines() if l.startswith("EXPO_PUBLIC_BACKEND_URL=")][0].rstrip("/")
SAVED = Path("/tmp/pushqa_tokens.txt")


def grant():
    sid = "pushqa-" + uuid.uuid4().hex
    s = requests.Session()
    r = s.post(f"{BASE}/api/jl/auth/phone", json={"phone": "9000004282", "pin": "4282"}, headers={"X-JL-Sid": sid}, timeout=30)
    r.raise_for_status()
    r = s.post(f"{BASE}/api/rf/access", json={}, headers={"X-JL-Sid": sid}, timeout=30)
    r.raise_for_status()
    return r.json()["token"]


if __name__ == "__main__":
    tok = grant()
    if sys.argv[1] == "on":
        t = "pushqa-fake-" + "".join(random.choice(string.ascii_letters) for _ in range(40))
        r = requests.post(f"{BASE}/api/rf/push/device", json={"platform": "android", "token": t, "app": "1.0.0"}, headers={"Authorization": "Bearer " + tok}, timeout=30)
        print("on", r.status_code, r.text)
        with SAVED.open("a") as f:
            f.write(t + "\n")
    else:
        for t in [x for x in SAVED.read_text().split() if x] if SAVED.exists() else []:
            r = requests.post(f"{BASE}/api/rf/push/device/off", json={"token": t}, headers={"Authorization": "Bearer " + tok}, timeout=30)
            print("off", t[:18], r.status_code, r.text)
