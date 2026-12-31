import sys, json
sys.path.insert(0, "/app/backend")
from pathlib import Path
from collections import Counter
from features.match import neet134b as W, beyond152 as B
d = W.db(); now = W.now(); REL = "p153-nmc-scope"
ids = json.load(open("/tmp/sw153.json"))
NOT = "is not in the NMC NEET 2026 syllabus"
Q = {200: f"economic use of frogs (frog legs as food) {NOT}", 429: f"[AlF6]3- complex chemistry {NOT} for Classification of Elements",
     551: f"scientific-notation arithmetic {NOT} for Some Basic Concepts of Chemistry", 552: f"significant figures {NOT} for Some Basic Concepts of Chemistry",
     569: f"Millikan's oil-drop experiment {NOT} for Structure of Atom", 570: f"discovery of the neutron {NOT} for Structure of Atom",
     571: f"Thomson's atomic model {NOT} for Structure of Atom", 572: f"Rutherford's nuclear model {NOT} for Structure of Atom",
     606: f"the third law of thermodynamics {NOT}", 752: f"transition state theory {NOT} (collision theory only)",
     777: f"metal carbonyl back-bonding {NOT}", 778: f"metal carbonyl [Fe(CO)5] {NOT}", 793: f"stability constants of complexes {NOT}",
     794: f"metal carbonyl back-bonding {NOT}", 819: f"corrosion {NOT}", 941: f"lanthanoid chemical reactions {NOT}", 967: f"lanthanoid alloys (mischmetall) {NOT}",
     989: f"Dulong-Petit law (specific heat of solids) {NOT}", 992: f"specific heat of solids {NOT}", 997: f"history of atomism (Democritus) {NOT}",
     1140: f"LC oscillations {NOT}", 1149: f"LC oscillations {NOT}", 1152: f"discovery of the electron {NOT} for Atoms",
     1180: f"Thomson's e/m experiment {NOT}", 1205: f"word origin of 'electron' {NOT}", 1226: f"history of radio (Marconi) {NOT}",
     1278: f"Earth's magnetism {NOT}", 1287: f"superconductivity (Meissner effect) {NOT}", 1310: f"radioactivity (activity, decay law) {NOT}",
     1322: f"the human eye (near point) {NOT} (optical instruments: microscopes and telescopes)"}
RELS = [Path(p) for p in ("/app/memory/product/phase134/work/release.json", "/app/memory/product/phase134b/work/release.json",
                          "/app/memory/product/phase139/work/r4/release.json", "/app/memory/product/phase139/work/r5/release.json",
                          "/app/memory/product/phase139/work/chemreuse/release.json")]
rels = {p: json.loads(p.read_text()) for p in RELS}
chs = set(); moved = Counter(); byq = Counter()
for i, why in Q.items():
    sid = ids[i]; s = d[W.SETS].find_one({"set_id": sid, "status": "published"}, {"chapter_id": 1})
    assert s, sid
    d[W.SETS].update_one({"set_id": sid}, {"$set": {"status": "quarantined", "quarantine": {"at": now, "release": REL, "why": [why]}}})
    hit = [f for f, r in rels.items() if sid in r.get("published", [])]
    if hit:
        rels[hit[0]]["published"].remove(sid); rels[hit[0]].setdefault("quarantined", []).append(sid); moved[hit[0].parent.parent.name + "/" + hit[0].parent.name] += 1
    else:
        moved["no-release-record"] += 1
    d[W.SIDE].insert_one({"set_id": sid, "chapter_id": s["chapter_id"], "release": REL, "at": now, "quarantined": why})
    chs.add(s["chapter_id"]); byq[s["chapter_id"][5:]] += 1
# P152 correction: carboxylic-acid reactions ARE in scope (unit header: general methods of preparation, properties, reactions and uses)
P = json.load(open("/tmp/b152_plan.json")); restored = []
for p in P:
    if "carboxylic acids: acidic strength only" in p.get("quarantine", ""):
        ch = p["chapter_id"]; src = B.line(B.tidy("Reactions", ch), B.ref(p["old"], ch))
        x = d[W.SETS].find_one({"set_id": p["set_id"]}, {"beyond_ncert": 1})
        d[W.SETS].update_one({"set_id": p["set_id"]}, {"$set": {"status": "published", "beyond_ncert": {**x["beyond_ncert"], "source": src}}, "$unset": {"quarantine": ""}})
        for f, r in rels.items():
            if p["set_id"] in r.get("quarantined", []):
                r["quarantined"].remove(p["set_id"]); r.setdefault("published", []).append(p["set_id"]); break
        d[W.SIDE].insert_one({"set_id": p["set_id"], "chapter_id": ch, "release": REL, "at": now, "restored": "carboxylic acid reactions are in the NMC unit scope", "beyond_source_now": src})
        chs.add(ch); restored.append((p["set_id"], src))
for f, r in rels.items():
    f.write_text(json.dumps(r, indent=1))
for ch in sorted(chs):
    W.refresh_chapter(d, ch)
print(dict(byq)); print(dict(moved)); print(restored)
