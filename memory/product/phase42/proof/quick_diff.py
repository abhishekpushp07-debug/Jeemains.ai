"""Phase 42a (Q-409): the cover's quick facts (CollegePage quickFacts) and Compare's fee row, computed from the OLD full
page (before.jsonl.gz) and from the NEW light cover (?cover=1), for every college: they must be equal (a port of CollegePage.tsx
quickFacts + compare.tsx rowsOf's fee line)."""
import gzip, json, urllib.request
API = "http://localhost:8001/api/colleges/"
def story(c, k):
    return next((s["data"] for s in c.get("stories", []) if s["key"] == k and s["status"] == "published"), None)
def quick(c):
    med, out = c.get("stream") == "medical", []
    nirf = next((r for r in (story(c, "rankings") or {}).get("items", []) if r.get("type") == ("NIRF Medical" if med else "NIRF Engineering")), None)
    if nirf and nirf["rank"] != "Not ranked": out.append(("NIRF", f"#{nirf['rank']}{' · ' + str(nirf['year']) if nirf.get('year') else ''}"))
    facts = {}
    for card in (story(c, "about") or {}).get("cards", []): facts.update(card.get("facts") or {})
    est = facts.get("Established", facts.get("Founded"))
    if est and est != "Not available": out.append(("Established", str(est)))
    progs = (story(c, "courses") or {}).get("programs", [])
    mbbs = next((p for p in progs if "mbbs" in (p.get("name") or "").lower()), None)
    seats = ((mbbs or {}).get("seats") or {}).get("total") if med else (sum(p["seats"]["total"] for p in progs if isinstance((p.get("seats") or {}).get("total"), int)) or None)
    if isinstance(seats, int): out.append(("Seats", str(seats)))
    pl, cl = story(c, "placements") or {}, story(c, "clinical") or {}
    if not med and isinstance(pl.get("median_lpa"), (int, float)): out.append(("Median", pl["median_lpa"]))
    if med and isinstance(cl.get("beds"), int): out.append(("Beds", cl["beds"]))
    f = story(c, "fees") or {}
    fee = (f["by_quota"].get("govt") if isinstance(f.get("by_quota"), dict) else f.get("tuition_per_year_inr"))
    rings = [(s["key"], (s.get("pictures") or [None])[0]) for s in c.get("stories", []) if s["status"] == "published"]
    return out[:4], fee, rings
bad, n = [], 0
for line in gzip.open("before.jsonl.gz", "rt"):
    r = json.loads(line)
    if "id" not in r: continue
    n += 1
    now = json.loads(urllib.request.urlopen(API + r["id"] + "?cover=1").read())
    if quick(r["body"]) != quick(now): bad.append(r["id"])
print(n, "colleges; cover quick facts / Compare fee / ring photos differ for", len(bad), bad[:5])
