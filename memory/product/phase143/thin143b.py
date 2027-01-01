"""Phase 143 D ($0, no AI): hand-composed NEET Match sets for the six thin chapters, every tile a verbatim quote of a live NEET
Wit Card of the chapter (source_card_id + source_quote). Conflict pairs by hand for close siblings. Preview release only."""
import json, sys
sys.path.insert(0, "/app/backend")
from pathlib import Path
from features.match import neet134b as W
from features.match.conflicts import CONFLICTS, pair_id
d = W.db(); now = W.now(); REL = "p143-thin-hand"  # iteration_156: 3 tissue-culture sets out of NMC 2026 -> replaced
Q = {"mf-neetp143-12-biotechnology-and-explant", "mf-neetp143-12-biotechnology-and-nutrient-medium", "mf-neetp143-12-biotechnology-and-micropropagation"}
for q in Q:  # plant tissue culture sat in 'Strategies for Enhancement in Food Production', removed from rationalised NCERT; not in NMC 2026 Biotech applications
    r = d.match_v1_sets.update_one({"set_id": q, "status": "published"}, {"$set": {"status": "quarantined", "quarantine": {"why": "outside NMC 2026: plant tissue culture is from the chapter removed in rationalised NCERT (iteration_156)", "by": "p143 hand review ($0)", "at": now}}})
    assert r.modified_count == 1, q
S = [
 ("neet-bio-12-biotechnology-and-its-applications", "cry-genes", "Cry genes", "wc-bio12-baia-v3-024", [("Code for Bt toxin proteins", "The proteins responsible for Bt toxicity are encoded by genes collectively called 'cry' genes"), ("From Bacillus thuringiensis", "These genes are isolated from Bacillus thuringiensis")], ["Bt protoxin"]),
 ("neet-bio-12-biotechnology-and-its-applications", "biopiracy", "Biopiracy", "wc-bio12-baia-v3-058", [("Using bio-resources unpaid", "exploiting bio-resources without legal authorization or compensatory payment"), ("By multinational companies", "Biopiracy involves multinational companies")], ["GEAC"]),
 ("neet-bio-12-biotechnology-and-its-applications", "disease-models", "Disease-model animals", "wc-bio12-baia-v3-053", [("Carry human disease genes", "By inserting human disease-causing genes into these animals"), ("Cystic fibrosis studied", "conditions like cancer, cystic fibrosis")], ["Transgenic animals"]),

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
old = json.loads(rel.read_text())
rel.write_text(json.dumps({"release": REL, "published": [x for x in old["published"] if x not in Q] + out, "quarantined": sorted(Q), "pending": []}, indent=1))
for ch in sorted({s[0] for s in S}):
    W.refresh_chapter(d, ch)
print(len(out), "sets", pairs, "hand pairs")
