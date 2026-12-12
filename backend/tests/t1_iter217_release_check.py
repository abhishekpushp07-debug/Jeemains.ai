# T1 iteration 217: read-only release JSON checks (credits, orphan factory attaches, label fragments, removed picture). Never writes.
import json
import re

d = json.load(open("/app/backend/wc_cards_sourced.json"))
raw = open("/app/backend/wc_cards_sourced.json").read()
cards = {c["id"]: c for c in d["cards"]}
print("pictures", len(d["pictures"]), "cards", len(cards), "attach", len(d["attach"]))
# credits
creds = [p.get("credit", "") for p in d["pictures"]] + [a["diagram"].get("credit", "") for a in d["attach"]] + [c.get("diagram", {}).get("credit", "") for c in d["cards"] if isinstance(c.get("diagram"), dict)]
for w in ["Original:", "machine-readable", "Author info", "Vector version"]:
    print(f"credits containing {w!r}:", sum(w in c for c in creds), "| raw JSON hits:", raw.count(w))
# missing credit / licence on attach
nolic = [a["card"] for a in d["attach"] if " · " not in (a["diagram"].get("credit") or "")]
print("attach without 'author · licence' credit:", len(nolic), nolic[:5])
# orphan factory attaches
orph = [a["card"] for a in d["attach"] if a["card"].startswith("wcf-") and a["card"] not in cards]
print("factory attaches not in release cards:", len(orph), orph[:5])
print("wcf-6156ae09002de692 present anywhere:", "wcf-6156ae09002de692" in raw)
print("wm-dee10247b34324 present anywhere:", "wm-dee10247b34324" in raw)
# option label fragments
opts = []
for c in d["cards"]:
    for o in c.get("options", []):
        opts.append((c["id"], o, c.get("diagram") is not None, c.get("prompt", "")))
pfx = [(i, o) for i, o, dg, p in opts if re.match(r"^(Of|With) ", o)]
print("options starting 'Of '/'With ' (all release cards):", len(pfx), pfx[:8])
lettered = [(i, o) for i, o, dg, p in opts if re.match(r"^(Of|With) ", o) and re.search(r"mark|letter|label", p, re.I)]
print("  of which on lettered/marked prompts:", len(lettered), lettered[:5])
for bad in ["Corpus", "Guard cell stoma", "Cell wall cytoplasm", "Lower epidermis cuticle", "Cuticle upper epidermis"]:
    hit = [(i, o) for i, o, dg, p in opts if o.strip() == bad]
    print(f"option exactly {bad!r}:", len(hit), hit[:3])
# attach options? (attach entries might carry option rewrites)
amarks = [m for a in d["attach"] for m in (a["diagram"].get("picture", {}).get("marks") or [])]
print("attach marks:", len(amarks), "sample", json.dumps(amarks[:1])[:200])
lab = [m for m in amarks if isinstance(m, dict) and re.match(r"^(Of|With) |^Corpus$", str(m.get("label", m.get("text", ""))))]
print("attach marks with fragment labels:", len(lab), lab[:3])
