"""Phase 33b (CTO, 17 Dec): two more read-only Wit-circle sources, imported into content_cards. $0: code-only gates, no AI.

    cd /app/backend && python -m features.sync.extra --dry-run
    cd /app/backend && python -m features.sync.extra --apply

A  backend/wc_cards_sourced.json — Witcircle card factory V8 (NEET Biology + some Physics / Chemistry): NEET past papers
   (examside text), NCERT Exemplar, NCERT figures, Wikimedia Commons picture questions; plus `attach`: Commons pictures for
   cards we already hold.
B  backend/rapidfire/expansion/candidates/** — JEE Main P/C/M + BITSAT English / Logical Reasoning candidates, imported as
   candidates with the pilot "review pending" status, so the content quality pass (Phase 70) audits them.

Rules: same ids; chapters linked onto our syllabus backbone (content_build.link) — an unmapped chapter is held, never
guessed; gates (4 distinct non-empty options, the answer one of them, prompt + explanation present, no placeholder / meta
text, no LaTeX after texfix, answer key vs explanation, a question that needs a picture we may not copy) put a card in
out of play with its reasons; a question already held (normalised prompt + options) or seen earlier in the import is not
imported at all. Pictures: only Wikimedia Commons under PD / CC0 / CC BY / CC BY-SA, re-hosted in our object storage as
WebP ≤ 80 KB with author + licence; NCERT (©) and any other picture is never copied. Apply is idempotent and never deletes.
"""
import argparse
import io
import json
import re
import sys
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

from content_build.copy_content import EXAM_OF, link, load_backbone, neet_twin
from features.sync.jeelive import HOLD_REASON, Where, refresh_bundle, rebrand
from features.sync.sources import HOLD, REPO, SyncError, open_source
from features.witcards.engine import texfix

A_PATH = "backend/wc_cards_sourced.json"
B_PREFIX = "backend/rapidfire/expansion/candidates"
PIC_PREFIX = "witcards/rf/pictures/"
PIC_MAX = 80_000
FREE = re.compile(r"^(public domain|cc0(?: 1\.0)?|cc by(?:-sa)? \d\.\d|cc by(?:-sa)?)$", re.I)
META = re.compile(r"lorem ipsum|placeholder|\btodo\b|\btbd\b|fixme|\binsert (?:here|question|option|answer)|as an ai\b|"
                  r"sorry, i can(?:no|')t help|\[(?:option|answer|blank)[^\]]*\]|\{(?:option|answer)[^}]*\}|<[a-z]+>|\bxxx+\b|\?\?\?", re.I)
OPT_META = re.compile(r"^(?:option\s*[a-d1-4]\.?|n/a|none given|-+|\.+|…)$", re.I)
NEEDS_FIG = re.compile(r"\b(?:(?:in|from|of|on|using) the (?:given |following |above |adjoining )?(?:figure|fig\.|diagram|graph|picture|image|photo|circuit|table) (?:shown|given|below|above)|"
                       r"(?:figure|diagram|graph|picture|circuit|table|structures?|compounds?) (?:is |are )?(?:shown|given|drawn) (?:below|above|here|alongside)|"
                       r"shown in the (?:figure|diagram|graph|picture)|marked [A-Z]\b|this (?:figure|diagram|picture|graph|image)|labell?ed (?:diagram|figure|parts?))", re.I)
KEY_SAYS = [re.compile(r"(?:correct\s+(?:answer|option|choice)\s+is|answer\s+is|\bans(?:wer)?\s*[:=–-])\s*(?:option\s*)?\(?([a-dA-D1-4])\)?(?![\w])"),
            re.compile(r"\b(?:option|choice)\s*\(?([a-dA-D1-4])\)?\s+is\s+(?:the\s+)?(?:correct|right)\b", re.I)]
norm = lambda v: " ".join(re.sub(r"[^\w]+", " ", str(v or "").lower()).split())  # noqa: E731


def dup_key(c: dict) -> tuple:
    return (c.get("subject"), norm(c.get("prompt")), tuple(sorted(norm(o) for o in c.get("options") or [])))


# ---------- reading the two sources ----------
def file_sha(src, path: str) -> str:
    r = src._get(f"/repos/{REPO}/contents/{path}?ref={src.commit()['sha']}", "listing")
    if r.status_code != 200:
        raise SyncError(f"{path}: HTTP {r.status_code}")
    return r.json()["sha"]


def read_sources(src) -> dict:
    a = json.loads(src.read(A_PATH, file_sha(src, A_PATH)))
    files = src.listing(B_PREFIX)
    b = []
    for p, s in sorted(files.items()):
        if p.endswith(".json"):
            rows = json.loads(src.read(p, s))
            b += [(p, c) for c in (rows if isinstance(rows, list) else rows.get("candidates") or rows.get("cards") or [])]
    try:
        hold_ids = {str(c["id"]) for c in json.loads(src.read(HOLD, file_sha(src, HOLD)))["cards"]}
    except SyncError:
        hold_ids = set()
    return {"a": a, "b": b, "b_files": len(files), "hold_ids": hold_ids}


# ---------- adapters: source card → our card ----------
def licence_of(credit: str):
    """(author, licence) when the credit is 'author · licence · Wikimedia Commons' with a free licence, else None."""
    parts = [p.strip() for p in (credit or "").split("·")]
    if len(parts) >= 3 and parts[-1].lower() == "wikimedia commons" and FREE.match(parts[-2]):
        return " · ".join(parts[:-2]) or "unknown author", parts[-2]
    return None


def adapt_a(c: dict, pics: dict, attach: dict) -> tuple[dict, dict | None, list]:
    """(card, picture to re-host or None, picture notes)."""
    src = c.get("source") or {}
    sid = src.get("id", "")
    subj = c["subject"]
    syllabus = "NEET" if subj == "Biology" or sid != "wikimedia-commons" else "JEE Main"
    label = c.get("year") or ("" if sid == "wikimedia-commons" else src.get("credit") or "")  # a Commons card's credit is the picture's
    card = {"id": c["id"], "subject": subj, "chapter": c["chapter"], "topic": c.get("topic") or c["chapter"], "prompt": c["prompt"],
            "options": list(c["options"]), "answer": c["answer"], "explain": c.get("explain") or "", "formula": "",
            "syllabus": syllabus, "review_status": "pilot_review_pending", "verified": None, "source_label": label,
            "provenance": f"Witcircle card factory V8 · {sid} · batch {c.get('batch')}"}
    d = c.get("diagram") or attach.get(c["id"], {}).get("diagram") or {}
    pid = ((d.get("picture") or {}).get("id")) if d.get("kind") == "picture" else None
    notes, pic = [], None
    if pid:
        rec = pics.get(pid)
        lic = licence_of((rec or {}).get("credit") or d.get("credit") or "")
        if rec and lic and pid.startswith("wm-"):
            w, h = rec.get("w") or 1, rec.get("h") or 1  # letters are drawn by the app over the picture (fractions of its size)
            marks = [{"letter": m["letter"], "fx": round(m["x"] / w, 4), "fy": round(m["y"] / h, 4)} for m in (d["picture"].get("marks") or [])]
            pic = {**rec, "author": lic[0], "licence": lic[1], "marks": marks}
        else:
            notes.append("picture not copied: " + ("© NCERT / not a free licence" if rec else "picture record missing"))
    return card, pic, notes


def adapt_b(path: str, c: dict) -> dict:
    exam_syll = c.get("syllabus") or ("BITSAT" if c.get("subject") in ("English", "Logical Reasoning") else "JEE Main")
    return {"id": c["id"], "subject": c["subject"], "chapter": c["chapter"], "topic": c.get("topic") or c["chapter"], "prompt": c["prompt"],
            "options": list(c.get("options") or []), "answer": c.get("answer"), "explain": c.get("explain") or "",
            "formula": c.get("formula") or "", "syllabus": exam_syll, "review_status": "pilot_review_pending", "verified": None,
            "candidate_kind": c.get("kind"), "provenance": f"Witcircle Rapid Fire expansion candidates · {path.rsplit('/', 1)[-1]}"}


# ---------- code-only gates ----------
def clean_text(t: str, chem: bool) -> str:
    t = texfix.tex_to_unicode(t) if ("\\" in t or "$" in t or "^{" in t or "_{" in t) else t
    t = re.sub(r"×\s*10\s*[–−-]\s*(\d+)", lambda m: "×10⁻" + m.group(1).translate(str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹")), t)
    t = texfix.fix_exponents(t)
    return texfix.fix_formulas(t) if chem else t


def gate(card: dict, has_pic: bool, notes: list) -> list[str]:
    why = []
    chem = card["subject"] == "Chemistry"
    for f in ("prompt", "explain", "formula"):
        card[f] = clean_text(card.get(f) or "", chem)
    card["options"] = [clean_text(str(o), chem) if o is not None else "" for o in card["options"]]
    opts = card["options"]
    a = card.get("answer")
    if isinstance(a, str):
        a = "ABCD".index(a.strip().upper()) if a.strip().upper() in ("A", "B", "C", "D") else (opts.index(a) if a in opts else None)
        card["answer"] = a
    if len(opts) != 4:
        why.append(f"{len(opts)} options, not 4")
    if any(not str(o).strip() for o in opts):
        why.append("an empty option")
    if len({norm(o) for o in opts}) != len(opts):
        why.append("two options are the same")
    if not isinstance(a, int) or not 0 <= a < len(opts):
        why.append("answer is not one of the options")
    if not card["prompt"].strip():
        why.append("empty prompt")
    if len(card["explain"].strip()) < 8:
        why.append("no explanation")
    for f in ("prompt", "explain"):
        if META.search(card[f]):
            why.append(f"placeholder / meta text in {f}: {META.search(card[f]).group(0)!r}")
    if any(OPT_META.match(str(o).strip()) for o in opts):
        why.append("placeholder option")
    for f, t in [("prompt", card["prompt"]), ("explain", card["explain"]), ("formula", card["formula"])] + [(f"option {i + 1}", o) for i, o in enumerate(opts)]:
        m = texfix.LEAK.search(t.replace("_", "")) or texfix.EXP_BAD.search(t)
        if m:
            why.append(f"LaTeX / exponent leak in {f}: {m.group(0)!r}")
            break
    if isinstance(a, int) and 0 <= a < len(opts):
        for rx in KEY_SAYS:
            m = rx.search(card["explain"])
            if m:
                k = m.group(1).upper()
                said = "ABCD".index(k) if k in "ABCD" else int(k) - 1
                if said != a:
                    why.append(f"explanation names option {'ABCD'[said]}, key says {'ABCD'[a]}")
                break
        ex = norm(card["explain"])
        for i, o in enumerate(opts):
            t = norm(o)
            if i != a and len(t) >= 3 and re.search(r"\b(?:correct answer is|answer is|correct option is)\s+" + re.escape(t) + r"\b", ex) and norm(opts[a]) not in ex:
                why.append(f"explanation says the answer is {o!r}, key says {opts[a]!r}")
    if not has_pic and NEEDS_FIG.search(card["prompt"]):
        why.append("needs a picture we do not have / may not copy" + (f" ({notes[0]})" if notes else ""))
    return why


# ---------- plan (dry run) ----------
def plan(src, db) -> dict:
    data = read_sources(src)
    col = db["content_cards"]
    look = load_backbone()
    neet_ids = {v for (exam, _), names in look.items() if exam == "NEET" for v in names.values()}
    held_keys, held_ids = {}, set()
    for d in col.find({}, {"_id": 0, "id": 1, "subject": 1, "prompt": 1, "options": 1}):
        held_keys.setdefault(dup_key(d), d["id"])
        held_ids.add(d["id"])
    retry = {d["id"] for d in col.find({"wc.held": ["picture could not be re-hosted"]}, {"id": 1})}  # re-runs pick these up again
    a = data["a"]
    pics = {p["id"]: p for p in a["pictures"]}
    attach = {x["card"]: x for x in a["attach"]}
    rows, seen = [], {}
    tree = defaultdict(Counter)
    held_reasons, dup_rows = Counter(), []
    pic_need = {}
    todo = [("A", "backend/wc_cards_sourced.json", *adapt_a(c, pics, attach)) for c in a["cards"]] + \
           [("B", p, adapt_b(p, c), None, []) for p, c in data["b"]]
    for lane, path, card, pic, notes in todo:
        card, brand = rebrand(card)
        exam = EXAM_OF.get(card["syllabus"])
        key = (card["subject"], card["chapter"])
        if card["id"] in held_ids and card["id"] not in retry:
            tree[(lane, exam, *key)]["already held (same id)"] += 1
            continue
        k = dup_key(card)
        first = held_keys.get(k) or seen.get(k)
        if first and first != card["id"]:
            dup_rows.append({"lane": lane, "id": card["id"], "duplicate_of": first, "subject": card["subject"], "chapter": card["chapter"]})
            tree[(lane, exam, *key)]["duplicate (not imported)"] += 1
            continue
        seen[k] = card["id"]
        chapter_id = link(card, exam, look)
        if not chapter_id:  # P/C picture cards carry JEE Rapid Fire chapter names; a NEET past-paper card may too: try the other exam
            alt = {"NEET": "JEE", "JEE": "NEET"}.get(exam)
            alt_id = link(card, alt, look) if alt else None
            if alt_id:
                exam, chapter_id = alt, alt_id
                card["syllabus"] = {"JEE": "JEE Main", "NEET": "NEET"}[alt]
        why = gate(card, bool(pic), notes)
        if not chapter_id:
            why.insert(0, f"unmapped chapter: {card['subject']} · {card['chapter']}")
        if card["id"] in data["hold_ids"]:
            why.append(HOLD_REASON)
        exams, links = [exam], [chapter_id] if chapter_id else []
        if exam == "JEE" and card["subject"] in ("Physics", "Chemistry"):
            twin = neet_twin(chapter_id, neet_ids)
            if twin:
                exams.append("NEET")
                links.append(twin)
        if pic and not why:
            pic_need[pic["id"]] = {k: v for k, v in pic.items() if k != "marks"}
            card["picture"] = {"id": pic["id"], "w": pic.get("w"), "h": pic.get("h"), "title": pic.get("title") or "",
                               "credit": f"{pic['author']} · {pic['licence']} · Wikimedia Commons", "marks": pic["marks"]}
        for r in why:
            held_reasons[re.sub(r":.*", "", r) if not r.startswith("unmapped") else r] += 1
        tree[(lane, exam, *key)]["new (in play)" if not why else "held"] += 1
        rows.append({"lane": lane, "file": path, "card": card, "exam": exam, "exams": exams, "chapter_id": chapter_id, "links": links,
                     "held": why, "brand": brand, "notes": notes})
    att_rows = []  # Commons pictures for cards we already hold
    for cid, x in attach.items():
        if cid not in held_ids:
            continue
        d = x.get("diagram") or {}
        pid = (d.get("picture") or {}).get("id")
        rec = pics.get(pid)
        lic = licence_of((rec or {}).get("credit") or d.get("credit") or "")
        if rec and lic and pid.startswith("wm-"):
            pic_need[pid] = {**rec, "author": lic[0], "licence": lic[1]}
            att_rows.append({"id": cid, "picture": {"id": pid, "w": rec.get("w"), "h": rec.get("h"), "title": rec.get("title") or "",
                                                     "credit": f"{lic[0]} · {lic[1]} · Wikimedia Commons", "marks": []}})
        else:
            held_reasons["attach: picture not free / missing (not copied)"] += 1
    return {"at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "commit": src.commit(), "calls": dict(src.calls),
            "a_cards": len(a["cards"]), "b_cards": len(data["b"]), "b_files": data["b_files"], "rows": rows, "dups": dup_rows,
            "attach": att_rows, "pictures": pic_need, "held_reasons": dict(held_reasons.most_common()),
            "tree": {"|".join(str(x) for x in k): dict(v) for k, v in sorted(tree.items(), key=lambda kv: tuple(str(x) for x in kv[0]))}}


# ---------- apply ----------
def _webp_small(data: bytes) -> tuple[bytes, int, int]:
    from PIL import Image
    im = Image.open(io.BytesIO(data))
    w, h = im.size
    if len(data) <= PIC_MAX and data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return data, w, h
    im = im.convert("RGBA" if im.mode in ("RGBA", "LA", "P") else "RGB")
    side, q = 900, 80
    while True:
        x = im.copy()
        x.thumbnail((side, side))
        buf = io.BytesIO()
        x.save(buf, "WEBP", quality=q, method=6)
        if buf.tell() <= PIC_MAX or (q <= 40 and side <= 480):
            return buf.getvalue(), *x.size
        q, side = (q - 10, side) if q > 50 else (q, int(side * 0.85))


def rehost(db, pics: dict) -> Counter:
    from features.colleges import storage
    col = db["rf_pictures"]
    have = {d["_id"]: d.get("source_sha") for d in col.find({}, {"source_sha": 1})}
    todo = [p for p in pics.values() if have.get(p["id"]) != p["sha"]]
    done = Counter(kept=len(pics) - len(todo))

    def one(p):
        raw = storage.get(p["path"])  # the Witcircle factory's own copy (same Emergent storage)
        data, w, h = _webp_small(raw)
        path = storage.put(f"{PIC_PREFIX}{p['id']}-{p['sha']}.webp", data)
        col.update_one({"_id": p["id"]}, {"$set": {"path": path, "source_sha": p["sha"], "source_path": p["path"], "bytes": len(data), "w": w, "h": h,
                                                   "title": p.get("title") or "", "author": p["author"], "licence": p["licence"],
                                                   "credit": f"{p['author']} · {p['licence']} · Wikimedia Commons",
                                                   "at": datetime.now(timezone.utc).isoformat(timespec="seconds")}}, upsert=True)
        return len(data)

    with ThreadPoolExecutor(8) as ex:
        for fut in [ex.submit(one, p) for p in todo]:
            try:
                n = fut.result()
                done["rehosted"] += 1
                done["over_80KB"] += n > PIC_MAX
            except Exception as e:  # noqa: BLE001  a picture that fails is reported; its card is held below
                done["failed"] += 1
                done.setdefault("errors", [])
                print("picture failed:", str(e)[:120], file=sys.stderr)
    return done


def apply(p: dict, db) -> dict:
    col, at = db["content_cards"], p["at"]
    commit = p["commit"]["sha"]
    pics = rehost(db, p["pictures"])
    ok = {d["_id"]: d for d in db["rf_pictures"].find({"_id": {"$in": list(p["pictures"])}}, {"_id": 1, "source_sha": 1, "w": 1, "h": 1})}
    done = Counter()
    for r in p["rows"]:
        card, held = dict(r["card"]), list(r["held"])
        if card.get("picture"):
            pr = ok.get(card["picture"]["id"])
            if not pr:
                held.append("picture could not be re-hosted")
                card.pop("picture")
            else:
                card["picture"].update({"v": pr["source_sha"], "w": pr["w"], "h": pr["h"]})
        wc = {"exam": r["exam"] or "?", "exams": r["exams"], "chapter_id": r["chapter_id"], "links": r["links"], "served": not held,
              "held": held, "duplicate_of": None, "source": "witcircle-sourced" if r["lane"] == "A" else "witcircle-candidates",
              "candidate": r["lane"] == "B", "source_file": r["file"], "also_in": [], "brand_fields": [], "brand_fixed": r["brand"],
              "synced": {"at": at, "commit": commit}}
        res = col.update_one({"id": card["id"]}, {"$setOnInsert": {**card, "wc": wc}}, upsert=True)
        if res.upserted_id is not None:
            done["added_in_play" if not held else "added_held"] += 1
        elif card.get("picture") and held == list(r["held"]):  # a re-run: a picture that failed to re-host last time is there now
            res = col.update_one({"id": card["id"], "wc.held": ["picture could not be re-hosted"]},
                                 {"$set": {"picture": card["picture"], "wc.held": held, "wc.served": not held},
                                  "$push": {"wc.history": {"at": at, "commit": commit, "event": "picture re-hosted on a re-run"}}})
            done["picture_retry_released" if res.modified_count else "already_there"] += 1
        else:
            done["already_there"] += 1
    for x in p["attach"]:
        pr = ok.get(x["picture"]["id"])
        if not pr:
            done["attach_failed"] += 1
            continue
        pic = {**x["picture"], "v": pr["source_sha"], "w": pr["w"], "h": pr["h"]}
        res = col.update_one({"id": x["id"], "picture": {"$exists": False}},
                             {"$set": {"picture": pic}, "$push": {"wc.history": {"at": at, "commit": commit, "event": "picture attached (Wikimedia Commons)"}}})
        done["attached" if res.modified_count else "attach_already"] += 1
    where = Where()
    bundle = refresh_bundle(db, where)
    served = {e: col.count_documents({"wc.served": True, "wc.exams": e}) for e in ("JEE", "NEET", "BITSAT")}
    line = {"at": at, "kind": "witcircle-extra", "commit": commit, **{k: v for k, v in done.items()}, "pictures": dict(pics), "served": served, "bundle_sha256": bundle["sha256"]}
    with open(where.sync / "history.jsonl", "a") as f:
        f.write(json.dumps(line, sort_keys=True, default=str) + "\n")
    return {"done": dict(done), "pictures": dict(pics), "served": served, "bundle": bundle}


# ---------- report ----------
def render(p: dict, applied=None) -> str:
    rows = p["rows"]
    inplay = sum(1 for r in rows if not r["held"])
    out = [f"# Witcircle extra import — {'APPLY' if applied else 'DRY RUN'} — {p['at']}", "",
           f"- Source: {p['commit']['label']} · commit `{p['commit']['sha']}` ({p['commit']['date']}) · requests {p['calls']}",
           f"- A `{A_PATH}`: {p['a_cards']} cards · B `{B_PREFIX}/`: {p['b_files']} files, {p['b_cards']} candidates",
           f"- **{len(rows)} new ({inplay} in play, {len(rows) - inplay} held) · {len(p['dups'])} duplicates not imported · "
           f"{len(p['attach'])} Commons pictures for cards we hold · {len(p['pictures'])} pictures to re-host**", "",
           "## Held: reasons (a card can have several)", "| Reason | Cards |", "|---|---|"]
    out += [f"| {k} | {v} |" for k, v in p["held_reasons"].items()]
    if applied:
        out += ["", "## Applied", f"- {applied['done']}", f"- Pictures: {applied['pictures']}", f"- Served now: {applied['served']}", f"- Bundle: {applied['bundle']}"]
    out += ["", "## Per lane → exam → subject → chapter", "| Lane | Exam | Subject | Chapter | New in play | Held | Duplicate | Already held |", "|---|---|---|---|---|---|---|---|"]
    for k, v in p["tree"].items():
        lane, e, s, ch = k.split("|", 3)
        out.append(f"| {lane} | {e} | {s} | {ch} | {v.get('new (in play)', 0)} | {v.get('held', 0)} | {v.get('duplicate (not imported)', 0)} | {v.get('already held (same id)', 0)} |")
    out += ["", "## Held cards (first 400)", "| Lane | Id | Subject · chapter | Why |", "|---|---|---|---|"]
    out += [f"| {r['lane']} | {r['card']['id']} | {r['card']['subject']} · {r['card']['chapter']} | {'; '.join(r['held'])} |" for r in rows if r["held"]][:400]
    return "\n".join(out) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m features.sync.extra")
    m = ap.add_mutually_exclusive_group(required=True)
    m.add_argument("--dry-run", action="store_true")
    m.add_argument("--apply", action="store_true")
    a = ap.parse_args(argv)
    from core.db import DB_NAME, MONGO_URL
    from pymongo import MongoClient
    db = MongoClient(MONGO_URL)[DB_NAME]
    try:
        p = plan(open_source("github"), db)
    except SyncError as e:
        print(f"sync stopped: {e}", file=sys.stderr)
        return 2
    applied = apply(p, db) if a.apply else None
    d = Where().sync / "reports"
    d.mkdir(parents=True, exist_ok=True)
    stem = p["at"].replace(":", "").replace("+0000", "Z") + ("-extra-apply" if applied else "-extra-dry-run")
    (d / f"{stem}.md").write_text(render(p, applied))
    inplay = sum(1 for r in p["rows"] if not r["held"])
    print(f"{len(p['rows'])} new ({inplay} in play, {len(p['rows']) - inplay} held) · {len(p['dups'])} duplicates · {len(p['attach'])} attach · "
          f"{len(p['pictures'])} pictures · held {p['held_reasons']}\n" + (f"applied {applied['done']} pictures {applied['pictures']} served {applied['served']}\n" if applied else "")
          + f"report: {d / (stem + '.md')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
