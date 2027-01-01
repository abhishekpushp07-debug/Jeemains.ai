"""Phase 143 D ($0, no AI): hand-composed NEET Match sets for the six thin chapters, every tile a verbatim quote of a live NEET
Wit Card of the chapter (source_card_id + source_quote). Conflict pairs by hand for close siblings. Preview release only."""
import json, sys
sys.path.insert(0, "/app/backend")
from pathlib import Path
from features.match import neet134b as W
from features.match.conflicts import CONFLICTS, pair_id
d = W.db(); now = W.now(); REL = "p143-thin-hand"
S = [  # chapter, set id, anchor, card, [(tile, quote)], [conflict anchors in the chapter]
 ("neet-bio-11-biological-classification", "archaebacteria", "Archaebacteria", "wc-bio11-bc-v3-005", [("Live in harsh habitats", "specifically adapted to 'harsh' environments"), ("Halophiles: salty water", "Halophiles live in extremely salty water")], ["Vibrio"]),
 ("neet-bio-11-biological-classification", "methanogens", "Methanogens", "wc-bio11-bc-v3-006", [("Found in cow rumen", "They are naturally present in the rumen (gut) of animals like cows and buffaloes"), ("Need oxygen-free places", "thrive in anaerobic (oxygen-free) environments")], ["Archaebacteria"]),
 ("neet-bio-11-biological-classification", "cyanobacteria", "Cyanobacteria", "wc-bio11-bc-v3-008", [("Also called blue-green algae", "traditionally known as blue-green algae"), ("Photosynthetic autotrophs", "these organisms are photosynthetic autotrophs")], ["Algal bloom", "Euglenoids", "Gonyaulax", "Vibrio"]),
 ("neet-bio-11-structural-organisation-in-animals", "poikilotherms", "Poikilotherms", "wc-bio11-soia-v3-005", [("Cold-blooded animals", "Frogs are classified as cold-blooded animals or poikilotherms"), ("No constant body temperature", "lack a physiological mechanism to maintain a constant internal body temperature")], []),
 ("neet-bio-11-structural-organisation-in-animals", "hibernation", "Hibernation", "wc-bio11-soia-v3-009", [("Deep sleep in peak winter", "In peak winter, when temperatures drop below the frog's tolerance level, it enters a state of deep sleep called hibernation"), ("Prevents frozen body fluids", "near-freezing temperatures would freeze their body fluids")], ["Poikilotherms"]),
 ("neet-bio-11-structural-organisation-in-animals", "camouflage", "Camouflage", "wc-bio11-soia-v3-006", [("Skin colour changes", "alter their skin pigmentation"), ("A primary defence", "serves as a primary defense")], []),
 ("neet-bio-12-biotechnology-and-its-applications", "explant", "Explant", "wc-bio12-baia-v3-003", [("Tissue taken from donor", "any tissue or organ taken out from a donor plant"), ("Leaf piece or apical bud", "such as a piece of a leaf, an apical bud")], []),
 ("neet-bio-12-biotechnology-and-its-applications", "nutrient-medium", "Nutrient medium", "wc-bio12-baia-v3-004", [("Sucrose as carbon source", "a carbon source, usually sucrose"), ("Supplies the energy", "which provides the energy")], ["Explant"]),
 ("neet-bio-12-biotechnology-and-its-applications", "micropropagation", "Micro-propagation", "wc-bio12-baia-v3-006", [("Relies on totipotency", "This technique relies on totipotency"), ("Sterile test-tube growth", "kept in test tubes under sterile conditions")], ["Explant", "Nutrient medium"]),
 ("neet-bio-12-organisms-and-populations", "sex-ratio", "Sex ratio", "wc-bio12-oap-v3-012", [("Not for one organism", "cannot be applied to a single organism"), ("A population attribute", "Sex ratio is a fundamental attribute of a population")], ["Per capita rate", "Age distribution"]),
 ("neet-bio-12-organisms-and-populations", "bell-pyramid", "Bell-shaped pyramid", "wc-bio12-oap-v3-020", [("Stable population", "the population is said to be stable"), ("Birth ≈ death rate", "When the birth rate and death rate are roughly in equilibrium")], ["Age distribution", "Sex ratio"]),
 ("neet-bio-12-organisms-and-populations", "density", "Population density (N)", "wc-bio12-oap-v3-022", [("Measure of population size", "Population size, technically called population density (N)"), ("Count not always practical", "'total number' is the most intuitive measure, it is not always the most practical")], ["Per capita rate", "Sex ratio"]),
 ("neet-phy-11-mechanical-properties-of-solids", "restoring-force", "Restoring force", "wc-phy11-mpos-v3-004", [("Internal reaction of atoms", "This collective internal reaction is the restoring force"), ("Returns atoms to equilibrium", "The atoms exert forces on each other to regain their equilibrium positions")], ["Stress"]),
 ("neet-phy-11-mechanical-properties-of-solids", "compressive", "Compressive stress", "wc-phy11-mpos-v3-008", [("Opposite forces push inward", "two equal and opposite forces are applied towards each other"), ("Body undergoes compression", "the body undergoes compression")], ["Stress", "Bulk Modulus"]),
 ("neet-phy-11-mechanical-properties-of-solids", "shear-strain", "Shearing strain", "wc-phy11-mpos-v3-010", [("Ratio Δx / L", "the ratio of this displacement Δx to the transverse length L"), ("Faces shift laterally", "the opposite faces undergo a relative lateral displacement")], ["Shear Modulus G"]),
 ("neet-phy-11-motion-in-a-straight-line", "point-object", "Point object", "wc-phy11-miasl-v3-001", [("Length insignificant", "its length may be insignificant"), ("Tracks overall translation", "to track its overall translation")], []),
 ("neet-phy-11-motion-in-a-straight-line", "kinematics", "Kinematics", "wc-phy11-miasl-v3-002", [("Describes motion only", "provides a language to describe motion"), ("Ignores causes of motion", "kinematics does not concern")], []),
 ("neet-phy-11-motion-in-a-straight-line", "secant-slope", "Secant slope (x-t)", "wc-phy11-miasl-v3-004", [("Gives average velocity", "To find the average velocity between two times t1 and t2"), ("Line through P1 and P2", "a straight line (a secant) through these two points (P1 and P2)")], ["Average speed", "vavg ≥ |v⃗avg|"]),
]
out, pairs = [], 0
for ch, slug, anchor, cid, tiles, conf in S:
    card = d.witcards.find_one({"id": cid}, {"_id": 0})
    blob = json.dumps(card, ensure_ascii=False, default=str)
    assert card and ch in card["links"] and "NEET" in card["exams"] and not card.get("hidden"), cid
    assert len(anchor) <= 24 and all(len(t) <= 28 and q in blob for t, q in tiles), (slug, [(t, len(t), q in blob) for t, q in tiles])
    sub = d.match_v1_sets.find_one({"chapter_id": ch, "status": "published"}, {"subject": 1})["subject"]
    sid = f"mf-neetp143-{ch.split('-', 2)[2][:20]}-{slug}"
    doc = {"set_id": sid, "chapter_id": ch, "subject": sub, "exams": ["NEET"], "kind": "concept",
           "anchor": {"text": anchor, "level": 30, "why": card["title"]}, "level": 30, "level_reason": "direct NCERT line",
           "fact_pool": [{"fact_id": f"{sid}.f{i + 1}", "text": t, "peek": q, "level": 30, "level_reason": "direct NCERT line", "type": "other",
                          "source_quote": q, "source_card_id": cid, "verify": {"ok": True, "by": "p143 hand review ($0)", "at": now}} for i, (t, q) in enumerate(tiles)],
           "lookalike_key": None, "trap_key": None, "source_card_ids": [cid], "source_quotes": [q for _, q in tiles], "version": 1, "status": "published",
           "owner": "mf", "learned_line": card["title"], "imported_at": now, "batch_id": REL}
    assert not d.match_v1_sets.find_one({"chapter_id": ch, "status": "published", "anchor.text": anchor}), anchor
    d.match_v1_sets.replace_one({"set_id": sid}, doc, upsert=True); out.append(sid)
    for a in conf:
        o = d.match_v1_sets.find_one({"chapter_id": ch, "status": {"$in": ["published"]}, "anchor.text": a}, {"set_id": 1}) or next((x for x in out if x.endswith(a.lower().replace(' ', '-'))), None)
        oid = o["set_id"] if isinstance(o, dict) else o
        assert oid, (slug, a)
        x, y = sorted((sid, oid))
        d[CONFLICTS].update_one({"pair_id": pair_id(x, y)}, {"$set": {"pair_id": pair_id(x, y), "chapter_id": ch, "a": x, "b": y, "active": True},
                                 "$addToSet": {"reasons": "p143 hand: close sibling, never in one round", "sources": "p143:hand"}, "$setOnInsert": {"at": now}}, upsert=True)
        pairs += 1
rel = Path("/app/memory/product/phase139/work/p143/release.json")
rel.write_text(json.dumps({"release": REL, "published": out, "quarantined": [], "pending": []}, indent=1))
for ch in sorted({s[0] for s in S}):
    W.refresh_chapter(d, ch)
print(len(out), "sets", pairs, "hand pairs")
