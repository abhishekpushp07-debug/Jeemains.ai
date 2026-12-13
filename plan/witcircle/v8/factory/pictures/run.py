"""Biology pictures, the run: for each chapter, (1) labelled diagrams from Wikimedia Commons become lettered pictures,
(2) NCERT's example organisms and types get photos, (3) two eye-models from different makers check every letter and
every photo (the strong model settles a disagreement; anything still unsure is dropped), (4) cards are made from the
book's own names, with NCERT's own sentence as the explanation. Every step is saved, so a stopped run continues.

    cd /app/plan/witcircle/v8/factory && python3 pictures/run.py collect [chapter]   # free: search, read, letter
    cd /app/plan/witcircle/v8/factory && python3 pictures/run.py check                # eye-model checks (paid, cheap)
    cd /app/plan/witcircle/v8/factory && python3 pictures/run.py cards                # free: the cards
    cd /app/plan/witcircle/v8/factory && python3 pictures/run.py report
"""
import asyncio
import base64
import hashlib
import io
import random
import re
import sys
from collections import Counter
from pathlib import Path

import httpx
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
import common as C  # noqa: E402
import commons as W  # noqa: E402
import ncert_index as N  # noqa: E402
import raster_labels as RL  # noqa: E402
import svg_labels as S  # noqa: E402
import topics as T  # noqa: E402
from pipeline import FIG_OUT  # noqa: E402

BATCH = "bio-pictures-1"
MIN_PHOTO_W = 640
READ_V = 5  # how labels are read; a diagram read the older way is read again (its earlier reading kept in "previous")
GENERIC = {"cell", "cells", "system", "network", "synthesis", "structure", "tissue", "organ", "protein", "proteins", "water", "energy",
           "light", "layer", "region", "area", "part", "side", "top", "bottom", "inside", "outside", "front", "back", "left", "right",
           "upper", "lower", "inner", "outer", "figure", "diagram", "key", "membrane", "fluid", "blood", "food", "air", "plant", "animal",
           "male", "female", "body", "head", "tail", "base", "wall", "space", "process", "time", "stage", "phase", "type", "form",
           "anterior", "posterior", "superior", "inferior", "border", "lateral", "medial", "view", "section", "normal", "label",
           # alone, these name no one part ("Artery": which one?)
           "artery", "arteries", "vein", "veins", "vessel", "vessels", "nerve", "nerves", "muscle", "muscles", "bone", "bones",
           "gland", "glands", "duct", "ducts", "valve", "valves", "fibre", "fibres", "fiber", "fibers", "cavity", "chamber", "lobe",
           "tube", "sac", "opening", "surface", "end", "starch", "common"}
SEM = asyncio.Semaphore(5)  # model calls at once


def pid(title: str) -> str:
    return "wm-" + hashlib.sha256(title.encode()).hexdigest()[:14]


def card_id(item_id: str) -> str:
    return "wcf-" + hashlib.sha256(item_id.encode()).hexdigest()[:16]


HEAD_NOT = {"left", "right", "common", "upper", "lower", "inner", "outer", "major", "minor", "anterior", "posterior", "superior",
            "inferior", "lateral", "medial", "pulmonary", "coronary", "and", "of", "the", "with", "to", "in"}
_CORPUS: list = []


def known(form: str, text: str) -> bool:
    """NCERT names it: the whole phrase in the chapter, or a phrase whose last word (the thing itself) is in the
    chapter and whose other main words are in NCERT Biology ("Superior vena cava"); a phrase ending in a describing
    word ("Left pulmonary", "Left common") is a piece of a longer label and is not."""
    n = N.norm(form).strip()
    if len(n) < 4:
        return False
    if f" {n} " in f" {text} ":
        return True
    ws = n.split()
    if not 1 <= len(ws) <= 5 or len(set(ws)) < len(ws) or ws[-1] in HEAD_NOT or len(ws[-1]) < 4 or (len(ws) > 1 and re.search(r"(al|ar|ic|ous|ive|ior)$", ws[-1])):
        return False
    if not _CORPUS:
        _CORPUS.append(" " + " ".join(v["norm"] for v in N.load().values()) + " ")
    main = [w for w in ws[:-1] if len(w) >= 4 and w not in HEAD_NOT]
    return f" {ws[-1]} " in f" {text} " and all(f" {w} " in _CORPUS[0] for w in main)


SHORT_OK = {"of", "in", "to", "an", "a", "on", "by", "at", "or", "as", "and"}


def name_ok(name: str) -> bool:
    """A real label, not OCR noise: letters, digits and ordinary marks only; a word of one or two letters is a little
    word (of, in) or a capital letter ("A band", "Z line", "M phase")."""
    if re.search(r"[^A-Za-z0-9 ,()'’+\-/.αβγδ₀-₉²³⁺]", name) or name[:1] in "'’(-.,":
        return False
    if re.search(r"(?i)\bfig(ure)?\b", name):  # "fig.2 Female": a figure's own caption, not a part
        return False
    if re.match(r"(?i)(of|with|and|the|in|to|for|from|by|on|at|or)\b", name):  # "Of clitoris", "With sequence": a label's tail
        return False
    return all(len(w) > 2 or w.lower() in SHORT_OK or w.isupper() or w.isdigit() or re.fullmatch(r"[A-Z][a-z]", w)  # Na, Ca
               for w in re.findall(r"[A-Za-z0-9]+", name))


def chapter_accept(idx: dict, chapter: str):
    """form -> the name as the card will show it, when NCERT's chapter prints it."""
    text = idx[chapter]["norm"]

    def accept(form: str):
        n = N.norm(form)
        one = n.split()
        if not known(form, text) or not name_ok(form):
            return None
        if len(one) == 1 and (one[0] in GENERIC or re.search(r"(al|ar|ic|ous|ive|ed|ing|ior)$", one[0])):
            return None  # a word cut from a longer label ("Nuclear", "Cell"), or a describing word
        return form[:1].upper() + form[1:]
    return accept


def best_chapter(idx: dict, labels: list, wanted: str) -> tuple:
    """The chapter whose NCERT text names most of the labels (the searching chapter wins a tie)."""
    def hits(ch):
        t = idx[ch]["norm"]
        return sum(any(known(f, t) for f in S.forms(l["text"])) for l in labels)
    scores = {ch: hits(ch) for ch in idx}
    top = max(scores.values())
    ch = wanted if scores[wanted] == top else max(scores, key=scores.get)
    return ch, scores[ch]


def lettered_jpeg(png: Image.Image, marks: list, width: int = 900) -> str:
    """The picture as the app shows it (letters in circles), for the eye-model check."""
    img = png.convert("RGB").copy()
    d = ImageDraw.Draw(img)
    f = ImageFont.load_default(size=22)
    for m in marks:
        d.ellipse([m["x"] - S.R, m["y"] - S.R, m["x"] + S.R, m["y"] + S.R], fill="white", outline="#B45309", width=3)
        d.text((m["x"], m["y"]), m["letter"], fill="black", font=f, anchor="mm")
    k = min(1.0, width / img.width)
    if k < 1:
        img = img.resize((round(img.width * k), round(img.height * k)), Image.LANCZOS)
    out = io.BytesIO()
    img.save(out, "JPEG", quality=80)
    return base64.b64encode(out.getvalue()).decode()


async def save(figs, rec: dict):
    await figs.replace_one({"_id": rec["_id"]}, rec, upsert=True)


async def collect_labels(c, d, idx, chapter):
    figs = d.wc_factory_figures
    queries = list(T.LABEL.get(chapter, []))
    for cap in idx[chapter]["captions"]:
        queries += caption_queries(cap["text"]) if cap.get("text") else []
    for head in C.ncert_topics(idx[chapter]["code"]):  # and every section of the chapter ("6.2 The Stem")
        queries += caption_queries(re.sub(r"^[\d.]+\s+", "", head))
    for query in dict.fromkeys(q.lower() for q in queries):
        found = [(t, i, "svg") for t, i in (await W.info(c, await W.search(c, query, "drawing", 15))).items()]
        found += [(t, i, "raster") for t, i in (await W.info(c, await W.search(c, query, "bitmap", 10), 2400)).items()]
        for t, i, src in found:
            old = await figs.find_one({"_id": pid(t)})
            if not i["ok"] or (old and (old.get("v") == READ_V or old.get("status") != "skipped")):  # only skipped ones are read again
                continue
            if src == "svg" and i["mime"] != "image/svg+xml" or src == "raster" and (i["mime"] not in ("image/png", "image/jpeg") or i["w"] < 900 or not i.get("thumb")):
                continue
            data = await W.download(c, i["url"] if src == "svg" else i["thumb"])
            try:  # a file the drawing library cannot draw (it panics) is left out, not the run
                r = (S.read(data) if src == "svg" else RL.read(data)) if data else {}
            except BaseException as e:  # pyo3 PanicException is a BaseException
                if isinstance(e, (KeyboardInterrupt, SystemExit)):
                    raise
                r = {}
            ocr = src == "svg" and not r and data
            if ocr:  # the SVG's labels are drawn as shapes: draw it and read them (OCR)
                try:
                    png = await asyncio.to_thread(S.raster, data)
                except BaseException as e:  # noqa: BLE001
                    if isinstance(e, (KeyboardInterrupt, SystemExit)):
                        raise
                    png = b""
                r = await asyncio.to_thread(RL.read, png) if png else {}
            rec = {"_id": pid(t), "kind": "label", "src": src, "title": t, "query": query, "credit": W.credit(i), "page": i["page"], "licence": i["licence"], "desc": i["desc"],
                   "v": READ_V, **({"ocr": True} if ocr else {}), **({"previous": {k: v for k, v in old.items() if k != "previous"}} if old else {})}
            if not r:
                await save(figs, {**rec, "status": "skipped", "why": "no text labels"})
                continue
            ch, score = best_chapter(idx, r["labels"], chapter)
            words = [l for l in r["labels"] if len(N.norm(l["text"]).split()) <= 6]
            marks = S.letters(r, chapter_accept(idx, ch), 8) if score >= 4 and score >= 0.5 * len(words) else []
            names = {m["text"].lower() for m in marks}
            if len(names) < 4:
                await save(figs, {**rec, "status": "skipped", "why": f"{len(names)} NCERT-named labels"})
                continue
            twin = await figs.find_one({"chapter": ch, "kind": "label", "status": {"$ne": "skipped"}, "names": {"$in": sorted(names)}})
            if twin and len(names & set(twin["names"])) >= 0.7 * min(len(names), len(twin["names"])):
                await save(figs, {**rec, "status": "skipped", "why": f"same diagram as {twin['_id']}"})
                continue
            FIG_OUT.mkdir(parents=True, exist_ok=True)
            r["png"].save(FIG_OUT / f"{rec['_id']}.png")
            await save(figs, {**rec, "chapter": ch, "status": "lettered", "names": sorted(names),
                                   "marks": [{k: m[k] for k in ("letter", "x", "y", "text", "how")} for m in marks],
                                   "w": r["png"].width, "h": r["png"].height})
            print(f"  label {ch[:28]:28} {t[5:60]:56} {len(marks)} letters", flush=True)


PHOTOS_EACH = 5  # photos kept per organism or structure (different photos: the same answer, a new picture)


def caption_queries(text: str) -> list:
    """NCERT's own figure captions as searches, so every figure topic of the chapter is looked for:
    "T.S. of stem : (a) Dicot (b) Monocot" -> "dicot stem cross section", "monocot stem cross section"."""
    t = re.sub(r"\bT\.\s?S\.?", "cross section", text)
    t = re.sub(r"\bL\.\s?S\.?", "longitudinal section", t)
    t = re.sub(r"\bV\.\s?S\.?", "vertical section", t)
    t = re.sub(r"(?i)diagrammatic (representation|view|sketch)( of)?|diagram (showing|of)|showing|a sketch of|schematic( diagram)?( of)?|representation of", " ", t)
    base, _, rest = t.partition(":")
    variants = [v.strip(" ,;.") for v in re.split(r"\([a-h]\)", rest) if v.strip(" ,;.")] if re.search(r"\([a-h]\)", rest) else []
    out = [f"{v} {base}" for v in variants[:4]] if variants else [t]
    clean = []
    for q in out:
        q = re.sub(r"\([^)]*\)|[^A-Za-z0-9 \-]", " ", q)
        words = [w for w in q.split() if w.lower() not in {"of", "the", "a", "an", "in", "and", "with", "its", "their"}]
        vague = {"cross", "section", "longitudinal", "vertical", "diagram", "structure", "parts", "different", "major", "types", "various"}
        if 1 <= len(words) <= 7 and any(w.lower() not in vague for w in words):
            clean.append(" ".join(words).lower() + " diagram")
    return clean


async def collect_photos(c, d, idx, chapter):
    figs = d.wc_factory_figures
    for group, entries in T.GROUPS.get(chapter, {}).items():
        for e in entries:
            name, query = (e, e) if isinstance(e, str) else e
            if N.norm(name) not in idx[chapter]["norm"] and N.norm(name.split()[0]) not in idx[chapter]["norm"]:
                print(f"  photo {chapter[:28]:28} {name}: not in NCERT's chapter, left out", flush=True)
                continue
            have = await figs.count_documents({"kind": "photo", "chapter": chapter, "answer": name})
            if have >= PHOTOS_EACH:
                continue
            titles = await W.search(c, query, "bitmap", 12)
            infos = await W.info(c, titles)
            key = N.norm(query.split()[0])
            got = 0
            for t, i in infos.items():
                if have + got >= PHOTOS_EACH:
                    break
                if not i["ok"] or i["mime"] not in ("image/jpeg", "image/png") or i["w"] < MIN_PHOTO_W or not i.get("thumb"):
                    continue
                if key not in N.norm(t + " " + i["desc"]) or await figs.find_one({"_id": pid(t)}):
                    continue
                data = await W.download(c, i["thumb"])
                try:
                    img = W.flat(data)
                except Exception:  # noqa: BLE001
                    continue
                FIG_OUT.mkdir(parents=True, exist_ok=True)
                img.save(FIG_OUT / f"{pid(t)}.png")
                await figs.insert_one({"_id": pid(t), "kind": "photo", "title": t, "query": query, "credit": W.credit(i), "page": i["page"],
                                       "licence": i["licence"], "chapter": chapter, "group": group, "answer": name, "status": "found",
                                       "w": img.width, "h": img.height})
                got += 1
            print(f"  photo {chapter[:28]:28} {name}: {got} found", flush=True)


async def collect(only: str = ""):
    d, idx = C.db(), N.load()
    async with httpx.AsyncClient() as c:
        for chapter in N.CHAPTERS:
            if only and only != chapter:
                continue
            print(chapter, flush=True)
            await collect_labels(c, d, idx, chapter)
            await collect_photos(c, d, idx, chapter)


LABEL_SYS = ("You check lettered biology diagrams for a NEET (India) quiz. Each circled letter was put where the diagram's own "
             "label was, at the end of its pointer line (or on the part itself). Judge only from the picture and your biology.")
LABEL_ASK = ("Names (in no order): {names}.\nFor each letter {letters}, which name does its pointer line or position mark? "
             "Use \"unclear\" if you cannot tell. Also: is the picture clear and correct enough for a student on a phone?\n"
             "JSON only: {{\"letters\": {{\"A\": \"name or unclear\", ...}}, \"clear\": true or false}}")
PHOTO_SYS = "You check pictures for a NEET (India) biology quiz card that asks: Which of these is shown in the picture?"
PHOTO_ASK = ("The picture is from a photo library page titled \"{title}\"; the library says it shows {answer} ({group}). The card's "
             "options: {answer}, {others}.\nJudge only these: typical: does it look like {answer} as NCERT describes it (the organism "
             "or its characteristic part, not a tiny, odd or damaged detail)? sharp: in focus, well lit, the subject easy to see on a "
             "phone? distinguishable: could a student who studied NCERT tell it from the other options? text_gives_name: does any "
             "visible text in the picture name it?\nJSON only: {{\"typical\": true or false, \"sharp\": true or false, "
             "\"distinguishable\": true or false, \"text_gives_name\": true or false}}")
PHOTO_V = 2


async def look(d, step, model, system, text, b64):
    async with SEM:
        for attempt in range(3):
            try:
                return C.parse(await C.call(d, step, model, system, text, [b64]))
            except Exception as e:  # noqa: BLE001
                print(f"    {model[1]} {step}: {type(e).__name__}: {str(e)[:120]}", flush=True)
                await asyncio.sleep(8 * (attempt + 1))
    return {}


FIT_SYS = "You decide which pictures suit NEET (India) biology practice cards, following NCERT's Class 11 and 12 books."
FIT_ASK = ("NCERT chapter: {chapter}.\nPicture: {title}\nDescription: {desc}\nIts labels: {labels}\nIs this a diagram of something NCERT's "
           "chapter teaches (not a research figure, workflow, news chart or another subject)?\nJSON only: {{\"fits\": true or false}}")


async def fits(d, f) -> bool:
    """A text-only check (cheap): does the diagram belong to the chapter's NCERT syllabus at all?"""
    ask = FIT_ASK.format(chapter=f["chapter"], title=f["title"][5:], desc=(f.get("desc") or "")[:300], labels=", ".join(m["text"] for m in f["marks"]))
    async with SEM:
        for attempt in range(3):
            try:
                return bool(C.parse(await C.call(d, "pic-fit", C.CHEAP, FIT_SYS, ask)).get("fits"))
            except Exception:  # noqa: BLE001
                await asyncio.sleep(8 * (attempt + 1))
    return False


OTHER_LANGUAGE = re.compile(r"[-_ (.](?!en\b)[a-z]{2}(-[a-z]+)?\)?\.(svg|png|jpe?g)$", re.I)


async def check_label(d, f):
    if re.search(r"screenshot|screen shot|\blogo\b|\bicon\b|\bstamp\b|poster|slide \d|lecture", f["title"], re.I):
        await d.wc_factory_figures.update_one({"_id": f["_id"]}, {"$set": {"status": "held", "why": "a screenshot, slide or poster, not a diagram"}})
        return
    if OTHER_LANGUAGE.search(f["title"]) and not re.search(r"[-_ (.]en\)?\.(svg|png|jpe?g)$", f["title"], re.I):
        await d.wc_factory_figures.update_one({"_id": f["_id"]}, {"$set": {"status": "held", "why": "labels not in English"}})
        return
    if not await fits(d, f):
        await d.wc_factory_figures.update_one({"_id": f["_id"]}, {"$set": {"status": "held", "why": "not in the chapter's NCERT syllabus"}})
        print(f"  {f['_id']} {f['chapter'][:24]:24} off the syllabus: {f['title'][5:50]}", flush=True)
        return
    png = Image.open(FIG_OUT / f"{f['_id']}.png")
    names = sorted({m["text"] for m in f["marks"]})
    ask = LABEL_ASK.format(names=", ".join(random.Random(f["_id"]).sample(names, len(names))), letters=", ".join(m["letter"] for m in f["marks"]))
    b64 = lettered_jpeg(png, f["marks"])
    a, b = await asyncio.gather(look(d, "pic-label", C.CHEAP, LABEL_SYS, ask, b64), look(d, "pic-label", C.CHEAP2, LABEL_SYS, ask, b64))
    keep, unsure = [], []
    for m in f["marks"]:
        va, vb = [N.norm(str((x.get("letters") or {}).get(m["letter"], ""))) for x in (a, b)]
        ours = N.norm(m["text"])
        (keep if va == ours and vb == ours else unsure if ours in (va, vb) else []).append(m)
    if unsure:
        s = await look(d, "pic-label-strong", C.STRONG, LABEL_SYS, ask, b64)
        keep += [m for m in unsure if N.norm(str((s.get("letters") or {}).get(m["letter"], ""))) == N.norm(m["text"])]
    clear = bool(a.get("clear")) or bool(b.get("clear"))
    # four or more letters both eye-models (or the strong one) place exactly where the diagram's author did
    ok = len({m["text"].lower() for m in keep}) >= 4
    await d.wc_factory_figures.update_one({"_id": f["_id"]}, {"$set": {"status": "ready" if ok else "held", "kept": sorted(m["letter"] for m in keep),
                                                                       "check": {"a": a, "b": b, "clear": clear}}})
    print(f"  {f['_id']} {f['chapter'][:24]:24} kept {len(keep)}/{len(f['marks'])} clear {clear}", flush=True)


async def check_photo(d, f, others):
    png = Image.open(FIG_OUT / f"{f['_id']}.png")
    k = min(1.0, 900 / png.width)
    img = png.resize((round(png.width * k), round(png.height * k))) if k < 1 else png
    buf = io.BytesIO()
    img.convert("RGB").save(buf, "JPEG", quality=80)
    b64 = base64.b64encode(buf.getvalue()).decode()
    ask = PHOTO_ASK.format(title=f["title"][5:], answer=f["answer"], group=f["group"], others=", ".join(others))

    def good(x):
        return all(bool(x.get(k)) for k in ("typical", "sharp", "distinguishable")) and not x.get("text_gives_name")
    a = await look(d, "pic-photo", C.CHEAP, PHOTO_SYS, ask, b64)
    b = await look(d, "pic-photo", C.CHEAP2, PHOTO_SYS, ask, b64) if good(a) else {}
    ok = good(a) and good(b)
    await d.wc_factory_figures.update_one({"_id": f["_id"]}, {"$set": {"status": "ready" if ok else "held", "check": {"a": a, "b": b}, "check_v": PHOTO_V, "others": others,
                                                                       **({"check_before": f["check"]} if f.get("check") else {})}})
    print(f"  {f['_id']} {f['chapter'][:24]:24} {f['answer'][:24]:24} {'ready' if ok else 'held'}", flush=True)


def options_for(f, pool: list, rnd) -> list:
    others = [n for n in pool if n != f["answer"]]
    return rnd.sample(others, min(3, len(others)))


async def check():
    d = C.db()
    jobs = [check_label(d, f) async for f in d.wc_factory_figures.find({"kind": "label", "status": "lettered"})]
    await asyncio.gather(*jobs)
    pools = await group_pools(d)
    jobs = []
    async for f in d.wc_factory_figures.find({"kind": "photo", "context_only": {"$ne": True}, "$or": [{"status": "found"}, {"status": "held", "check_v": {"$ne": PHOTO_V}}]}):
        jobs.append(check_photo(d, f, options_for(f, pools[(f["chapter"], f["group"])], random.Random(f["_id"]))))
    await asyncio.gather(*jobs)


async def group_pools(d) -> dict:
    """(chapter, group) -> the answers it has photos for; a group with fewer than 4 borrows from its chapter."""
    pools = {}
    async for f in d.wc_factory_figures.find({"kind": "photo", "context_only": {"$ne": True}}, {"chapter": 1, "group": 1, "answer": 1}):
        pools.setdefault((f["chapter"], f["group"]), set()).add(f["answer"])
    by_ch = {}
    for (ch, _), names in pools.items():
        by_ch.setdefault(ch, set()).update(names)
    return {k: sorted(v if len(v) >= 4 else by_ch[k[0]]) for k, v in pools.items()}


CASE = {"TRNA": "tRNA", "MRNA": "mRNA", "RRNA": "rRNA", "SNRNA": "snRNA", "HNRNA": "hnRNA"}
KEEP_CAPS = {"DNA", "RNA", "ATP", "ADP", "NADP", "NADPH", "NADH", "FADH", "FADH2", "GTP", "SA", "AV", "RBC", "WBC", "HIV", "AIDS", "PCR",
             "ELISA", "LH", "FSH", "ADH", "ACTH", "TSH", "GH", "MSH", "ANF", "PS", "PSI", "PSII", "ETS", "ER", "RER", "SER", "CO2", "O2", "H2O"}


def tidy(name: str) -> str:
    """A label as a card option: "SPORE" -> "Spore", "TRNA" -> "tRNA" (an option alone in capitals gives itself away);
    abbreviations (DNA, ATP, SA node) stay as they are."""
    name = re.sub(r"(?<=\w)\(", " (", name)  # "Sporophyte(tree)" -> "Sporophyte (tree)"
    name = re.sub(r"\bCO,(?=\s|$)", "CO₂", name)  # the 2 read as a comma ("CO, enters the Calvin Cycle", iteration 233)
    if name.upper() in CASE:
        return CASE[name.upper()]
    words = name.split()
    if name.isupper() and any(len(w) > 3 and w.strip("()+-") not in KEEP_CAPS for w in words):
        t = " ".join(w if w.strip("()+-,") in KEEP_CAPS else w.lower() for w in words)
        return t[:1].upper() + t[1:]  # "SA node", not "Sa node"
    # Title Case, whole or in part, as some diagrams print it ("Middle Lamella", "Red Blood Cell with antigen", "ATP
    # Synthase subunits"): sentence case as NCERT writes it; abbreviations and people's names kept ("Loop of Henle",
    # "Islets of Langerhans", "Bundle of His") (iterations 232-233)
    if len(words) >= 2 and not name.isupper():
        def keep(i: int, w: str) -> bool:
            core = w.strip("()+-,")
            return (i == 0 or not re.fullmatch(r"[A-Z][a-z]+(['’]s)?", core) or core in KEEP_CAPS or core in PEOPLE
                    or re.sub(r"['’]s$", "", core) in PEOPLE)
        return " ".join(w if keep(i, w) else w.lower() for i, w in enumerate(words))
    return name


# people (and places) in biology's names: kept capitalised in sentence case
PEOPLE = {"Henle", "Malpighi", "Malpighian", "Golgi", "Sertoli", "Leydig", "Graafian", "Purkinje", "Eustachian", "Fallopian", "Cowper",
          "Bartholin", "Peyer", "Brunner", "Langerhans", "Haversian", "Volkmann", "Ranvier", "Schwann", "Nissl", "Bowman", "Casparian",
          "Krebs", "Calvin", "Hatch", "Slack", "Kranz", "Broca", "Wernicke", "Sylvius", "Monro", "Cajal", "Corti", "Reissner", "Meissner",
          "Pacinian", "Auerbach", "Darwin", "Mendel", "Pasteur", "Miller", "Golgi's", "Bowman's", "Cowper's", "Peyer's", "Brunner's", "His",
          # Physics and Chemistry (pictures_pc/ uses the same tidy)
          "Newton", "Kepler", "Doppler", "Bernoulli", "Pascal", "Archimedes", "Hooke", "Joule", "Watt", "Volta", "Galvani", "Daniell", "Nernst",
          "Hess", "Haber", "Ostwald", "Chatelier", "Hund", "Pauli", "Lewis", "Werner", "Ziegler", "Natta", "Grignard", "Wurtz", "Fittig",
          "Friedel", "Crafts", "Kolbe", "Reimer", "Tiemann", "Cannizzaro", "Hofmann", "Gabriel", "Sandmeyer", "Gattermann", "Clemmensen",
          "Wolff", "Kishner", "Tollens", "Fehling", "Benedict", "Lassaigne", "Kjeldahl", "Dumas", "Carius", "Kohlrausch", "Arrhenius",
          "Freundlich", "Tyndall", "Brownian", "Schottky", "Frenkel", "Zener", "Hall", "Hertz", "Maxwell", "Lorentz", "Ampere", "Ampère",
          "Biot", "Savart", "Gauss", "Huygens", "Fresnel", "Fraunhofer", "Brewster", "Malus", "Einstein", "Compton", "Millikan", "Davisson",
          "Germer", "Franck", "Geiger", "Marsden", "Balmer", "Lyman", "Paschen", "Brackett", "Pfund", "Celsius", "Fahrenheit", "Kelvin",
          "Faraday", "Coulomb", "Ohm", "Lenz", "Fleming", "Bohr", "Rutherford", "Thomson", "Planck", "Young", "Waals", "Leclanché", "Bunsen",
          "Liebig", "Mohr", "Wheatstone", "Kirchhoff", "Weston", "Earth", "Sun", "Moon", "Ghats", "Himalaya", "Himalayas", "India", "Indian",
          # in pictures' titles (iteration 234): people, and groups of living things NCERT capitalises
          "Wiggers", "Slack", "Hatch–Slack", "Porifera", "Cnidaria", "Ctenophora", "Platyhelminthes", "Aschelminthes", "Annelida", "Arthropoda",
          "Mollusca", "Echinodermata", "Hemichordata", "Chordata", "Fabaceae", "Solanaceae", "Liliaceae", "Brassicaceae", "Poaceae",
          "Monera", "Protista", "Fungi", "Plantae", "Animalia", "Oxytropis"}


def lead(text: str) -> str:
    """A label inside a sentence ("Which letter marks the ...?"): its first letter lowered, unless it begins with an
    abbreviation or a person's name ("SA node", "His bundle", "Golgi apparatus") (iteration 233: "the his bundle")."""
    words = text.split()
    first = re.sub(r"['’]s$", "", words[0].strip("()")) if words else ""
    if text[:2].isupper() or first in PEOPLE or first in KEEP_CAPS or re.search(r"[0-9+\-₀-₉⁺⁻]", first):  # "Na+ channel", "Ca2+ ions"
        return text
    return text[:1].lower() + text[1:]


# two letters' centres at least 13 px apart where a figure is shown smallest: 124 px high, and 248 px wide (the
# solo picture area on a 340 px phone; iteration 233 measured it, 300 was too generous)
GAP_PX, SMALLEST_H, SMALLEST_W = 13, 124, 248


def spaced(marks: list, prefer: set, w: int, h: int) -> list:
    """The letters a figure shows: none closer to another than GAP_PX on the phone where the figure is shown
    smallest (124 px high, at most 300 px wide), so no letter circle hides another (iterations 231-232: a share of
    the width alone failed on tall, narrow figures). The checked letters (`prefer`) are kept first; a letter too
    close to one already kept is left off the picture, and no card asks about it."""
    gap = GAP_PX / min(SMALLEST_W / w, SMALLEST_H / h)
    out = []
    for m in sorted(marks, key=lambda m: m["letter"] not in prefer):
        if all(((m["x"] - o["x"]) ** 2 + (m["y"] - o["y"]) ** 2) ** 0.5 >= gap for o in out):
            out.append(m)
    return sorted(out, key=lambda m: m["letter"])


def clean_title(raw: str, fallback: str = "Figure") -> str:
    """A picture's title from its Commons file name, readable: "The botanical atlas (Plate XXI) (7166140497)" -> "The
    botanical atlas", "Snail diagram-en edit1" -> "Snail diagram", "Gray's 7 (ovum maturation)" -> "Ovum maturation"."""
    t = re.sub(r"^File:", "", raw)
    t = re.sub(r"\.(svg|png|jpe?g|gif|tiff?)$", "", t, flags=re.I).replace("_", " ")
    t = re.sub(r"^(Blausen \d+|\d{4}|Gray'?s? ?\d+|PSM\s+(V\d+\s+)?D\d+|CRUK\s+\d+)\s*", "", t, flags=re.I)
    # makers' tags left in a file name: "Thermos (PSF)", "Thermometer CF", "... CRUK" (iteration 226); a known typo
    t = re.sub(r"\s*\((PSF|CF|CRUK)\)|\s+\b(PSF|CF|CRUK)\b(\s+\d+)?", " ", t).replace("Pituiary", "Pituitary")
    t = re.sub(r"(?i)\bMIT\s+[\d.]+\b|\b(fall|spring|summer|winter)\s+\d{4}\b|\bfig\.?\s*\d+[a-z]?\b", " ", t)
    t = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", t)  # "SynapseIllustration2" -> "Synapse Illustration2"
    t = re.sub(r"(?<=[A-Za-z]{3})\d+\b|\s+\d+$", "", t)  # "Neuron3", "Wiggers Diagram 2"
    t = re.sub(r"(?i)(?<=[a-z])(pathway|diagram|cycle|structure|illustration)\b", r" \1", t)  # "Slackpathway"
    t = re.sub(r"\((\d{6,}|plate [ivxlc\d]+|en|english)\)", " ", t, flags=re.I)
    t = re.sub(r"(?i)[\s-]+(en|english)\b|\bedit\d*\b|\bsvg\b|\b\d{1,2}-\d{4}\b|\bv\d+\b", " ", t)
    t = re.sub(r"^\((.*)\)$", r"\1", " ".join(t.split()).strip(" -,")).strip()
    t = re.sub(r"\s*\(\s*([^)]*)\)\s*$", lambda m: f" ({m.group(1)})" if m.group(1) else "", t).strip()
    t = re.sub(r"(?i)\s*\bfor quizzing\b|-\d+\b", "", t).strip(" -")
    if len(re.sub(r"[^A-Za-z]", "", t)) < 4 or any(len(w) > 20 for w in t.split()):  # "CRUK 299", "Conductionsystemofthe…": the topic
        t = fallback
    t = t[:1].upper() + t[1:]
    if t.startswith("NCERT Figure"):
        return t  # NCERT's own caption, as the book prints it
    # a title as a student reads it (iteration 234: 660 live picture cards had working names or Title Case): no
    # working words ("Mature Flower Image", "Oogenesis Labeled", "... with Labels", "—Etc", "(cropped)"), no stray
    # prefix ("Mechanisms of Drug Actions, - Human Circulatory System"), working names given a real one, sentence case
    # with people's and groups' names kept ("Hatch–Slack pathway", "Wiggers diagram", "Porifera and Cnidaria")
    t = re.sub(r"^.*,\s*-\s+", "", t)
    t = re.sub(r"(?i)\s*\((cropped|labell?ed)\)|\s+with labels\b|\s+labell?ed\b|\s+image\b|\s*—\s*etc\b", "", t).strip(" -—,")
    t = re.sub(r"\s+-\s+", ", ", t)  # "Female genital system - Sagittal view" -> "Female genital system, sagittal view"
    t = re.sub(r"\bHatch[\s-]+Slack\b", "Hatch–Slack", t)
    t = WORKING.get(t, t) or fallback
    t = tidy(t)
    return t[:1].upper() + t[1:]


# a file's working name, not a title a student can read (iteration 234); "" falls back to the topic
WORKING = {"Ovule-Gymno-Angio": "Ovules of gymnosperms and angiosperms", "Classification Organization": ""}


def explanation(idx, chapter, term, fallback):
    """NCERT's sentence about the part, never one of NCERT's own exercise questions."""
    s = N.sentence_about(idx, chapter, term)
    return s if s and "?" not in s and not re.match(r"^\s*\(?\d+[.)]", s) else fallback


VAGUE_HEAD = {"body", "side", "part", "region", "end", "surface", "flow", "direction", "view", "plane", "area"}
AXIS = {"pressure", "volume", "time", "input", "inputs", "output", "outputs", "rate", "concentration", "temperature", "amount", "level",
        "day", "days", "hormone level", "hormone levels", "blood level"}
HORMONES = {"fsh", "lh", "gnrh", "hcg", "hpl", "estrogen", "oestrogen", "progesterone", "oxytocin", "relaxin", "prolactin", "testosterone"}
EVENT = re.compile(r"(?i)^\d+(st|nd|rd|th)?\s|\b(enters?|leaves|exits?|opens|closes|flows|chance|released|pumps|returns|moves|binds)\b"
                   r"|\bvalves? (open|close)|\bclosing\b|\bstomat?a? opening\b|^nth\b")  # iteration 234: "Stoma closing", "Nth cycle"
FRAGMENT = {"spongy", "palisade", "right bundle", "left bundle", "affected", "unaffected"}


def vague(name: str) -> bool:
    """"Upper body", "Frontal plane": a direction or a view, not a part a student names."""
    ws = N.norm(name).split()
    if " ".join(ws) in AXIS or ws[:1] in (["day"], ["days"]):  # a graph's axis ("Pressure", "Days 4-8"), not a part
        return True
    if sum(w in HORMONES for w in ws) >= 2:  # "FSH LH estrogen": a graph's legend
        return True
    # an event, a count or a cut-off word, not a part (iteration 233): "AV valves close", "2nd cycle", "2 pyruvic acid",
    # "affected 1 in 4 chance", "direction of blood flow", "spongy" (of spongy parenchyma), "right bundle" (of its branch)
    if EVENT.search(name) or " ".join(ws) in FRAGMENT or ws[:1] == ["direction"]:
        return True
    return bool(ws) and ws[-1] in VAGUE_HEAD and all(w in HEAD_NOT or w in {"frontal", "sagittal", "transverse", "front", "back"} for w in ws[:-1])


# two labels read as one that the book also prints side by side ("xylem, phloem"), seen in review (iteration 217)
MERGED = {"xylem phloem", "cuticle upper epidermis", "free fern", "guard cell stoma", "cell wall cytoplasm", "lower epidermis cuticle",
          "epididymis testis", "stigma style"}  # "Stigma style": iteration 234


class Book:
    """NCERT's words in order, to tell a label's half ("Deferens" of vas deferens) or two labels read as one
    ("Epididymis Testis") from a part's name."""
    STOP = {"the", "a", "an", "of", "and", "in", "is", "are", "to", "which", "its", "this", "each", "with", "from", "by", "as",
            "or", "on", "at", "into", "that", "these", "their", "be", "it", "for", "called", "known", "two", "one"}

    def __init__(self, idx, names):
        self.text = re.sub(r"\s+", " ", " " + " ".join(v["norm"] for v in idx.values()) + " ")  # one space between words
        self.words = self.text.split()
        self.at = {}
        for i, w in enumerate(self.words):
            self.at.setdefault(w, []).append(i)
        self.names = names  # every part named in a ready figure, lower case

    def half(self, name: str) -> bool:
        ws = N.norm(name).split()
        if len(ws) != 1 or len(self.at.get(ws[0], [])) < 2:
            return False
        spots = self.at[ws[0]]
        for side in (-1, 1):
            near = Counter(self.words[i + side] for i in spots if 0 <= i + side < len(self.words))
            top = [(w, n) for w, n in near.most_common(3) if w not in self.STOP]
            if top and top[0][1] >= 0.8 * len(spots):
                return True
            # "Corpus" (luteum, callosum, cavernosum): always the first word of a two-word name in the book
            if side == 1 and len(spots) >= 3 and len(top) >= 2 and top[0][1] + top[1][1] >= 0.9 * len(spots):
                return True
        return False

    def joined(self, name: str) -> bool:
        ws = N.norm(name).split()
        if " ".join(ws) in MERGED:
            return True
        if len(ws) < 2 or f" {' '.join(ws)} " in self.text:
            return False

        def known(p):  # a part's name in the figures (plurals too: "testes", "stomata")
            return bool({p, p + "s", p + "es", re.sub(r"a$", "ata", p), re.sub(r"um$", "a", p), p.rstrip("s"), re.sub(r"es$", "is", p)} & self.names)
        generic = {"cell", "cells", "wall", "walls", "layer", "layers", "tissue", "tissues", "region", "area", "lining", "fibres", "fibers", "space"}
        # "Epididymis Testis": two parts' names side by side, never together in the book
        return any(known(" ".join(ws[:k])) and known(" ".join(ws[k:])) and " ".join(ws[k:]) not in generic for k in range(1, len(ws)))


def stem(t: str) -> str:
    """One form for a part's singular and plural: archegonium / archegonia, spore / spores, cortex / cortices."""
    t = t.lower().strip()
    for a, b in (("ia", "ium"), ("ae", "a"), ("ei", "eus"), ("i", "us"), ("ices", "ex"), ("es", ""), ("s", "")):
        if t.endswith(a) and len(t) > len(a) + 3:
            return t[: len(t) - len(a)] + b
    return t


def overlap(a: str, b: str) -> bool:
    a, b = a.lower(), b.lower()
    return a in b or b in a or stem(a) == stem(b)


async def cards():
    d, idx = C.db(), N.load()
    made, produced = Counter(), set()
    names_all = set()
    async for f in d.wc_factory_figures.find({"status": "ready", "kind": "label"}, {"marks": 1, "kept": 1}):
        names_all |= {N.norm(m["text"]) for m in f["marks"] if m["letter"] in set(f.get("kept") or [])}
    book = Book(idx, names_all)
    async for f in d.wc_factory_figures.find({"status": "ready", "context_only": {"$ne": True}}):  # context photos make no card (context.py)
        rnd = random.Random(f["_id"])
        base = {"batch": BATCH, "subject": "Biology", "chapter": f["chapter"], "source": "wikimedia-commons", "tier": "B",
                "credit": f["credit"], "url": f["page"], "holds": [], "status": "ready", "year": None, "steps": {"key": {"verdict": "book label" if f["kind"] == "label" else "two eye-models"}, "explain": {"by": "NCERT sentence"}}}
        if f["kind"] == "label":
            shown = spaced(f["marks"], set(f["kept"]), f["w"], f["h"])
            kept = [m for m in shown if m["letter"] in set(f["kept"]) and name_ok(m["text"]) and not vague(m["text"])
                    and not book.half(m["text"]) and not book.joined(m["text"])]
            # "Corpus" in the figure that also names "Corpus luteum": one label read in halves
            kept = [m for m in kept if not (len(m["text"].split()) == 1 and any(
                m["text"].lower() in o["text"].lower().split() for o in kept if o is not m and len(o["text"].split()) > 1))]
            if len({m["text"].lower() for m in kept}) < 4:
                continue
            kept = [{**m, "text": tidy(m["text"])} for m in kept]
            names = [m["text"] for m in kept]
            title = clean_title(f["title"], f.get("group") or f["chapter"])
            pic = {"id": f["_id"], "marks": [{"letter": m["letter"], "x": m["x"], "y": m["y"]} for m in shown], "title": title, "credit": f["credit"]}
            for i, m in enumerate(kept):
                # no option inside another ("Phospholipid" beside "Phospholipid bilayer"): it would hint or confuse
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
                why = explanation(idx, f["chapter"], m["text"], f"Letter {m['letter']} marks the {lead(m['text'])}, as labelled in the original figure.")
                iid = f"wm:{f['_id']}:{m['letter']}"
                produced.add(iid)
                await d.wc_factory_items.update_one({"_id": iid}, {"$set": {**base, "card_id": card_id(iid), "topic": title, "ref": f"{title} {m['letter']}",
                    "stem": f"Which part is marked {m['letter']} in this figure?", "options": opts, "key": opts.index(m["text"]), "explain": why,
                    "picture": {**pic, "target": m["letter"]}}}, upsert=True)
                made[f["chapter"]] += 1
                if True:  # every part is asked the other way round too ("Which letter marks the ...?")
                    letters = [m["letter"]] + rnd.sample([k["letter"] for k in kept if k["letter"] != m["letter"]], 3)
                    rnd.shuffle(letters)
                    iid = f"wm:{f['_id']}:{m['letter']}:r"
                    produced.add(iid)
                    await d.wc_factory_items.update_one({"_id": iid}, {"$set": {**base, "card_id": card_id(iid), "topic": title, "ref": f"{title} ",
                        "stem": f"Which letter marks the {lead(m['text'])}?",
                        "options": letters, "key": letters.index(m["letter"]), "explain": why, "picture": {**pic, "target": ""}}}, upsert=True)
                    made[f["chapter"]] += 1
        else:
            opts = [f["answer"]] + list(f["others"])
            if len(set(opts)) < 4:
                continue
            rnd.shuffle(opts)
            why = explanation(idx, f["chapter"], f["answer"], f"The picture shows {f['answer']} ({f['group'].lower()}).")
            iid = f"wmp:{f['_id']}"
            produced.add(iid)
            await d.wc_factory_items.update_one({"_id": iid}, {"$set": {**base, "card_id": card_id(iid), "topic": f["group"], "ref": f"{f['group']} ",
                "stem": "Which of these is shown in the picture?", "options": opts, "key": opts.index(f["answer"]), "explain": why,
                "picture": {"id": f["_id"], "marks": [], "title": f["group"], "credit": f["credit"], "target": ""}}}, upsert=True)
            made[f["chapter"]] += 1
    # a card this run no longer makes (stricter rules, a picture held since) is held, not deleted
    stale = await d.wc_factory_items.update_many({"batch": BATCH, "status": "ready", "_id": {"$nin": sorted(produced)}},
                                                 {"$set": {"status": "held", "why": "no longer made from its picture (stricter checks)"}})
    for ch, n in sorted(made.items()):
        print(f"{ch[:40]:40} {n}")
    print("cards", sum(made.values()), "held as no longer made", stale.modified_count)


async def report():
    d = C.db()
    st = Counter()
    async for f in d.wc_factory_figures.find({}, {"kind": 1, "status": 1, "chapter": 1}):
        st[(f["kind"], f["status"])] += 1
    print(dict(st))
    cost = await d.wc_factory_cost.aggregate([{"$match": {"step": {"$regex": "^pic-"}}}, {"$group": {"_id": "$step", "usd": {"$sum": "$usd"}, "n": {"$sum": 1}}}]).to_list(None)
    print(cost)


if __name__ == "__main__":
    step = sys.argv[1]
    asyncio.run({"collect": lambda: collect(sys.argv[2] if len(sys.argv) > 2 else ""), "check": check, "cards": cards, "report": report}[step]())
