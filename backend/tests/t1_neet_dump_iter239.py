# quick dump helper (read-only API calls) for iter239 NEET data review
import os, sys, json, re, requests
from dotenv import load_dotenv
load_dotenv('/app/frontend/.env')
X = os.environ['EXPO_PUBLIC_BACKEND_URL'].rstrip('/') + "/api/rank/x/neet"
H = {"X-WC-Build": "1", "X-WC-Type": "neet.12", "Content-Type": "application/json"}
cols = requests.get(f"{X}/meta", headers=H, timeout=60).json()["colleges"]
cmd = sys.argv[1]
if cmd == "find":
    rx = re.compile(sys.argv[2], re.I)
    for c in cols:
        if rx.search(c["name"]) or rx.search(c["short"]):
            print(c["id"], "|", c["short"], "|", c["kind"], "|", c["city"], "|", c.get("state"), "|", c.get("programs"))
elif cmd == "college":
    b = {"id": int(sys.argv[2]), "category": "GEN", "state": sys.argv[3] if len(sys.argv) > 3 else "Uttar Pradesh"}
    d = requests.post(f"{X}/college", json=b, headers=H, timeout=60).json()
    print("rounds", d.get("rounds"), "college", d.get("college"))
    for r in d["rows"]:
        print(json.dumps({k: v for k, v in r.items() if k not in ("cells",)})[:400])
        print("   cells", json.dumps(r["cells"])[:500])
elif cmd == "compare":
    b = {"ids": [int(x) for x in sys.argv[2].split(",")], "category": "GEN", "state": sys.argv[3]}
    d = requests.post(f"{X}/compare", json=b, headers=H, timeout=60).json()
    for it in d["items"]:
        print(json.dumps(it)[:900])
    print("notes", d.get("notes"))
elif cmd == "cities":
    for c in cols:
        city = c["city"] or ""
        last = c["name"].split(",")[-1].strip()
        if len(city.split()) > 2 or city.lower() in ("road", "district", "nagar") or re.search(r"road|district|taluk|hospital|college|institute|research", city, re.I):
            print(c["id"], "|", c["name"][:90], "|", city)
elif cmd == "dups":
    from collections import defaultdict
    g = defaultdict(list)
    for c in cols:
        n = c["name"].lower()
        n = re.sub(r"\(.*?minority\)", "", n)
        n = re.sub(r"\b(govt|government|and|hospital|&|of|the|institute|college|medical|sciences?|research|centre|center|university|univ|faculty|den|sci|med)\b", "", n)
        n = re.sub(r"[^a-z]", "", n)
        g[(c.get("state"), n)].append(f'{c["id"]}:{c["name"][:60]}:{c["kind"]}')
    for k, v in g.items():
        if len(v) > 1:
            print(k[0], "=>", " || ".join(v))
