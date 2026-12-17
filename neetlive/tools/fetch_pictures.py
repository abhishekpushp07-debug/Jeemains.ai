"""Fetch the card pictures listed in pictures.json from the Witcircle app server, once, into ./pictures/.

    python fetch_pictures.py https://<the app server address the owner gives you>

Pictures are public on the app server (GET /api/rf/pictures/<id>?v=<sha>). A picture already fetched is skipped, so a
second run only fills gaps. Keep each picture's credit and licence (pictures.json) wherever it is shown, and serve the
pictures from your own storage afterwards: do not hot-link the app server from student pages.
"""
import hashlib
import json
import sys
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXT = {"image/webp": ".webp", "image/png": ".png", "image/jpeg": ".jpg", "image/svg+xml": ".svg"}


def main():
    if len(sys.argv) != 2 or not sys.argv[1].startswith("https://"):
        sys.exit(__doc__)
    base = sys.argv[1].rstrip("/")
    pictures = json.loads((HERE / "pictures.json").read_text())["pictures"]
    out = HERE / "pictures"
    out.mkdir(exist_ok=True)
    got = skipped = failed = 0
    for p in pictures:
        target = out / f"{p['id']}{EXT.get(p.get('type') or '', '.webp')}"
        if target.exists() and hashlib.sha256(target.read_bytes()).hexdigest()[:16] == p["sha"]:
            skipped += 1
            continue
        for attempt in range(3):
            try:
                with urllib.request.urlopen(base + p["path"], timeout=30) as r:
                    data = r.read()
                if hashlib.sha256(data).hexdigest()[:16] != p["sha"]:  # `sha` = the first 16 of the picture's SHA-256
                    raise ValueError("picture bytes do not match its sha")
                target.write_bytes(data)
                got += 1
                break
            except Exception as e:  # noqa: BLE001 - report and go on with the next picture
                if attempt == 2:
                    failed += 1
                    print("failed:", p["id"], e)
                time.sleep(1 + attempt)
        time.sleep(0.05)  # gentle on the app server
    print(f"fetched {got}, already there {skipped}, failed {failed} (run again to retry the failed ones)")


if __name__ == "__main__":
    main()
