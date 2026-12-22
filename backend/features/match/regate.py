"""Phase 92 (root 21 Dec, W3 sheet review): $0 re-gate of every stored Match set - glyph whitelist repair, then the new lint
(mixed subscripts incl. plain-letter, abbreviations, unsafe glyphs). Changed sets go back through the phase 91 importer; a set left
with too few facts is retired with a reason. Report -> phase92/regate_report.json."""
import collections
import re
import json

from features.match import importer, lint
from features.match.store import SETS, now, refresh_chapter, sync_db

MIN = {"question": 1}
PILOT = {"md", "mq", "m3"}


def regate(db=None) -> dict:
    db = db if db is not None else sync_db()
    rep = {"at": now(), "checked": 0, "repaired_tiles": [], "dropped_facts": [], "retired": [], "reimported": 0, "rejected": []}
    by_owner = collections.defaultdict(list)
    for x in db[SETS].find({"status": "published"}, {"_id": 0}):
        rep["checked"] += 1
        y, changed = json.loads(json.dumps(x)), False
        bad_anchor = [k for k in lint.fact_flags(lint.glyph_safe(y["anchor"]["text"])) if k in ("unsafe_glyph", "mixed_subscript")]
        if bad_anchor:
            db[SETS].update_one({"set_id": y["set_id"]}, {"$set": {"status": "retired", "retire_reason": f"regate 21 Dec: anchor {bad_anchor}"}})
            rep["retired"].append(y["set_id"])
            continue
        a = lint.glyph_safe(y["anchor"]["text"])
        if a != y["anchor"]["text"]:
            rep["repaired_tiles"].append([y["set_id"], y["anchor"]["text"], a])
            y["anchor"]["text"], changed = a, True
        keep = []
        for f in y["fact_pool"]:
            g = lint.glyph_safe(f["text"])
            if g != f["text"]:
                rep["repaired_tiles"].append([y["set_id"], f["text"], g])
                f["text"], changed = g, True
            fl = [k for k in lint.fact_flags(f["text"]) if not (k == "label_tile" and y["kind"] == "question")]
            if fl:
                rep["dropped_facts"].append([y["set_id"], f["text"], fl])
                changed = True
                continue
            keep.append(f)
        if not changed:
            continue
        if len(keep) < MIN.get(y["kind"], 2):
            db[SETS].update_one({"set_id": y["set_id"]}, {"$set": {"status": "retired", "retire_reason": "regate 21 Dec: too few facts after the glyph/subscript/abbrev lint"}})
            rep["retired"].append(y["set_id"])
            continue
        y["fact_pool"], y["source_quotes"] = keep, [f["source_quote"] for f in keep]
        y.pop("imported_at", None), y.pop("batch_id", None)
        by_owner[y["owner"]].append(y)
    for owner, xs in by_owner.items():
        r = importer.import_batch(xs, owner, db=db, reason="regate 21 Dec: glyph whitelist + subscript/abbrev lint ($0)")
        rep["reimported"] += r["imported"]
        rep["rejected"] += r["rejected"]
        for j in r["rejected"]:  # the old version must not stay live with the flaw the importer just refused
            db[SETS].update_one({"set_id": j["set_id"]}, {"$set": {"status": "retired", "retire_reason": f"regate 21 Dec: {j['reasons']}"}})
            rep["retired"].append(j["set_id"])
    for ch in {x["chapter_id"] for x in db[SETS].find({}, {"chapter_id": 1})}:
        refresh_chapter(db, ch)
    db["match_import_log"].insert_one(dict(rep, kind="regate"))
    rep.pop("_id", None)
    return rep


if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv("/app/backend/.env")
    r = regate()
    json.dump(r, open("/app/memory/product/phase92/regate_report.json", "w"), ensure_ascii=False, indent=1)
    print(json.dumps({k: (len(v) if isinstance(v, list) else v) for k, v in r.items()}), json.dumps(r["repaired_tiles"][:8], ensure_ascii=False), json.dumps(r["dropped_facts"][:8], ensure_ascii=False))


# ---------------------------------------------------------------- root 21 Dec (Gravitation sheet): notation fixes 1-4
Q0 = """Each item is a Match tile from a JEE Physics/Chemistry chapter, after a notation repair (brackets added to a denominator).
For each, answer "correct": is the tile, read literally as written, correct standard NCERT/JEE science? Return JSON only:
{"tiles": [{"i": <index>, "correct": bool, "why": "<= 12 words"}]}"""


def _rf_stem(db, y: dict) -> str | None:
    """The question anchor rebuilt from its Rapid Fire prompt: a blank as "__" or a stem ending with "?", trimmed to fit a tile."""
    from features.match import tilefit
    from features.match.factory import TRIM
    for qid in y.get("source_question_ids") or []:
        q = db["content_cards"].find_one({"id": qid}, {"_id": 0, "prompt": 1})
        stem = re.sub(r"_{3,}|…{1,}|\.{3,}", "__", ((q or {}).get("prompt") or "").strip())
        if stem and not lint.QBLANK(stem):  # "Action-reaction forces act on" -> "... act on __"; "Venturimeter measures:" -> "Venturimeter measures __"
            stem = stem.rstrip(" :") + " __"
        for rx, w in TRIM:
            if tilefit.fits(stem):
                break
            stem = rx.sub(w, stem).strip()
        stem = stem[:1].upper() + stem[1:]
        if stem and lint.QBLANK(stem) and tilefit.fits(stem) and not lint.anchor_flags(stem):
            return stem
    for stem in (y["anchor"]["text"].rstrip(" :") + " __", y["anchor"]["text"].rstrip(" :") + "?"):  # stored (trimmed) anchor: its blank, else a "?"
        if tilefit.fits(stem) and not lint.anchor_flags(stem):
            return stem
    return None


Q0P = """Each item is a Match FACT tile shown under its ANCHOR (a JEE/NEET chapter; question anchors carry the answer as the fact).
For each item answer: "correct" - is the fact correct as standard NCERT/JEE science AS WRITTEN, independent of any source wording
(NO if it overstates or drops a needed condition, e.g. "(Always)" on momentum conservation without "no external force")?
"teaches" - does it teach something beyond restating the anchor (NO for a pure algebra rearrangement / substitution of the anchor;
always YES for a question's answer)? Return JSON only: {"items": [{"i": <index>, "correct": bool, "teaches": bool, "why": "<= 12 words"}]}"""
Q0P_BUCKET = "match-q0-pilot"


def q0_pilot(db=None, only: list | None = None) -> dict:
    """root 21 Dec: the W1 pilot sets never had q0 - one Pro pass (q0 + q3 teaches) over every published pilot fact, bucket
    match-q0-pilot ($0.60). A "no" drops the fact (the set retires below its minimum); the card goes to card_review."""
    from features.match.pilot import PRO, PRO_PARAMS, _json
    from features.witcards.engine.core import Run
    db = db if db is not None else sync_db()
    rep = {"at": now(), "facts": 0, "calls": 0, "dropped": [], "card_review": [], "retired": [], "reimported": 0, "rejected": []}
    by_owner = collections.defaultdict(list)
    for ch in sorted({x["chapter_id"] for x in db[SETS].find({"status": "published", "owner": {"$in": sorted(PILOT)}}, {"chapter_id": 1})}):
        xs = [x for x in db[SETS].find({"chapter_id": ch, "status": "published", "owner": {"$in": sorted(PILOT)}}, {"_id": 0}) if only is None or x["set_id"] in only]
        if not xs:
            continue
        items = [(x, f) for x in xs for f in x["fact_pool"]]
        rep["facts"] += len(items)
        run = Run(f"q0pilot:{ch}", 0.30, Q0P_BUCKET)
        bad = set()
        for i in range(0, len(items), 40):
            part = items[i:i + 40]
            body = [{"i": k, "anchor": x["anchor"]["text"], "kind": x["kind"], "fact": f["text"]} for k, (x, f) in enumerate(part)]
            r = _json(run.ai("text", *PRO, "Reply with JSON only.", Q0P + "\n\nCHAPTER: " + ch + "\n" + json.dumps(body, ensure_ascii=False), est=0.04, params=PRO_PARAMS))
            rep["calls"] += 1
            got = {v.get("i"): v for v in (r or {}).get("items") or []}
            for k, (x, f) in enumerate(part):
                v = got.get(k)
                if v is None:
                    continue  # no verdict: keep (never drop on a missing answer)
                if not v.get("correct") or (x["kind"] != "question" and not v.get("teaches")):
                    bad.add((x["set_id"], f["fact_id"]))
                    rep["dropped"].append([x["set_id"], f["text"], "correct" if not v.get("correct") else "teaches", v.get("why") or ""])
                    if not v.get("correct"):
                        rep["card_review"].append({"card": f.get("source_card_id") or (x.get("source_card_ids") or [None])[0], "set": x["set_id"], "fact": f["text"], "why": v.get("why") or ""})
        for x in xs:
            keep = [f for f in x["fact_pool"] if (x["set_id"], f["fact_id"]) not in bad]
            if len(keep) == len(x["fact_pool"]):
                continue
            if len(keep) < MIN.get(x["kind"], 2):
                db[SETS].update_one({"set_id": x["set_id"]}, {"$set": {"status": "retired", "retire_reason": "q0 pilot 21 Dec: too few correct facts"}})
                rep["retired"].append(x["set_id"])
                continue
            y = json.loads(json.dumps(x))
            y["fact_pool"], y["source_quotes"] = keep, [f["source_quote"] for f in keep if f.get("source_quote")]
            y.pop("imported_at", None), y.pop("batch_id", None)
            by_owner[y["owner"]].append(y)
    for owner, xs in by_owner.items():
        r = importer.import_batch(xs, owner, db=db, reason="q0 pilot 21 Dec: facts failing q0/q3 dropped")
        rep["reimported"] += r["imported"]
        rep["rejected"] += r["rejected"]
    for ch in {x["chapter_id"] for x in db[SETS].find({}, {"chapter_id": 1})}:
        refresh_chapter(db, ch)
    db["match_import_log"].insert_one(dict(rep, kind="q0_pilot"))
    rep.pop("_id", None)
    return rep


def regate_notation(db=None, paid: bool = True) -> dict:
    from features.match import tilefit
    """$0: plain-subscript dots (1), denominator brackets + redundant brackets (2), chapter symbol canon (3), ᶿ -> ° (4).
    A tile whose literal meaning changed (a bracketed denominator) gets one q0 re-verify call per chapter (paid, cached)."""
    from features.match.factory import BUCKET, booked
    from features.match.pilot import PRO, PRO_PARAMS, _json
    from features.witcards.engine.core import Run
    db = db if db is not None else sync_db()
    rep = {"at": now(), "checked": 0, "fix1_dots": 0, "fix2_denominator": 0, "fix2_brackets": 0, "fix3_canon": 0, "fix4_degree": 0,
           "fix9_soft_hyphen": 0, "fit_dropped": [],
           "fix5_underscore": 0, "fix6_mixed_family": 0, "fix7_case": 0, "fix8_question_blank": 0, "question_blank_unrepaired": [],
           "tiles_changed": [], "q0_dropped": [], "q0_calls": 0, "plain_word_dropped": [], "retired": [], "reimported": 0, "rejected": []}
    by_owner = collections.defaultdict(list)
    for ch in sorted({x["chapter_id"] for x in db[SETS].find({"status": "published"}, {"chapter_id": 1})}):
        xs = list(db[SETS].find({"chapter_id": ch, "status": "published"}, {"_id": 0}))
        rep["checked"] += len(xs)
        canon = lint.chapter_canon([lint.glyph_safe(t) for x in xs for t in [x["anchor"]["text"]] + [f["text"] for f in x["fact_pool"]]])
        work, meaning = [], []
        for x in xs:
            y, changed = json.loads(json.dumps(x)), False
            if y["kind"] == "question" and not lint.QBLANK(y["anchor"]["text"]):  # root 21 Dec: repair from the original Rapid Fire stem
                stem = _rf_stem(db, y)
                if stem:
                    rep["tiles_changed"].append([y["set_id"], y["anchor"]["text"], stem])
                    y["anchor"]["text"], changed = stem, True
                    rep["fix8_question_blank"] += 1
                else:
                    rep["question_blank_unrepaired"].append([y["set_id"], y["anchor"]["text"]])
                    y["anchor"]["_drop"], changed = True, True
            for tile in [y["anchor"]] + y["fact_pool"]:
                t = tile["text"]
                n, words, mc = lint.notation(t, canon)
                if words:
                    rep["plain_word_dropped"].append([y["set_id"], t, words])
                    tile["_drop"] = True
                    changed = True
                    continue
                c = lint.dot_components(n)
                if not tilefit.fits(c):  # root 21 Dec: no tile below 12px at 340 - one that cannot fit even with soft hyphens is dropped
                    rep["fit_dropped"].append([y["set_id"], y["owner"], "anchor" if tile is y["anchor"] else "fact", c.replace("\u00ad", "")])
                    tile["_drop"], changed = True, True
                    continue
                if c == t:
                    continue
                rep["fix9_soft_hyphen"] += "\u00ad" in c and "\u00ad" not in t
                rep["fix1_dots"] += c.count("·") > t.count("·")
                rep["fix2_denominator"] += mc
                rep["fix2_brackets"] += bool(re.search(r"\([^()]*\)/", t)) and not re.search(r"\([^()]*\)/", c)
                rep["fix3_canon"] += lint.glyph_safe(canon(lint.glyph_safe(t))) != lint.glyph_safe(t)
                rep["fix4_degree"] += "°" in c and "°" not in t
                rep["fix5_underscore"] += bool(lint.UNDERSCORE.search(t)) and not lint.UNDERSCORE.search(c)
                rep["fix6_mixed_family"] += lint.mixed_subscript(t) and not lint.mixed_subscript(c)
                rep["fix7_case"] += canon.case(lint.glyph_safe(t))
                rep["tiles_changed"].append([y["set_id"], t, c])
                tile["text"], changed = c, True
                if mc:
                    meaning.append((y, tile, t))
            if changed:
                work.append(y)
        if meaning and paid:
            run = Run(f"matchfac:{ch}", booked(db, [ch], "") + 0.06, BUCKET)
            r = _json(run.ai("text", *PRO, "Reply with JSON only.", Q0 + "\n\n" + json.dumps([{"i": i, "tile": tl["text"]} for i, (_, tl, _o) in enumerate(meaning)], ensure_ascii=False),
                             est=0.03, params=PRO_PARAMS))
            rep["q0_calls"] += 1
            ok = {v.get("i"): bool(v.get("correct")) for v in (r or {}).get("tiles") or []}
            for i, (y, tl, orig) in enumerate(meaning):
                if not ok.get(i):
                    if y["owner"] in PILOT:  # REQ: pilot sets are never lost to a repair - keep the original wording, root reviews it
                        tl["text"] = orig
                        rep.setdefault("pilot_kept_for_review", []).append([y["set_id"], orig])
                        continue
                    tl["_drop"] = True
                    rep["q0_dropped"].append([y["set_id"], tl["text"]])
        elif meaning:
            for y, tl, orig in meaning:
                tl["text"] = orig if y["owner"] in PILOT else tl["text"]
                tl["_drop"] = y["owner"] not in PILOT
        for y in work:
            if y["anchor"].pop("_drop", False):
                db[SETS].update_one({"set_id": y["set_id"]}, {"$set": {"status": "retired", "retire_reason": "regate 21 Dec notation: anchor failed q0 / plain_word"}})
                rep["retired"].append(y["set_id"])
                continue
            keep = [f for f in y["fact_pool"] if not f.pop("_drop", False)]
            if len(keep) < MIN.get(y["kind"], 2):
                db[SETS].update_one({"set_id": y["set_id"]}, {"$set": {"status": "retired", "retire_reason": "regate 21 Dec notation: too few facts"}})
                rep["retired"].append(y["set_id"])
                continue
            y["fact_pool"], y["source_quotes"] = keep, [f["source_quote"] for f in keep]
            y.pop("imported_at", None), y.pop("batch_id", None)
            by_owner[y["owner"]].append(y)
    for owner, xs in by_owner.items():
        r = importer.import_batch(xs, owner, db=db, reason="regate 21 Dec: notation fixes 1-4 (dots, brackets, chapter symbols, °)")
        rep["reimported"] += r["imported"]
        rep["rejected"] += r["rejected"]
        for j in r["rejected"]:
            db[SETS].update_one({"set_id": j["set_id"]}, {"$set": {"status": "retired", "retire_reason": f"regate 21 Dec notation: {j['reasons']}"}})
            rep["retired"].append(j["set_id"])
    for ch in {x["chapter_id"] for x in db[SETS].find({}, {"chapter_id": 1})}:
        refresh_chapter(db, ch)
    db["match_import_log"].insert_one(dict(rep, kind="regate_notation"))
    rep.pop("_id", None)
    return rep


VEC_CLAIM = re.compile(r"\bvector\b|\bnot constant\b|\bdirection\b|\bchanges? direction\b", re.I)


def vector_canon(db=None, dry: bool = False) -> dict:
    """phase 93 (specialist note, LoM "System p: Vector sum"): chapter canon for vectors, $0. In a set whose anchor writes a symbol with
    the vector arrow (p⃗), a fact that makes a VECTOR claim about that symbol (a vector sum, "not constant", a direction) writes it with
    the arrow too. Scalar / magnitude facts (Δp = 2mv, 1-D sums) keep the plain symbol. Quotes stay verbatim; meaning-preserving."""
    db = db if db is not None else sync_db()
    changed, by_owner = [], {}
    for x in db[SETS].find({"status": "published", "subject": "Physics"}, {"_id": 0}):
        vecs = set(re.findall(r"([A-Za-z])[\u20d7\u0302]", x["anchor"]["text"]))  # p⃗ or its unit vector p̂: p is a vector of this set
        hit = False
        for f in x["fact_pool"]:
            t = f["text"]
            if not vecs or not VEC_CLAIM.search(t.replace("\u00ad", "")):
                continue
            n = re.sub(r"(?<![A-Za-zΔ])([A-Za-z])(?![A-Za-z\u20d7\u0302ₐ-ₜᵢ-ᵥ₀-₉])", lambda m: m.group(1) + "\u20d7" if m.group(1) in vecs and not (m.group(1) in "aA" and re.match(r"\s+[A-Za-z]{2,}", t[m.end():])) else m.group(1), t)  # "a vector": the article
            if n != t:
                changed.append({"set_id": x["set_id"], "fact_id": f["fact_id"], "from": t, "to": n, "anchor": x["anchor"]["text"]})
                f["text"] = n
                hit = True
        if hit:
            by_owner.setdefault(x["set_id"].split("-", 1)[0], []).append(x)
    rep = {"changed": changed}
    if not dry:
        rep["import"] = {o: {k: v for k, v in importer.import_batch(xs, o, db=db, reason="phase 93 vector canon ($0): vector claims write the arrow").items() if k in ("imported", "rejected", "status")}
                         for o, xs in by_owner.items()}
    return rep


def circle_regate(db=None, dry: bool = False) -> dict:
    """phase 94b ($0): anchors that miss the app's circle at 340 (tilefit.circle_fits, the port of tileText.ts) get the notation-only
    tightening (lint.circle_tighten) when that alone makes them fit. Everything else stays a soft misfit (the app draws a rounded square)."""
    from features.match import tilefit
    db = db if db is not None else sync_db()
    changed, by_owner, left = [], {}, []
    for x in db[SETS].find({"status": "published"}, {"_id": 0}):
        a = x["anchor"]["text"]
        if tilefit.circle_fits(a):
            continue
        n = lint.circle_tighten(a)
        if n != a and tilefit.circle_fits(n) and tilefit.fits(n):
            changed.append({"set_id": x["set_id"], "from": a, "to": n})
            x["anchor"]["text"] = n
            by_owner.setdefault(x["set_id"].split("-", 1)[0], []).append(x)
        else:
            left.append({"set_id": x["set_id"], "chapter_id": x["chapter_id"], "text": a})
    rep = {"misfits_before": len(changed) + len(left), "fixed_at_0": changed, "misfits_left": len(left), "left": left}
    if not dry:
        rep["import"] = {o: {k: v for k, v in importer.import_batch(xs, o, db=db, reason="phase 94b circle-fit ($0 notation-only tightening)").items() if k in ("imported", "rejected", "status")}
                         for o, xs in by_owner.items()}
    return rep


def glue_regate(db=None, dry: bool = False) -> dict:
    """root 21 Dec ($0, format only - no q0): word subscripts written plain get brackets (lint.unglue: P(output), B(solid), v(top)),
    and the Chemistry canon (SN1 / SN2 / E1 / E2, 1°, CH₃X) on Chemistry tiles. A tile that would no longer fit keeps its text."""
    from features.match import tilefit
    db = db if db is not None else sync_db()
    changed, kept, by_owner = [], [], {}
    mis0 = mis1 = 0
    for x in db[SETS].find({"status": "published"}, {"_id": 0}):
        hit = False
        mis0 += not tilefit.circle_fits(x["anchor"]["text"])
        for i, t in enumerate([x["anchor"]] + x["fact_pool"]):
            o = t["text"]
            n = lint.subject_fix(o, x["subject"]) if x["subject"] in ("Chemistry", "Mathematics") else lint.unglue(o)
            n = tilefit.soft_hyphenate(n) if n != o else n
            if n == o:
                continue
            if tilefit.fits(n) and not (lint.anchor_flags(n) if i == 0 else lint.fact_flags(n)):
                changed.append({"set_id": x["set_id"], "tile": "anchor" if i == 0 else t["fact_id"], "from": o, "to": n})
                t["text"] = n
                hit = True
            else:
                kept.append({"set_id": x["set_id"], "from": o, "would_be": n, "why": "no fit" if not tilefit.fits(n) else "lint"})
        mis1 += not tilefit.circle_fits(x["anchor"]["text"])
        if hit:
            by_owner.setdefault(x["set_id"].split("-", 1)[0], []).append(x)
    rep = {"changed": changed, "kept_original": kept, "circle_misfits_before": mis0, "circle_misfits_after": mis1}
    if not dry:
        rep["import"] = {o: {k: v for k, v in importer.import_batch(xs, o, db=db, reason="root 21 Dec $0 canon: word subscripts bracketed, SN1/SN2").items() if k in ("imported", "rejected", "status")}
                         for o, xs in by_owner.items()}
    return rep


def minus_species_regate(db=None, dry: bool = False) -> dict:
    """root 21 Dec ($0, format only): an ASCII hyphen used as a sign before a number -> "−" (lint.sign_minus), and a single chemical
    species bracketed as a denominator loses the brackets ("MnO₄⁻/(Fe²⁺)" -> "MnO₄⁻/Fe²⁺", lint.species)."""
    from features.match import tilefit
    db = db if db is not None else sync_db()
    changed, by_owner, cnt = [], {}, collections.Counter()
    for x in db[SETS].find({"status": "published"}, {"_id": 0}):
        hit = False
        for i, t in enumerate([x["anchor"]] + x["fact_pool"]):
            o = t["text"]
            n = lint.sign_minus(o)
            cnt["minus"] += n != o
            m = re.sub(r"/\(([^()\s]+)\)", lambda mm: "/" + mm.group(1) if lint.species(mm.group(1).replace("\u00ad", "")) else mm.group(0), n)
            cnt["species"] += m != n
            if m != o and tilefit.fits(m):
                changed.append({"set_id": x["set_id"], "tile": "anchor" if i == 0 else t["fact_id"], "from": o, "to": m})
                t["text"] = m
                hit = True
        if hit:
            by_owner.setdefault(x["set_id"].split("-", 1)[0], []).append(x)
    rep = {"changed": changed, "counts": dict(cnt)}
    if not dry:
        rep["import"] = {o: {k: v for k, v in importer.import_batch(xs, o, db=db, reason="root 21 Dec $0: sign minus, species denominators").items() if k in ("imported", "rejected", "status")}
                         for o, xs in by_owner.items()}
    return rep


def unsplit_names_regate(db=None, dry: bool = False) -> dict:
    """root 21 Dec (chem12b sheet, $0): a capitalised English word or name split as a symbol + subscript in prose is restored
    (P(russian) blue -> Prussian blue, J(ones) reagent -> Jones reagent); one beside an operator (V(end) − V(eq)) stays."""
    db = db if db is not None else sync_db()
    EN = lint._en()[0]
    changed, by_owner = [], {}
    for x in db[SETS].find({"status": "published"}, {"_id": 0}):
        hit = False
        for t in [x["anchor"]] + x["fact_pool"]:
            o = t["text"]
            n = re.sub(r"(?<![A-Za-z0-9])([A-Z])\(([a-z]{2,})\)", lambda m: m.group(1) + m.group(2) if (m.group(1) + m.group(2)).lower() in EN and not lint._beside_op(o, m.start(), m.end()) else m.group(0), o)
            if n != o:
                changed.append({"set_id": x["set_id"], "from": o, "to": n})
                t["text"], hit = n, True
        if hit:
            by_owner.setdefault(x["set_id"].split("-", 1)[0], []).append(x)
    rep = {"changed": changed}
    if not dry:
        rep["import"] = {o: {k: v for k, v in importer.import_batch(ys, o, db=db, reason="root 21 Dec $0: names are not symbol + subscript").items() if k in ("imported", "rejected", "status")}
                         for o, ys in by_owner.items()}
    return rep


def one_form_regate(db=None, dry: bool = False) -> dict:
    """root 21 Dec ($0, format only): one subscript form per chapter - once a chapter writes a symbol's word subscript bracketed
    (Z(eff), r(inst), E(bond)), its glued spelling elsewhere in that chapter (Zeff ↑ ..., rinst from graph) gets the brackets too."""
    from features.match import tilefit
    db = db if db is not None else sync_db()
    sym = r"[A-Za-zα-ωΑ-Ω]\u20d7?"
    xs = list(db[SETS].find({"status": "published"}, {"_id": 0}))
    br = collections.defaultdict(set)
    for x in xs:
        for t in [x["anchor"]] + x["fact_pool"]:
            for m in re.finditer(rf"(?<![A-Za-z0-9])({sym})\(([a-z]{{3,}}|[A-Z]{{1,3}})\)", t["text"].replace("\u00ad", "")):
                br[x["chapter_id"]].add((m.group(1), m.group(2)))
    changed, by_owner = [], {}
    for x in xs:
        pairs, hit = br.get(x["chapter_id"]), False
        if not pairs:
            continue
        for i, t in enumerate([x["anchor"]] + x["fact_pool"]):
            o = t["text"].replace("\u00ad", "")
            n = re.sub(rf"(?<![A-Za-z0-9(])({sym})([a-z]{{3,}}|[A-Z]{{1,3}})(?![A-Za-z(])", lambda m: f"{m.group(1)}({m.group(2)})" if (m.group(1), m.group(2)) in pairs and not (m.group(1)[0].isupper() and (m.group(1)[0] + m.group(2)).lower() in lint._en()[0]) else m.group(0), o)
            if n == o:
                continue
            n = tilefit.soft_hyphenate(n)
            if tilefit.fits(n) and not (lint.anchor_flags(n) if i == 0 else lint.fact_flags(n)):
                changed.append({"set_id": x["set_id"], "tile": "anchor" if i == 0 else t["fact_id"], "from": t["text"], "to": n})
                t["text"], hit = n, True
        if hit:
            by_owner.setdefault(x["set_id"].split("-", 1)[0], []).append(x)
    rep = {"changed": changed}
    if not dry:
        rep["import"] = {o: {k: v for k, v in importer.import_batch(ys, o, db=db, reason="root 21 Dec $0: one subscript form per chapter").items() if k in ("imported", "rejected", "status")}
                         for o, ys in by_owner.items()}
    return rep


Q3_FORCED = {"Value is ratio a/b", "Prevents overlap or omission", "No 'next' element", "Substitute: sin(kx) → kx"}  # root 22 Dec examples
Q3_METHOD = re.compile(r"^(Substitute|Multiply|Divide|Use|Apply|Take|Put|Replace|Rearrange|Expand|Simplify|Differentiate|Integrate|Factori[sz]e|Let|Add|Subtract|Solve|"
                       r"Draw|Count|Consider|Equate|Write|Group|Cancel|Rationali[sz]e|Square both|Convert|Check|Compare|Split|Shift|Plot|Start|First,?|Then|Try|Look)\b")
Q3_LABEL = re.compile(r"^(Represents|Denotes|Stands for|Symbol(ises|izes)?|Notation|Label(led)?|Named?|Called|Known as|Value is|Refers to)\b|^\S{1,3} is the [a-z]+( [a-z]+)?$")
Q3_META = re.compile(r"^(Prevents|Avoids|Helps|Useful|Makes|Saves|Simplifies|Ensures|Allows|Easier|Quick|Shortcut|Trick|Tip|Remember|Note|Important|Common|Standard|"
                     r"Primary|Basic|Key step|Method|Technique|Approach|Way to|Used (to|for|in)|Frequently|Visual|Graphical)\b|^No '?\w+'? element$")
Q3_KEEP = re.compile(r"=|≠|<|>|≤|≥|∈|∉|⊂|⊆|≈|∝|[0-9±√²³ⁿ!×÷+−/()^]|\b(if|when|only|unless|provided|iff|for all|every|where|always|never|both|either|not|zero|"
                     r"non-?zero|parallel|perpendicular|family of curves|equating coefficients)\b", re.I)  # condition / value / property / formula: kept


Q3_KEEP_TEXT = {"Allows flat segments", "Represents concavity change", "Standard forms: center origin", "Represents plane rotation",
                "Makes identical angles", "θ is the acute angle"}  # math12 review 22 Dec: these state a property or convention - kept


def q3_kind(text: str) -> str | None:
    """root 22 Dec ($0, conservative): a pure label, method tip or meta statement with no mathematical content. Anything stating a
    condition, value, property or formula (=, inequalities, membership, condition words) is kept; root's four examples retire."""
    t = text.strip()
    if t in Q3_KEEP_TEXT:
        return None
    if t in Q3_FORCED:
        return "root example"
    if Q3_KEEP.search(t):
        return None
    for k, rx in (("method tip", Q3_METHOD), ("label", Q3_LABEL), ("meta", Q3_META)):
        if rx.search(t):
            return k
    return None


def q3_retire(chapters: list, db=None, dry: bool = False, reason: str = "root 22 Dec $0 q3 retire: label / method tip / meta") -> dict:
    from features.match.store import refresh_chapter
    db = db if db is not None else sync_db()
    lines, retired_sets, changed = [], [], []
    for x in db[SETS].find({"status": "published", "chapter_id": {"$in": chapters}}, {"_id": 0}):
        hit = [(f, q3_kind(f["text"])) for f in x["fact_pool"]]
        drop = [(f, k) for f, k in hit if k]
        if not drop:
            continue
        keep = [f for f, k in hit if not k]
        whole = len(keep) < (1 if x.get("kind") == "question" else 2)
        for f, k in drop:
            lines.append({"set_id": x["set_id"], "fact_id": f["fact_id"], "text": f["text"], "reason": k, "anchor": x["anchor"]["text"], "set_retired": whole})
        if whole:
            retired_sets.append(x["set_id"])
        else:
            x["fact_pool"] = keep
            x["source_quotes"] = [f["source_quote"] for f in keep]
            x["source_card_ids"] = sorted({f["source_card_id"] for f in keep if f.get("source_card_id")}) or x["source_card_ids"]
            changed.append(x)
    rep = {"lines": lines, "sets_retired": retired_sets, "sets_trimmed": [x["set_id"] for x in changed]}
    if dry:
        return rep
    for sid in retired_sets:
        db[SETS].update_one({"set_id": sid, "status": "published"}, {"$set": {"status": "retired", "retire_reason": f"{reason} {now()[:10]} (below minimum facts)"}})
    by_owner = {}
    for x in changed:
        by_owner.setdefault(x["set_id"].split("-", 1)[0], []).append(x)
    rep["import"] = {o: {k: v for k, v in importer.import_batch(xs, o, db=db, reason=reason).items() if k in ("imported", "rejected", "status")} for o, xs in by_owner.items()}
    for ch in chapters:
        refresh_chapter(db, ch)
    return rep


MARKS = "\u0304\u0305\u20d7"  # macron / overline (means x̄, ȳ) and the vector arrow
ABBR_LABEL = {"Pos": "Position", "Vel": "Velocity", "Acc": "Acceleration", "Accn": "Acceleration", "Disp": "Displacement", "Freq": "Frequency",
              "Eqn": "Equation", "Coeff": "Coefficient", "Approx": "Approximately", "Avg": "Average", "Const": "Constant",
              "Conc": "Concentration", "Prob": "Probability", "Dist": "Distance", "Mag": "Magnitude", "Dir": "Direction", "Max": "Maximum", "Min": "Minimum"}
ABBR_RX = re.compile(r"(?<![A-Za-z])(" + "|".join(sorted(ABBR_LABEL, key=len, reverse=True)) + r")(?=:)")


def _card_text(c: dict) -> str:
    import unicodedata
    parts = [v if isinstance(v, str) else json.dumps(v, ensure_ascii=False, default=str) for k, v in c.items() if k in ("title", "core", "gist", "insight", "shortcut", "trap", "example", "glyphs")]
    return unicodedata.normalize("NFD", " ".join(parts)).replace("\u00ad", "")


def overbar_regate(fixes: list, db=None, dry: bool = False) -> dict:
    """root 22 Dec ($0): restore overbars / conjugate bars that a tile lost, from the reviewed hits of the deterministic source-card scan
    (`fixes`: [{set_id, tile, to}], each checked against the source card), and expand cramped label abbreviations ("Pos:") where the
    tile still fits. Lint + tile fit gate every change; the importer re-gates."""
    import unicodedata
    from features.match import tilefit
    db = db if db is not None else sync_db()
    want = {(x["set_id"], x["tile"]): unicodedata.normalize("NFD", x["to"]) for x in fixes}
    changed, kept, by_owner = [], [], {}
    for x in db[SETS].find({"status": "published"}, {"_id": 0}):
        hit = False
        for i, t in enumerate([x["anchor"]] + x["fact_pool"]):
            o = t["text"]
            n = want.get((x["set_id"], "anchor" if i == 0 else t["fact_id"]), o)
            n = ABBR_RX.sub(lambda m: ABBR_LABEL[m.group(1)], n)
            if n == o:
                continue
            if tilefit.fits(n) and not (lint.anchor_flags(n) if i == 0 else lint.fact_flags(n)) and lint.glyph_safe(n) == n:
                changed.append({"set_id": x["set_id"], "subject": x["subject"], "tile": "anchor" if i == 0 else t["fact_id"], "from": o, "to": n})
                t["text"] = n
                hit = True
            else:
                kept.append({"set_id": x["set_id"], "from": o, "would_be": n, "why": "no fit" if not tilefit.fits(n) else "lint"})
        if hit:
            by_owner.setdefault(x["set_id"].split("-", 1)[0], []).append(x)
    rep = {"changed": changed, "kept_original": kept}
    if not dry:
        rep["import"] = {o: {k: v for k, v in importer.import_batch(xs, o, db=db, reason="root 22 Dec $0: overbar / conjugate bar restored from the source card; label abbreviations expanded").items()
                             if k in ("imported", "rejected", "status")} for o, xs in by_owner.items()}
    return rep
