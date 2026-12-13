"""Physics and Chemistry pictures, pocket 3: the same picture cards as Biology's (pictures/run.py), in their own records
so Biology's pocket never sees them: figures in wc_factory_figures_pc, cards in batch pc-pictures-1 (NEET Physics and
Chemistry). Only run.py's helpers are borrowed (reading labels, the eye-model call, tidy names, titles).

1. collect (free): Commons labelled diagrams (topics_pc.LABEL + NCERT's own figure captions) and photos (topics_pc.GROUPS);
   a label is kept only when NCERT's chapter prints it; credits and licences kept.
2. check (two cheap eye-models, the strong one only on a disagreement): every letter where the diagram's author put the
   label; a photo typical, sharp, told apart from its options, no text naming it.
3. cards: "Which part is marked A?" and "Which letter marks the ...?" per kept label; "Which of these is shown?" per photo.
Nothing is deleted: a card no longer made is held, a picture that fails stays with its reason.

    cd /app/plan/witcircle/v8/factory && python3 pictures_pc/run_pc.py collect|check|cards|report [chapter]
"""
import asyncio
import base64
import io
import random
import re
import sys
from collections import Counter
from pathlib import Path

import httpx
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / "pictures"))
sys.path.insert(0, str(HERE))
import common as C  # noqa: E402
import commons as W  # noqa: E402
import index_pc as X  # noqa: E402
import ncert_index as N  # noqa: E402
import raster_labels as RL  # noqa: E402
import svg_labels as S  # noqa: E402
import topics_pc as T  # noqa: E402
from run import (GENERIC, HEAD_NOT, MIN_PHOTO_W, PHOTOS_EACH, Book, caption_queries, card_id, clean_title, spaced,  # noqa: E402
                 lead, lettered_jpeg, look, name_ok, overlap, pid, tidy, vague)
from pipeline import FIG_OUT  # noqa: E402

BATCH = "pc-pictures-1"
READ_V = 1
PHOTO_V = 2  # 2: and a school textbook would use it (iteration 225 review: a roadside kiosk passed as "Transformer")
FIGS = "wc_factory_figures_pc"
# alone, these name no one part of a device ("Wire": which one?)
GENERIC_PC = GENERIC | {"wire", "wires", "rod", "plate", "plates", "point", "line", "lines", "box", "case", "screen", "source", "ray", "rays",
                        "beam", "object", "image", "axis", "field", "current", "voltage", "charge", "solution", "gas", "liquid", "solid",
                        "metal", "glass", "heat", "input", "output", "load", "battery", "cell", "electrode", "tank", "pipe", "vessel"}
_CORPUS: dict = {}
JUNK = re.compile(r"Reprint|FIGURE|Fig\.|http|www\.|Objectives|Interactive|\b(\w)\s+\1\s+\1\b|(\b\d+(\.\d+)?\b.*){4,}|[=∑∫]")


def explain(idx, chapter, term, fallback):
    """NCERT's own sentence only when it says what the thing is or does ("A transformer is ...", "... called a
    rheostat") and is clean print (no page furniture, figure numbers, links or broken equations); else the plain
    sentence (iteration 226: 138 of 220 explanations did not explain the picture)."""
    t = re.escape(N.norm(term))
    says = re.compile(rf"\b{t}s?\b (is|are|was|were|consists?|contains?|works?|uses?|converts?|produces?|measures?|has|have)\b|"
                      rf"\b(called|known as|named)( a| an| the)? {t}\b")
    best = ""
    for s in idx[chapter]["sentences"]:
        if 50 <= len(s) <= 220 and "?" not in s and not JUNK.search(s) and says.search(N.norm(s)) and (not best or len(s) < len(best)):
            best = s
    return best or fallback


def corpus(subject: str, idx: dict) -> str:
    if subject not in _CORPUS:
        _CORPUS[subject] = " " + " ".join(v["norm"] for v in idx.values() if v["subject"] == subject) + " "
    return _CORPUS[subject]


def known(form: str, text: str, whole: str) -> bool:
    """As run.known for Biology: NCERT's chapter prints the phrase, or its last word (the thing) with its other main
    words in NCERT's book of that subject ("Soft iron core")."""
    n = N.norm(form).strip()
    if len(n) < 3:
        return False
    if f" {n} " in f" {text} ":
        return True
    ws = n.split()
    if not 1 <= len(ws) <= 5 or len(set(ws)) < len(ws) or ws[-1] in HEAD_NOT or len(ws[-1]) < 4 or (len(ws) > 1 and re.search(r"(al|ar|ic|ous|ive|ior)$", ws[-1])):
        return False
    main = [w for w in ws[:-1] if len(w) >= 4 and w not in HEAD_NOT]
    return f" {ws[-1]} " in f" {text} " and all(f" {w} " in whole for w in main)


def chapter_accept(idx: dict, chapter: str):
    text, whole = idx[chapter]["norm"], corpus(idx[chapter]["subject"], idx)

    def accept(form: str):
        one = N.norm(form).split()
        if not known(form, text, whole) or not name_ok(form):
            return None
        if len(one) == 1 and (one[0] in GENERIC_PC or re.search(r"(al|ar|ic|ous|ive|ed|ing|ior)$", one[0])):
            return None
        return form[:1].upper() + form[1:]
    return accept


def best_chapter(idx: dict, labels: list, wanted: str) -> tuple:
    subject = idx[wanted]["subject"]
    whole = corpus(subject, idx)
    scores = {ch: sum(any(known(f, idx[ch]["norm"], whole) for f in S.forms(lb["text"])) for lb in labels)
              for ch in idx if idx[ch]["subject"] == subject}
    top = max(scores.values())
    ch = wanted if scores[wanted] == top else max(scores, key=scores.get)
    return ch, scores[ch]


async def collect_labels(c, d, idx, chapter):
    figs = d[FIGS]
    queries = list(T.LABEL.get(chapter, []))
    for cap in idx[chapter]["captions"]:
        queries += caption_queries(cap["text"])
    # the topics first, then at most 15 of NCERT's captions (many are graphs: a search finds little that fits)
    for query in list(dict.fromkeys(q.lower() for q in queries))[:len(T.LABEL.get(chapter, [])) + 15]:
        found = [(t, i, "svg") for t, i in (await W.info(c, await W.search(c, query, "drawing", 12))).items()]
        found += [(t, i, "raster") for t, i in (await W.info(c, await W.search(c, query, "bitmap", 8), 2400)).items()]
        for t, i, src in found:
            old = await figs.find_one({"_id": pid(t)})
            if not i["ok"] or old:
                continue
            if src == "svg" and i["mime"] != "image/svg+xml" or src == "raster" and (i["mime"] not in ("image/png", "image/jpeg") or i["w"] < 900 or not i.get("thumb")):
                continue
            data = await W.download(c, i["url"] if src == "svg" else i["thumb"])
            try:
                r = (S.read(data) if src == "svg" else RL.read(data)) if data else {}
            except BaseException as e:  # pyo3 PanicException is a BaseException
                if isinstance(e, (KeyboardInterrupt, SystemExit)):
                    raise
                r = {}
            ocr = src == "svg" and not r and data
            if ocr:
                try:
                    png = await asyncio.to_thread(S.raster, data)
                except BaseException as e:  # noqa: BLE001
                    if isinstance(e, (KeyboardInterrupt, SystemExit)):
                        raise
                    png = b""
                r = await asyncio.to_thread(RL.read, png) if png else {}
            rec = {"_id": pid(t), "kind": "label", "src": src, "title": t, "query": query, "credit": W.credit(i), "page": i["page"],
                   "licence": i["licence"], "desc": i["desc"], "v": READ_V, **({"ocr": True} if ocr else {})}
            if not r:
                await figs.replace_one({"_id": rec["_id"]}, {**rec, "status": "skipped", "why": "no text labels"}, upsert=True)
                continue
            ch, score = best_chapter(idx, r["labels"], chapter)
            words = [lb for lb in r["labels"] if len(N.norm(lb["text"]).split()) <= 6]
            marks = S.letters(r, chapter_accept(idx, ch), 8) if score >= 4 and score >= 0.5 * len(words) else []
            names = {m["text"].lower() for m in marks}
            if len(names) < 4:
                await figs.replace_one({"_id": rec["_id"]}, {**rec, "status": "skipped", "why": f"{len(names)} NCERT-named labels"}, upsert=True)
                continue
            twin = await figs.find_one({"chapter": ch, "kind": "label", "status": {"$ne": "skipped"}, "names": {"$in": sorted(names)}})
            if twin and len(names & set(twin["names"])) >= 0.7 * min(len(names), len(twin["names"])):
                await figs.replace_one({"_id": rec["_id"]}, {**rec, "status": "skipped", "why": f"same diagram as {twin['_id']}"}, upsert=True)
                continue
            FIG_OUT.mkdir(parents=True, exist_ok=True)
            r["png"].save(FIG_OUT / f"{rec['_id']}.png")
            await figs.replace_one({"_id": rec["_id"]}, {**rec, "chapter": ch, "subject": idx[ch]["subject"], "status": "lettered", "names": sorted(names),
                                                         "marks": [{k: m[k] for k in ("letter", "x", "y", "text", "how")} for m in marks],
                                                         "w": r["png"].width, "h": r["png"].height}, upsert=True)
            print(f"  label {ch[:28]:28} {t[5:60]:56} {len(marks)} letters", flush=True)


async def collect_photos(c, d, idx, chapter):
    figs = d[FIGS]
    for group, entries in T.GROUPS.get(chapter, {}).items():
        for name, query in entries:
            if N.norm(name) not in idx[chapter]["norm"] and N.norm(name.split()[0]) not in idx[chapter]["norm"]:
                print(f"  photo {chapter[:28]:28} {name}: not in NCERT's chapter, left out", flush=True)
                continue
            have = await figs.count_documents({"kind": "photo", "chapter": chapter, "answer": name})
            if have >= PHOTOS_EACH:
                continue
            infos = await W.info(c, await W.search(c, query, "bitmap", 12))
            key = N.norm(query.split()[0]).strip()
            got = 0
            for t, i in infos.items():
                if have + got >= PHOTOS_EACH:
                    break
                if not i["ok"] or i["mime"] not in ("image/jpeg", "image/png") or i["w"] < MIN_PHOTO_W or not i.get("thumb"):
                    continue
                if key not in N.norm(t + " " + i["desc"]) or await figs.find_one({"_id": pid(t)}):
                    continue
                credit = W.credit(i)
                if credit.startswith("Unknown author") and not any(k in credit for k in ("Public domain", "CC0")):
                    continue  # its licence asks for the author's name, and Commons gives none
                try:
                    img = W.flat(await W.download(c, i["thumb"]))
                except Exception:  # noqa: BLE001
                    continue
                FIG_OUT.mkdir(parents=True, exist_ok=True)
                img.save(FIG_OUT / f"{pid(t)}.png")
                await figs.insert_one({"_id": pid(t), "kind": "photo", "title": t, "query": query, "credit": credit, "page": i["page"],
                                       "licence": i["licence"], "chapter": chapter, "subject": idx[chapter]["subject"], "group": group,
                                       "answer": name, "status": "found", "w": img.width, "h": img.height})
                got += 1
            print(f"  photo {chapter[:28]:28} {name}: {got} found", flush=True)


async def collect(only=""):
    d, idx = C.db(), X.load()
    async with httpx.AsyncClient() as c:
        chapters = [ch for ch in idx if not only or only == ch]
        for chapter in chapters:  # photos first: each photo that passes is a card
            print(chapter, "photos", flush=True)
            await collect_photos(c, d, idx, chapter)
        for chapter in chapters:
            print(chapter, "diagrams", flush=True)
            await collect_labels(c, d, idx, chapter)


LABEL_SYS = ("You check lettered physics and chemistry diagrams for a NEET (India) quiz. Each circled letter was put where the "
             "diagram's own label was, at the end of its pointer line (or on the part itself). Judge only from the picture and your science.")
LABEL_ASK = ("Names (in no order): {names}.\nFor each letter {letters}, which name does its pointer line or position mark? "
             "Use \"unclear\" if you cannot tell. Also: is the picture clear and correct enough for a student on a phone?\n"
             "JSON only: {{\"letters\": {{\"A\": \"name or unclear\", ...}}, \"clear\": true or false}}")
PHOTO_SYS = "You check pictures for a NEET (India) {subject} quiz card that asks: Which of these is shown in the picture?"
PHOTO_ASK = ("The picture is from a photo library page titled \"{title}\"; the library says it shows {answer} ({group}). The card's "
             "options: {answer}, {others}.\nJudge only these: typical: does it clearly show {answer} as NCERT describes it (the thing "
             "itself as the main subject, not a tiny, odd or damaged detail)? sharp: in focus, well lit, the subject easy to see on a "
             "phone? distinguishable: could a student who studied NCERT tell it from the other options? text_gives_name: does any "
             "visible text in the picture name it? textbook: would a school science textbook use this photo to show {answer} (the "
             "thing clear and whole as the subject, not hidden in a street scene, a building or a kiosk; no foreign-language "
             "signs)?\nJSON only: {{\"typical\": true or false, \"sharp\": true or false, \"distinguishable\": true or false, "
             "\"text_gives_name\": true or false, \"textbook\": true or false}}")
FIT_SYS = "You decide which pictures suit NEET (India) physics and chemistry practice cards, following NCERT's Class 11 and 12 books."
FIT_ASK = ("NCERT chapter: {chapter} ({subject}).\nPicture: {title}\nDescription: {desc}\nIts labels: {labels}\nIs this a diagram of something "
           "NCERT's chapter teaches (not a research figure, workflow, news chart or another subject)?\nJSON only: {{\"fits\": true or false}}")


async def fits(d, f) -> bool:
    ask = FIT_ASK.format(chapter=f["chapter"], subject=f["subject"], title=f["title"][5:], desc=(f.get("desc") or "")[:300],
                         labels=", ".join(m["text"] for m in f["marks"]))
    for attempt in range(3):
        try:
            return bool(C.parse(await C.call(d, "pc-fit", C.CHEAP, FIT_SYS, ask)).get("fits"))
        except Exception:  # noqa: BLE001
            await asyncio.sleep(8 * (attempt + 1))
    return False


async def check_label(d, f):
    figs = d[FIGS]
    if re.search(r"screenshot|screen shot|\blogo\b|\bicon\b|\bstamp\b|poster|slide \d|lecture", f["title"], re.I):
        await figs.update_one({"_id": f["_id"]}, {"$set": {"status": "held", "why": "a screenshot, slide or poster, not a diagram"}})
        return
    if not await fits(d, f):
        await figs.update_one({"_id": f["_id"]}, {"$set": {"status": "held", "why": "not in the chapter's NCERT syllabus"}})
        print(f"  {f['_id']} {f['chapter'][:24]:24} off the syllabus: {f['title'][5:50]}", flush=True)
        return
    png = Image.open(FIG_OUT / f"{f['_id']}.png")
    names = sorted({m["text"] for m in f["marks"]})
    ask = LABEL_ASK.format(names=", ".join(random.Random(f["_id"]).sample(names, len(names))), letters=", ".join(m["letter"] for m in f["marks"]))
    b64 = lettered_jpeg(png, f["marks"])
    a, b = await asyncio.gather(look(d, "pc-label", C.CHEAP, LABEL_SYS, ask, b64), look(d, "pc-label", C.CHEAP2, LABEL_SYS, ask, b64))
    keep, unsure = [], []
    for m in f["marks"]:
        va, vb = [N.norm(str((x.get("letters") or {}).get(m["letter"], ""))) for x in (a, b)]
        ours = N.norm(m["text"])
        (keep if va == ours and vb == ours else unsure if ours in (va, vb) else []).append(m)
    if unsure:
        s = await look(d, "pc-label-strong", C.STRONG, LABEL_SYS, ask, b64)
        keep += [m for m in unsure if N.norm(str((s.get("letters") or {}).get(m["letter"], ""))) == N.norm(m["text"])]
    clear = bool(a.get("clear")) or bool(b.get("clear"))
    ok = len({m["text"].lower() for m in keep}) >= 4 and clear
    await figs.update_one({"_id": f["_id"]}, {"$set": {"status": "ready" if ok else "held", "kept": sorted(m["letter"] for m in keep),
                                                       "check": {"a": a, "b": b, "clear": clear}, **({} if ok else {"why": "fewer than 4 letters both checks place, or unclear"})}})
    print(f"  {f['_id']} {f['chapter'][:24]:24} kept {len(keep)}/{len(f['marks'])} clear {clear}", flush=True)


async def check_photo(d, f, others):
    png = Image.open(FIG_OUT / f"{f['_id']}.png")
    k = min(1.0, 900 / png.width)
    img = png.resize((round(png.width * k), round(png.height * k))) if k < 1 else png
    buf = io.BytesIO()
    img.convert("RGB").save(buf, "JPEG", quality=80)
    b64 = base64.b64encode(buf.getvalue()).decode()
    system = PHOTO_SYS.format(subject=f["subject"].lower())
    ask = PHOTO_ASK.format(title=f["title"][5:], answer=f["answer"], group=f["group"], others=", ".join(others))

    def good(x):
        return all(bool(x.get(k)) for k in ("typical", "sharp", "distinguishable", "textbook")) and not x.get("text_gives_name")
    a = await look(d, "pc-photo", C.CHEAP, system, ask, b64)
    b = await look(d, "pc-photo", C.CHEAP2, system, ask, b64) if good(a) else {}
    ok = good(a) and good(b)
    await d[FIGS].update_one({"_id": f["_id"]}, {"$set": {"status": "ready" if ok else "held", "check": {"a": a, "b": b}, "check_v": PHOTO_V,
                                                          "others": others, **({} if ok else {"why": "the two eye-models did not both pass it"}),
                                                          **({"check_before": f["check"]} if f.get("check") else {})}})
    print(f"  {f['_id']} {f['chapter'][:24]:24} {f['answer'][:24]:24} {'ready' if ok else 'held'}", flush=True)


async def group_pools(d) -> dict:
    """(chapter, group) -> its things; a group with fewer than 4 borrows from its chapter."""
    pools = {}
    async for f in d[FIGS].find({"kind": "photo"}, {"chapter": 1, "group": 1, "answer": 1}):
        pools.setdefault((f["chapter"], f["group"]), set()).add(f["answer"])
    by_ch = {}
    for (ch, _), names in pools.items():
        by_ch.setdefault(ch, set()).update(names)
    return {k: sorted(v if len(v) >= 4 else by_ch[k[0]]) for k, v in pools.items()}


async def check(only=""):
    d = C.db()
    sem = asyncio.Semaphore(4)

    async def one(job):
        async with sem:
            await job
    q = {**({"chapter": only} if only else {})}
    jobs = [one(check_label(d, f)) async for f in d[FIGS].find({**q, "kind": "label", "status": "lettered"})]
    pools = await group_pools(d)
    # new photos, and a ready one checked the older way (checked again; its earlier verdict kept in check_before)
    async for f in d[FIGS].find({**q, "kind": "photo", "$or": [{"status": "found"}, {"status": "ready", "check_v": {"$ne": PHOTO_V}},
                                                                {"status": "ready", "others": {"$in": sorted({n for c in T.CLASH for n in c})}}]}):
        if f["status"] == "ready" and not T.bad([f["answer"]] + list(f.get("others") or [])) and f.get("check_v") == PHOTO_V:
            continue  # its options are fine
        pool = [n for n in pools[(f["chapter"], f["group"])] if n != f["answer"]]
        random.Random(f["_id"]).shuffle(pool)
        others = []
        for n in pool:  # no two options that could both be called right
            if len(others) < 3 and not T.bad([f["answer"]] + others + [n]):
                others.append(n)
        jobs.append(one(check_photo(d, f, others)))
    await asyncio.gather(*jobs)


async def cards(only=""):
    d, idx = C.db(), X.load()
    made, produced = Counter(), set()
    names_all = set()
    async for f in d[FIGS].find({"status": "ready", "kind": "label"}, {"marks": 1, "kept": 1}):
        names_all |= {N.norm(m["text"]) for m in f["marks"] if m["letter"] in set(f.get("kept") or [])}
    book = Book(idx, names_all)
    async for f in d[FIGS].find({"status": "ready"}):
        rnd = random.Random(f["_id"])
        base = {"batch": BATCH, "subject": idx[f["chapter"]]["subject"], "chapter": f["chapter"], "source": "wikimedia-commons", "tier": "B",
                "credit": f["credit"], "url": f["page"], "holds": [], "status": "ready", "year": None,
                "steps": {"key": {"verdict": "book label" if f["kind"] == "label" else "two eye-models"}, "explain": {"by": "NCERT sentence"}}}
        if f["kind"] == "label":
            shown = spaced(f["marks"], set(f["kept"]), f["w"], f["h"])  # no letter hides another (run.spaced)
            kept = [m for m in shown if m["letter"] in set(f["kept"]) and name_ok(m["text"]) and not vague(m["text"])
                    and not book.half(m["text"]) and not book.joined(m["text"])]
            if len({m["text"].lower() for m in kept}) < 4:
                continue
            kept = [{**m, "text": tidy(m["text"])} for m in kept]
            names = [m["text"] for m in kept]
            title = clean_title(f["title"], f["chapter"])
            pic = {"id": f["_id"], "marks": [{"letter": m["letter"], "x": m["x"], "y": m["y"]} for m in shown], "title": title, "credit": f["credit"]}
            for m in kept:
                pool = [n for n in names if not overlap(n, m["text"])]
                rnd.shuffle(pool)
                picks = []
                for n in pool:
                    if not any(overlap(n, p) for p in picks):
                        picks.append(n)
                if len(picks) < 3:
                    continue
                opts = [m["text"]] + picks[:3]
                rnd.shuffle(opts)
                part = lead(m["text"])
                why = explain(idx, f["chapter"], m["text"], f"Letter {m['letter']} marks the {part}, as labelled in the original figure.")
                iid = f"pc:{f['_id']}:{m['letter']}"
                produced.add(iid)
                await d.wc_factory_items.update_one({"_id": iid}, {"$set": {**base, "card_id": card_id(iid), "topic": title, "ref": f"{title} {m['letter']}",
                    "stem": f"Which part is marked {m['letter']} in this figure?", "options": opts, "key": opts.index(m["text"]), "explain": why,
                    "picture": {**pic, "target": m["letter"]}}}, upsert=True)
                letters = [m["letter"]] + rnd.sample([k["letter"] for k in kept if k["letter"] != m["letter"]], 3)
                rnd.shuffle(letters)
                iid = f"pc:{f['_id']}:{m['letter']}:r"
                produced.add(iid)
                await d.wc_factory_items.update_one({"_id": iid}, {"$set": {**base, "card_id": card_id(iid), "topic": title, "ref": f"{title} ",
                    "stem": f"Which letter marks the {part}?", "options": letters, "key": letters.index(m["letter"]), "explain": why,
                    "picture": {**pic, "target": ""}}}, upsert=True)
                made[f["chapter"]] += 2
        else:
            opts = [f["answer"]] + list(f["others"])
            if len(set(opts)) < 4 or T.bad(opts):
                continue
            rnd.shuffle(opts)
            why = explain(idx, f["chapter"], f["answer"], f"The picture shows {f['answer']} ({f['group'].lower()}).")
            iid = f"pcp:{f['_id']}"
            produced.add(iid)
            await d.wc_factory_items.update_one({"_id": iid}, {"$set": {**base, "card_id": card_id(iid), "topic": f["group"], "ref": f"{f['group']} ",
                "stem": "Which of these is shown in the picture?", "options": opts, "key": opts.index(f["answer"]), "explain": why,
                "picture": {"id": f["_id"], "marks": [], "title": f["group"], "credit": f["credit"], "target": ""}}}, upsert=True)
            made[f["chapter"]] += 1
    stale = await d.wc_factory_items.update_many({"batch": BATCH, "status": "ready", "_id": {"$nin": sorted(produced)}},
                                                 {"$set": {"status": "held", "why": "no longer made from its picture (stricter checks)"}})
    for ch, n in sorted(made.items()):
        print(f"{ch[:40]:40} {n}")
    print("cards", sum(made.values()), "held as no longer made", stale.modified_count)


async def report(only=""):
    d = C.db()
    st = Counter()
    async for f in d[FIGS].find({}, {"kind": 1, "status": 1}):
        st[(f["kind"], f["status"])] += 1
    print(dict(st))
    by = Counter()
    async for it in d.wc_factory_items.find({"batch": BATCH, "status": "ready"}, {"subject": 1, "chapter": 1}):
        by[(it["subject"], it["chapter"])] += 1
    for k, n in sorted(by.items()):
        print(f"  {k[0]:9} {k[1][:40]:40} {n}")
    cost = await d.wc_factory_cost.aggregate([{"$match": {"step": {"$regex": "^pc-"}}}, {"$group": {"_id": "$step", "usd": {"$sum": "$usd"}, "n": {"$sum": 1}}}]).to_list(None)
    print(cost)


if __name__ == "__main__":
    step, only = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else "")
    asyncio.run({"collect": collect, "check": check, "cards": cards, "report": report}[step](only))
