"""Phase 99e: production dry runs (b) and (c) of the W10 Match release on the slow-CPU harness (phase98/slowcpu_r1.py: one core,
25% duty cycle ~ a 250m pod), against SCRATCH databases only, never the preview DB.
  (b) today's production: the bootstrap bundle + the phase-98 Match release (/tmp/r99_old, the committed one) already applied
      by the real loader (release.load) -> start the server on the NEW release: sets replace-on-differ, conflicts loaded.
  (c) restart of (b): 0 sets / conflicts / chapters replaced.
Each run also deals 60 solo rounds over the chapters holding the most conflict pairs and checks that no pair shares a deck.
    cd /app/backend && python3 /app/memory/product/phase99/dryrun_99e.py"""
import gzip
import json
import sys
from pathlib import Path

import httpx

sys.path.insert(0, "/app/memory/product/phase98")
sys.path.insert(0, "/app/backend")
import dryrun_r1 as D  # noqa: E402
import slowcpu_r1 as S  # noqa: E402
from features.match import release  # noqa: E402

OLD, NEW = Path("/tmp/r99_old"), release.DIR
OUT: dict = {"duty": S.DUTY}


def _jsonl(p: Path) -> list:
    return [json.loads(ln) for ln in gzip.open(p, "rt", encoding="utf-8") if ln.strip()]


def conflict_checks(db, label: str) -> dict:
    man = json.loads((NEW / "manifest.json").read_text())
    conf = _jsonl(NEW / "conflicts.jsonl.gz")
    live = [c for c in conf if c.get("active")]
    pairs = {frozenset((c["a"], c["b"])) for c in live}
    by_ch: dict = {}
    for c in live:
        by_ch[c["chapter_id"]] = by_ch.get(c["chapter_id"], 0) + 1
    top = sorted(by_ch, key=lambda k: -by_ch[k])[:6]
    bad, decks, sizes = [], 0, {}
    for i in range(60):
        ch, lv = top[i % len(top)], [5, 15, 30, 45, 60, 80][i // len(top) % 6]
        g = {"X-Guest-Id": f"pytest-99e-{label}-{i}"}
        r = httpx.post(D.B + "/match/v1/sessions", json={"chapter_id": ch, "level": lv, "rules_version": "2.0.0"}, headers=g, timeout=30)
        if r.status_code not in (200, 201):
            continue
        deck = r.json()["config"]["deck_set_ids"]
        decks += 1
        sizes.setdefault(lv, set()).add(len(deck))
        bad += [(ch, a, b) for a in deck for b in deck if a < b and frozenset((a, b)) in pairs]
    return {"bundle_conflicts": len(conf), "bundle_active": len(live), "db_conflicts": db["match_conflicts"].count_documents({}),
            "db_active": db["match_conflicts"].count_documents({"active": True}), "bundle_published": man["published_sets"],
            "db_published_jee": db["match_v1_sets"].count_documents({"status": "published", "chapter_id": {"$regex": "^jee-"}}),
            "ledger_release": (db["match_release_state"].find_one({"_id": "state"}) or {}).get("release"), "manifest_release": man["release"],
            "decks_dealt": decks, "deck_sizes_by_level": {k: sorted(v) for k, v in sizes.items()}, "pair_violations": len(bad), "violations_sample": bad[:3]}


def main():
    b = D.DB_NAME + "_scratch_99e_b"
    D.client.drop_database(b)
    OUT["free_before_mb"] = S.free_mb()
    try:
        D.OLD = "/app/backend/data/bundle"  # today's production witcards etc. = the committed bootstrap bundle
        OUT["b_prefill"] = D.prefill_old(D.client[b])
        release.DIR, release.PORTAL = OLD, OLD / "portal.json"  # the phase-98 Match release, applied by the real loader
        OUT["b_prefill_match_old"] = release.load(D.client[b])
        release.DIR, release.PORTAL = NEW, NEW / "portal.json"
        for label in ("b", "c"):
            S.wait_disk()
            r = S.Run(b)
            try:
                OUT[label] = r.wait()
                OUT[label]["checks"] = D.checks(D.client[b], label)
                OUT[label]["conflicts"] = conflict_checks(D.client[b], label)
                st = httpx.get(D.B + "/health/content", timeout=10).json()["match_release"]
                OUT[label]["match_release_full"] = {k: v for k, v in st.items() if k != "progress"}
            finally:
                r.end()
            print(label, json.dumps(OUT[label], default=str)[:1500], flush=True)
    finally:
        D.client.drop_database(b)
        OUT["free_after_mb"] = S.free_mb()
        json.dump(OUT, open("/app/memory/product/phase99/dryrun_99e.json", "w"), indent=1, default=str)


if __name__ == "__main__":
    main()
