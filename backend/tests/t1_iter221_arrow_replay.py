# T1 iteration 221: replay useOptionGrid (Diagram.tsx WIDTH table, non-Figtree chars = 1 em, +4%) for the 2 arrow-sequence cards at solo 340 (81) and 390 (106)
import os, re, requests
from dotenv import load_dotenv
load_dotenv("/app/frontend/.env"); BASE = os.environ["EXPO_PUBLIC_BACKEND_URL"].rstrip("/")
SRC = open("/app/frontend/src/rapid/Diagram.tsx").read()
WIDTH = [int(x) for x in re.search(r"const WIDTH = \[(.*?)\];", SRC, re.S).group(1).replace("\n", "").split(",")]
CHROME = int(re.search(r"const CELL_CHROME = (\d+)", SRC).group(1))
def ww(w, size): return sum(WIDTH[ord(ch) - 32] if 32 <= ord(ch) <= 126 else 1000 for ch in w) / 1000 * size * 1.04
IDS = {"wcf-87c791bc0afd5d61", "wcf-875f61ddab2c964f"}; p = pages = 1; found = []
while p <= pages:
    j = requests.get(f"{BASE}/api/rf/cards", params={"exam": "NEET", "subject": "Biology", "page": p, "limit": 200}, timeout=60, headers={"X-WC-Build": "1", "X-WC-Type": "neet"}).json(); pages = j["pages"]
    found += [c for c in (j.get("cards") or j.get("items") or []) if c.get("id") in IDS]; p += 1
print("CELL_CHROME", CHROME)
for c in found:
    words = [w for o in c["options"] for w in str(o).split()]
    for box in (266, 316):
        tw = (box - 8) / 2 - CHROME
        grid = all(ww(w, 12) <= tw for w in words)
        print(c["id"], c["chapter"], "| box", box, "textW", tw, "| widest@12", round(max(ww(w, 12) for w in words), 1), "| layout", "GRID" if grid else "ONE PER ROW", "| opts", c["options"][:2])
