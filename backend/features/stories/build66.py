"""Phase 66: the Stories rings, built ONLY from live, verified Wit Cards ($0, no AI writing). One command, idempotent:

    cd /app/backend && python -m features.stories.build66 [--dry-run]

Per Home ring (JEE Physics / Chemistry / Maths, NEET Physics / Chemistry / Botany / Zoology x Class 11 / 12):
  candidates = live, non-retired cards of the ring's exam linked to one of the ring's syllabus chapters, whose title (<= 60) and
  gist (<= 220) fit a slide as they are and carry no raw LaTeX; a formula slide uses the card's checked `formula` (pre-rendered to
  SVG by the Phase 34 importer); fact-led rings (NEET Botany / Zoology) and formula-less cards use title + gist verbatim.
  rank = "Asked in" link > stars (Important count) > has a formula; picked round-robin across chapters in syllabus order with a
  per-chapter cap (15 % of the target 40), then laid out by chapter (syllabus order) and section order.
Each ring is written as a deterministic story.v1 file and goes through the Phase 34 importer (checker, SVG render, new version only
when the file changed - an unchanged ring is "unchanged"). A retired card drops out on the next build; saved seen-state resolves
through the card's alias in /api/stories/seen/me. Postgate re-runs it after content changes."""
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

from features.stories.check import TEXT_MAX, TITLE_MAX, chapters as backbone_chapters
from features.stories.importer import bundle, import_file
from features.stories import hidelist

OUT = Path("/app/content_kit/stories/live")
SYL = Path(__file__).resolve().parents[2] / "data" / "syllabus"
TARGET, MIN, MAX = 40, 30, 60
CAP = math.ceil(0.15 * TARGET)  # 6 of 40 = 15 % (Q-6602 plan); the must is 25 %
FACT_LED = {("NEET", "Botany"), ("NEET", "Zoology")}
RAW_TEX = re.compile(r"\\[a-zA-Z]+|\$|\^\{|_\{")
RINGS = [("JEE", s, c) for s in ("Physics", "Chemistry", "Maths") for c in (11, 12)] + \
        [("NEET", s, c) for s in ("Physics", "Chemistry", "Botany", "Zoology") for c in (11, 12)]
SYL_SUBJECT = {"Maths": "Mathematics", "Botany": "Biology", "Zoology": "Biology"}


def ring_chapters(exam: str, subject: str, cls: int) -> list:
    """[(chapter id, name, [subtopic ids in section order])] in syllabus order."""
    s = json.load(open(SYL / f"{exam.lower()}.json"))
    out = []
    for sub in s["subjects"]:
        if sub["name"] != SYL_SUBJECT.get(subject, subject):
            continue
        groups = [g for g in sub.get("groups", []) if g["name"] == subject] if sub.get("groups") else [sub]
        for g in groups:
            for c in g["classes"]:
                if c["name"] != f"Class {cls}":
                    continue
                for ch in sorted(c["chapters"], key=lambda x: x.get("order", 0)):
                    out.append((ch["id"], ch["name"], [t["id"] for t in ch.get("subtopics") or []]))
    return out


def _asked(c: dict) -> str | None:
    labs = [a.get("label") for a in c.get("asked_in") or [] if a.get("label")]
    if not labs:
        return None
    yr = lambda s: max([int(y) for y in re.findall(r"(?:19|20)\d\d", s)] or [0])  # noqa: E731
    return "Asked in " + sorted(labs, key=lambda s: (-yr(s), s))[0]


def build(db, dry_run: bool = False) -> list:
    W = db["witcards"]
    stars = Counter(i for m in db["witcard_marks"].find({}, {"fav_cards": 1}) for i in (m.get("fav_cards") or []))
    OUT.mkdir(parents=True, exist_ok=True)
    report = []
    for exam, subject, cls in RINGS:
        chs = ring_chapters(exam, subject, cls)
        names = backbone_chapters(exam, subject, cls)  # the checker's chapter names (lowercase) -> id
        fact_led = (exam, subject) in FACT_LED
        per = {}
        for order, (cid, cname, subs) in enumerate(chs):
            if cname.lower() not in names:
                continue
            pool = []
            for c in W.find({"links": cid, "exams": exam, "hidden": {"$ne": True}, "alias_of": {"$exists": False}},
                            {"_id": 0, "id": 1, "title": 1, "gist": 1, "formula": 1, "asked_in": 1, "beyond_ncert": 1, "subtopic_id": 1, "chapter_id": 1}):
                t, g = str(c.get("title") or "").strip(), str(c.get("gist") or "").strip()
                if not t or not g or len(t) > TITLE_MAX or len(g) > TEXT_MAX or RAW_TEX.search(t) or RAW_TEX.search(g):
                    continue
                fx = str(c.get("formula") or "").strip()
                formula = None if fact_led or not fx or len(fx) > 160 else fx
                sec = subs.index(c["subtopic_id"]) if c.get("subtopic_id") in subs else len(subs)
                rank = (0 if c.get("asked_in") else 1, -stars.get(c["id"], 0), 0 if formula else 1, c["id"])
                pool.append({"rank": rank, "order": order, "sec": sec, "card": c, "title": t, "text": g, "latex": formula, "cname": cname, "cid": cid})
            per[cid] = sorted(pool, key=lambda x: x["rank"])
        rid = f"{exam.lower()}-{subject.lower()}-{cls}"
        hidden = hidelist.blocked(db, rid)  # root: content hide decisions survive every rebuild (story_hide)
        for cid in per:  # a hidden slide leaves the pool before picking, so the next card of that chapter takes its place
            per[cid] = [x for x in per[cid] if not hidelist.keep_out(hidden.get(x["card"]["id"]), hidelist.text_hash(x["title"], x["text"], x["latex"]))]
        picked, rnd = [], 0
        while len(picked) < TARGET and rnd < CAP:
            got = False
            for cid, _, _ in chs:
                if len(picked) >= TARGET:
                    break
                if rnd < len(per.get(cid, [])):
                    picked.append(per[cid][rnd]); got = True
            if not got:
                break
            rnd += 1
        seen_cards = set()
        slides = []
        for x in sorted(picked, key=lambda x: (x["order"], x["sec"], x["card"]["id"])):
            c = x["card"]
            if c["id"] in seen_cards:
                continue
            seen_cards.add(c["id"])
            s = {"id": c["id"], "kind": "formula" if x["latex"] else "fact", "title": x["title"], "text": x["text"], "chapter": x["cname"],
                 "card_id": c["id"], "card_chapter": x["cid"]}
            if x["latex"]:
                s["latex"] = x["latex"]
            a = _asked(c)
            if a:
                s["asked_in"] = a
            if c.get("beyond_ncert"):
                s["beyond_ncert"] = True
            slides.append(s)
        doc = {"format": "story.v1", "exam": exam, "subject": subject, "class": cls, "slides": slides}
        path = OUT / f"{rid}.json"
        path.write_text(json.dumps(doc, ensure_ascii=False, indent=1, sort_keys=True))
        share = Counter(s["chapter"] for s in slides)
        top = share.most_common(1)[0] if share else ("-", 0)
        row = {"ring": rid, "slides": len(slides), "formula": sum(1 for s in slides if s["kind"] == "formula"),
               "asked": sum(1 for s in slides if s.get("asked_in")), "beyond": sum(1 for s in slides if s.get("beyond_ncert")),
               "chapters": len(share), "top_chapter": top[0], "top_share": round(top[1] / max(1, len(slides)), 3)}
        if len(slides) < MIN:
            row["status"] = f"not built: only {len(slides)} slides (< {MIN})"
        else:
            r = import_file(db, path, dry_run)
            row["status"], row["version"] = r["status"], r.get("version")
            if r.get("flagged"):
                row["flagged"] = [(f["id"], f["problems"][:1]) for f in r["flagged"]]
        report.append(row)
    if not dry_run and any(r["status"] == "imported" for r in report):
        bundle(db)
    return report


def main(argv=None) -> int:
    from pymongo import MongoClient
    from core.config import DB_NAME, MONGO_URL
    db = MongoClient(MONGO_URL)[DB_NAME]
    db["story_rings"].create_index("key", unique=True)
    rep = build(db, "--dry-run" in (argv or sys.argv[1:]))
    for r in rep:
        print(json.dumps(r, ensure_ascii=False))
    changed = sum(1 for r in rep if r["status"] in ("imported", "would import"))
    print(f"STORIES-BUILD {len(rep)} rings, {changed} changed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
