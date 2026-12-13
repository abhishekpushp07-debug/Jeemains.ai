"""Biology pictures, pocket 6: context-only photos for the chapters under half (old cards + every new one).
1. mine (free + one cheap call a chapter): the chapter's text cards that show no picture are read for the NCERT things
   their question or explanation names (never only an option); the cheap model keeps those a photo or micrograph shows
   plainly (an organism, organ, tissue, cell, device), with a Commons search phrase;
2. collect (free): Commons photos of them (credited, licence kept), at most EACH ready per thing;
3. check (two cheap eye-models, both must agree): shows that thing typically, sharp on a phone, no visible text or
   labels, suitable for a school book.
These photos make no card of their own (run.py leaves out context_only): attach.py puts them above the questions that
are about them, never where they give the answer away. Nothing is deleted; a photo that fails stays, status "held".

    cd /app/plan/witcircle/v8/factory && python3 pictures/context.py mine|collect|check [chapter]
"""
import asyncio
import base64
import io
import re
import sys
from collections import Counter
from pathlib import Path

import httpx
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
import balance as B  # noqa: E402
import common as C  # noqa: E402
import commons as W  # noqa: E402
import ncert_index as N  # noqa: E402
from attach import specific  # noqa: E402
from run import FIG_OUT, MIN_PHOTO_W, look, pid  # noqa: E402

EACH = 2          # ready photos per thing
TERMS = 14        # things per chapter (mine)
WIDE = 30         # things per chapter after widen (round 2, iteration 234: photo supply, not terms, was short)
LOOK = 9          # photos looked at per thing, at most (was 3 x EACH)
V = 2  # 2: every term judged thing / other (v1 picked broad words)
FIRST = ["Neural Control and Coordination", "Reproductive Health", "Evolution", "Biodiversity and Conservation"]  # the owner's four
STOP = {"the", "a", "an", "of", "in", "on", "and", "or", "is", "are", "was", "were", "be", "by", "to", "for", "with", "as", "at",
        "from", "which", "that", "this", "these", "those", "its", "it", "their", "not", "no", "all", "both", "into", "than",
        "has", "have", "also", "can", "may", "called", "known", "following", "statement", "statements", "correct", "incorrect",
        "true", "false", "option", "options", "answer", "given", "choose", "select", "below", "above", "about", "between"}


async def under_half(d) -> list:
    held = await B.held_ids(d)
    out = []
    for name in N.CHAPTERS:
        ch = await B.load(d, name, held)
        z, pics, _, _ = ch.count()  # nothing waiting: the old cards and every new one
        if pics * 2 < z:
            out.append((name, (z + 1) // 2 - pics))
    out.sort(key=lambda t: (t[0] not in FIRST, -t[1]))
    return out


async def text_cards(d, chapter) -> list:
    ok = {a["_id"] async for a in d.wc_factory_attach.find({"chapter": chapter, "ok": True}, {"_id": 1})}
    old = await d.rf_cards.find({"exam": "NEET", "subject": "Biology", "chapter": chapter, "retired": {"$ne": True}, "diagram": None, "batch": {"$exists": False}},
                                {"_id": 0, "id": 1, "prompt": 1, "options": 1, "explain": 1}).to_list(None)
    new = [{"id": it["card_id"], "prompt": it["stem"], "options": it["options"], "explain": it.get("explain") or ""}
           async for it in d.wc_factory_items.find({"chapter": chapter, "status": {"$in": ["ready", "waiting"]}, "batch": {"$in": ["pilot-1", "bio-text-1"]},
                                                    "picture": {"$exists": False}, "figure": None})]
    return [c for c in old + new if c["id"] not in ok]


def grams(body: str) -> set:
    w = body.split()
    out = set()
    for n in (1, 2, 3):
        for i in range(len(w) - n + 1):
            g = w[i:i + n]
            if g[0] in STOP or g[-1] in STOP or not all(x.isalpha() for x in g):
                continue
            out.add(" ".join(g))
    return out


MINE_SYS = "You help pick photographs for NEET (India) biology practice cards, following NCERT's Class 11 and 12 books."
MINE_ASK = ("NCERT chapter: {chapter}.\nTerms the chapter's questions name: {terms}.\nFor each term: kind \"thing\" only if it "
            "names one specific thing a single clear photograph or microscope image can show (a named organism or group such as "
            "lichens or Plasmodium, an organ, a tissue, a cell, a named structure or plant part, a device, a specimen, a visible "
            "symptom); otherwise \"other\": a process, hormone, chemical or molecule, a broad word (species, organisms, plants, "
            "animals, organs, structures, evolution, growth, diversity, population, habitat, example), a number, law or idea. "
            "For each thing, a short English Wikimedia Commons search phrase that finds a photo of exactly it.\n"
            "JSON only: {{\"terms\": {{\"<term exactly as listed>\": {{\"kind\": \"thing\" or \"other\", \"search\": \"...\"}}}}}}")


async def mine(only=""):
    d, idx = C.db(), N.load()
    for chapter, need in await under_half(d):
        if only and only != chapter:
            continue
        if await d.wc_factory_context_terms.find_one({"_id": chapter, "v": V, "picked.0": {"$exists": True}}):
            continue
        text = idx[chapter]["norm"]
        cnt = Counter()
        for c in await text_cards(d, chapter):
            body, opts = N.norm(c["prompt"] + " " + (c.get("explain") or "")), [N.norm(o) for o in c["options"]]
            for g in grams(body):
                if specific(g) and f" {g} " in f" {text} " and not any(g in o for o in opts):
                    cnt[g] += 1
        top = [(g, k) for g, k in cnt.most_common(220) if k >= 2][:160]  # wide: a chapter's named organisms are often in 2-5 questions
        if not top:
            continue
        ask = MINE_ASK.format(chapter=chapter, terms="; ".join(g for g, _ in top))
        got = {}
        for attempt in range(3):
            try:
                got = C.parse(await C.call(d, "pic-context-mine", C.CHEAP, MINE_SYS, ask))
                if isinstance(got.get("terms"), dict) and got["terms"]:
                    break
            except Exception as e:  # noqa: BLE001
                print(f"  {chapter}: {type(e).__name__}", flush=True)
                await asyncio.sleep(8 * (attempt + 1))
        kinds = got.get("terms") if isinstance(got.get("terms"), dict) else {}
        things = [(g, k) for g, k in top if isinstance(kinds.get(g), dict) and kinds[g].get("kind") == "thing"]
        # "oblongata" when "medulla oblongata" is picked too, with nearly as many questions: one thing read in part
        things = [(g, k) for g, k in things if not any(g != h and f" {g} " in f" {h} " and kh >= 0.8 * k for h, kh in things)]
        picked = [{"term": g, "search": str(kinds[g].get("search") or g)[:80], "cards": k} for g, k in things][:TERMS]
        before = await d.wc_factory_context_terms.find_one({"_id": chapter}, {"picked": 1, "v": 1})
        await d.wc_factory_context_terms.update_one({"_id": chapter}, {"$set": {"v": V, "need": need, "candidates": top, "kinds": kinds, "picked": picked,
                                                                                 **({"before": before} if before else {})}}, upsert=True)
        print(f"{chapter[:40]:40} need {need:4}  " + ", ".join(f"{p['term']} ({p['cards']})" for p in picked), flush=True)


async def widen(only=""):
    """Round 2 (free, no model call): up to WIDE things per chapter under half, from the terms mine() already had judged
    (its stored candidates and kinds); the things picked before stay first."""
    d = C.db()
    for chapter, need in await under_half(d):
        if only and only != chapter:
            continue
        rec = await d.wc_factory_context_terms.find_one({"_id": chapter})
        if not rec or not isinstance(rec.get("kinds"), dict):
            continue
        kinds, top = rec["kinds"], [tuple(t) for t in rec.get("candidates") or []]
        things = [(g, k) for g, k in top if isinstance(kinds.get(g), dict) and kinds[g].get("kind") == "thing"]
        things = [(g, k) for g, k in things if not any(g != h and f" {g} " in f" {h} " and kh >= 0.8 * k for h, kh in things)]
        picked = list(rec.get("picked") or [])
        have = {p["term"] for p in picked}
        for g, k in things:
            if len(picked) >= WIDE:
                break
            if g not in have:
                picked.append({"term": g, "search": str(kinds[g].get("search") or g)[:80], "cards": k})
        if len(picked) > len(rec.get("picked") or []):
            await d.wc_factory_context_terms.update_one({"_id": chapter}, {"$set": {"picked": picked, "need": need, "widened": True,
                                                                                     "before_widen": rec.get("picked") or []}})
        print(f"{chapter[:40]:40} need {need:4}  things {len(rec.get('picked') or [])} -> {len(picked)}", flush=True)


async def collect(only=""):
    d = C.db()
    figs = d.wc_factory_figures
    async with httpx.AsyncClient() as c:
        async for rec in d.wc_factory_context_terms.find({"v": V}):
            chapter = rec["_id"]
            if only and only != chapter:
                continue
            for p in rec["picked"]:
                term = p["term"]
                if SENSITIVE.search(term):
                    continue  # never photographed for students (check_one)
                ready = await figs.count_documents({"kind": "photo", "chapter": chapter, "answer": term, "status": "ready"})
                waiting = await figs.count_documents({"context_only": True, "chapter": chapter, "answer": term, "status": "found"})
                if ready + waiting >= EACH:
                    continue
                tried = await figs.count_documents({"context_only": True, "chapter": chapter, "answer": term})
                if tried >= LOOK:  # enough looked at for one thing
                    continue
                # the model's search phrase first, then the plain term (round 2: one phrase alone found nothing usable
                # for 76 of 287 things)
                titles = []
                for q in dict.fromkeys([p["search"], term, f"{term} photograph"]):
                    titles += [t for t in await W.search(c, q, "bitmap", 15) if t not in titles]
                    if len(titles) >= 30:
                        break
                infos = await W.info(c, titles)
                key = max(N.norm(term).split(), key=len)
                got = 0
                for t, i in infos.items():
                    if ready + waiting + got >= EACH + 1:
                        break
                    if not i["ok"] or i["mime"] not in ("image/jpeg", "image/png") or i["w"] < MIN_PHOTO_W or not i.get("thumb"):
                        continue
                    if key[:6] not in N.norm(t + " " + i["desc"]) or await figs.find_one({"_id": pid(t)}):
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
                    await figs.insert_one({"_id": pid(t), "kind": "photo", "context_only": True, "title": t, "query": p["search"],
                                           "credit": credit, "page": i["page"], "licence": i["licence"], "chapter": chapter,
                                           "group": "Context", "answer": term, "status": "found", "w": img.width, "h": img.height})
                    got += 1
                print(f"  {chapter[:28]:28} {term[:30]:30} {got} found", flush=True)


CTX_SYS = "You check photos shown above NEET (India) biology practice questions, as a picture of what the question is about."
CTX_ASK = ("The photo is from a library page titled \"{title}\"; the library says it shows {term} (NCERT chapter: {chapter}).\n"
           "typical: is {term} itself the clear main subject, looking as NCERT describes it? sharp: in focus, well lit, easy to "
           "see on a phone? text: are there any visible words, letters, labels, arrows or numbers in the picture? suitable: would "
           "it suit a school textbook (no gore, no nudity beyond a textbook's, not a joke or advert)?\n"
           "JSON only: {{\"typical\": true or false, \"sharp\": true or false, \"text\": true or false, \"suitable\": true or false}}")


def good(x) -> bool:
    return bool(x.get("typical")) and bool(x.get("sharp")) and bool(x.get("suitable")) and x.get("text") is False


# never photographed for students (round 2: "genital warts" was collected): a sexual disease's symptoms, genitals;
# NCERT names these and shows no photo of them. A photo found for one is held, reason kept, nothing deleted
SENSITIVE = re.compile(r"(?i)wart|syphilis|gonorrh|herpes|chlamydia|trichomon|genital|vagin|penis|vulva|sexually transmitted|\bstis?\b|\bstds?\b|hepatitis b")


async def check_one(d, f, c):
    if SENSITIVE.search(f["answer"] + " " + f["title"]):
        await d.wc_factory_figures.update_one({"_id": f["_id"]}, {"$set": {"status": "held", "check_v": V,
                                                                           "why": "not shown to students: a sexual disease's symptoms or genitals"}})
        print(f"  {f['_id']} {f['chapter'][:24]:24} {f['answer'][:26]:26} held (sensitive)", flush=True)
        return
    path = FIG_OUT / f"{f['_id']}.png"
    if not path.exists():  # the image cache was wiped (13 Dec 2026): the photo fetched again from the library
        i = (await W.info(c, [f["title"]])).get(f["title"]) or {}
        data = await W.download(c, i["thumb"]) if i.get("ok") and i.get("thumb") else b""
        try:
            W.flat(data).save(path)
        except Exception:  # noqa: BLE001 - gone from the library or unreadable: left as found, tried again next run
            print(f"  {f['_id']} {f['answer'][:26]:26} could not be fetched again", flush=True)
            return
    png = Image.open(path)
    k = min(1.0, 900 / png.width)
    img = png.resize((round(png.width * k), round(png.height * k))) if k < 1 else png
    buf = io.BytesIO()
    img.convert("RGB").save(buf, "JPEG", quality=80)
    b64 = base64.b64encode(buf.getvalue()).decode()
    ask = CTX_ASK.format(title=f["title"][5:], term=f["answer"], chapter=f["chapter"])
    a = await look(d, "pic-context", C.CHEAP, CTX_SYS, ask, b64)
    b = await look(d, "pic-context", C.CHEAP2, CTX_SYS, ask, b64) if good(a) else {}
    if not a or (good(a) and not b):  # a call failed (13 Dec 2026: the key's daily spend limit), not a judgment
        print(f"  {f['_id']} left as found: a model call failed; the run stops here, nothing held", flush=True)
        raise SystemExit(2)
    ok = good(a) and good(b)
    if ok and await d.wc_factory_figures.count_documents({"kind": "photo", "chapter": f["chapter"], "answer": f["answer"], "status": "ready"}) >= EACH:
        ok, why = False, "enough photos of this already"
    else:
        why = "" if ok else "the two eye-models did not both pass it"
    await d.wc_factory_figures.update_one({"_id": f["_id"]}, {"$set": {"status": "ready" if ok else "held", "check": {"a": a, "b": b},
                                                                       "check_v": V, **({"why": why} if why else {})}})
    print(f"  {f['_id']} {f['chapter'][:24]:24} {f['answer'][:26]:26} {'ready' if ok else 'held'}", flush=True)


async def check(only=""):
    d = C.db()
    q = {"context_only": True, "status": "found", **({"chapter": only} if only else {})}
    found = await d.wc_factory_figures.find(q).sort("_id", 1).to_list(None)
    async with httpx.AsyncClient() as c:
        for f in found:  # one at a time per thing, so EACH is kept
            await check_one(d, f, c)
    print("context photos ready", await d.wc_factory_figures.count_documents({"context_only": True, "status": "ready"}),
          "held", await d.wc_factory_figures.count_documents({"context_only": True, "status": "held"}))


if __name__ == "__main__":
    step, only = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else "")
    asyncio.run({"mine": mine, "widen": widen, "collect": collect, "check": check}[step](only))
