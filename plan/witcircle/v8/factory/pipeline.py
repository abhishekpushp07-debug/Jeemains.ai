"""Card factory, steps 1-10, for one batch of chapters (the pilot: common.PILOT). Every step's result is saved on the
item (wc_factory_items) and a step already done is never asked again, so a stopped run goes on where it stopped and
costs nothing twice. Nothing is deleted: a held item stays with its reasons.

    cd /app/plan/witcircle/v8/factory && python3 pipeline.py collect      # 1-2 collect, read (free)
    python3 pipeline.py clean                                             # 3 repair PDF damage (cheap model, checked)
    python3 pipeline.py dedupe                                            # 4 duplicates (free)
    python3 pipeline.py key                                               # 5-6 tag + key check (cheap first)
    python3 pipeline.py explain                                           # 7 explanation (cheap, second cheap check)
    python3 pipeline.py finish                                            # 8-9 source credit, status, owner sample
    python3 pipeline.py report                                            # counts, holds, cost
"""
import asyncio
import hashlib
import os
import random
import re
import sys
import warnings
from collections import Counter, defaultdict

from rapidfuzz import fuzz

import common as C
import figures as G
import read_examside as X
import read_exemplar as E

warnings.filterwarnings("ignore")
BATCH = os.environ.get("WC_BATCH", "pilot-1")  # WC_BATCH=bio-text-1: every other Biology chapter
CHAPTERS = C.SETS[BATCH]
SINGLE = "MCQ (Single Correct Answer)"


def card_id(uid: str) -> str:
    return "wcf-" + hashlib.sha1(uid.encode()).hexdigest()[:16]


def letters(item) -> dict:
    return {C.LETTERS[i]: o for i, o in enumerate(item["options"])}


def base(ch, **kw) -> dict:
    return {"batch": BATCH, "subject": ch["subject"], "part": ch.get("part"), "chapter": ch["chapter"], "ncert": ch["ncert"],
            "holds": [], "steps": {}, **kw}


def exemplar_items(ch) -> list:
    code, no = ch["exemplar"]
    pdf = C.PILOT_SRC / f"{code}.pdf"
    subject = ch["subject"]
    keys = (E.bio_keys(C.PILOT_SRC / f"{ch.get('answers', 'keep423')}.pdf", no) if subject == "Biology" else
            E.chem_keys(pdf) if subject == "Chemistry" else E.phys_keys(C.PILOT_SRC / "keep316.pdf", no))
    book = {"Biology": "Biology", "Chemistry": "Chemistry", "Physics": "Physics"}[subject]
    unit = "Chapter" if subject != "Chemistry" else "Unit"
    out = []
    for q in E.questions(pdf, subject):
        holds = []
        if len(q["options"]) != 4 or not all(o.strip() for o in q["options"]):
            holds.append("options are not four lines of text")
        if q.get("figure_options"):
            holds.append("the options are pictures")
        key = keys.get(q["qno"])
        if key is None:
            holds.append("no single answer in the book's key")
        figure = dict(q["figure"], pdf=str(pdf)) if q["figure"] else None
        out.append(base(ch, _id=f"exemplar:{code}:{q['qno']}", source="ncert-exemplar", tier="A", ref=f"Q {q['qno']}", year=None,
                        credit=f"NCERT Exemplar {book} {ch.get('cls', 'XI')} · {unit} {no or 4} · Q {q['qno']}", stem=q["stem"], options=q["options"][:4],
                        key=key, explanation_src="", figure=figure, holds=holds))
    return out


def examside_items(ch) -> list:
    subj, slug = ch["examside"]
    folder = C.PILOT_SRC / "examside"
    pdf = X.fetch(X.PDF.format(subject=subj, chapter=slug), folder, binary=True)
    keys, listed = X.answer_key(pdf), X.pdf_questions(pdf)
    out = []
    def words_of(text):  # the PDF's question words (its maths is missing)
        return re.findall(r"[a-z]{4,}", text.split("(A)")[0].lower())[:12]
    entries = [(number, year, words_of(text)) for number, year, text in listed]
    for i, url in enumerate(X.chapter_urls(subj, slug, folder)):
        q = X.question(X.fetch(url, folder) or "")
        if not q or q["type"] != SINGLE:
            continue  # numerical, multiple-answer and other kinds are not quiz cards
        holds = []
        seen = set(re.findall(r"[a-z]{4,}", (q["stem"] + " " + " ".join(q["options"])).lower()))

        def match(e):
            return sum(w in seen for w in e[2]) / len(e[2]) if len(e[2]) >= 2 else 0.0
        # the key entry is the PDF question of the same year whose words are this question's: the same place first
        # (as before), else the only entry of that year that matches
        here = entries[i] if i < len(entries) else None
        cands = [e for e in entries if e[1] == q["year"] and match(e) >= 0.75]
        if here and here[1] == q["year"] and here[0] == i + 1 and (match(here) >= 0.75 or len(here[2]) < 2):
            n = here[0]
        elif len(cands) == 1:
            n = cands[0][0]
        else:
            n = None
        if n is None:
            holds.append("the answer key could not be matched to this question")
        raw_key = keys.get(n, "")
        key = C.LETTERS.index(raw_key) if raw_key in ("A", "B", "C", "D") else None
        if key is None:
            holds.append(f"key is not one option ({raw_key or 'none'}): dropped or more than one answer accepted")
        if q["images"]:
            holds.append("needs the site's picture")
        if q["maths_complex"]:
            holds.append("has a fraction or root the reader cannot write yet")
        if len(q["options"]) != 4 or not all(o.strip() for o in q["options"]):
            holds.append("options are not four lines of text")
        expl = q["explanation"] if q["explanation"] and not q["explanation_images"] else ""
        out.append(base(ch, _id=f"examside:{slug}:{url.rsplit('-', 1)[-1]}", source="neet-pyq-examside", tier="C", ref=f"{q['year']}",
                        year=q["year"], url=url, credit=f"{q['year']} (NTA) · text via questions.examside.com", stem=q["stem"],
                        options=q["options"][:4], key=key, explanation_src=expl, figure=None, holds=holds))
    return out


FIG_OUT = C.HERE / "out" / "figures"
# A figure's everyday parts: naming one of these does not make a card about that figure.
GENERIC = {"flower", "flowers", "fruit", "fruits", "leaf", "leaves", "stem", "stems", "root", "roots", "seed", "seeds", "shoot",
           "plant", "lung", "lungs", "heart", "blood", "petiole", "node", "nodes", "bud", "buds", "shoot system", "root system"}


def reveal_figures(ch) -> list:
    """Every NCERT figure of the chapter with its labels left on, to show after answering a card about it."""
    if ch["subject"] != "Biology" or ch.get("figures") is False:
        return []
    pdf = C.PILOT_SRC / f"{ch['ncert']}.pdf"
    FIG_OUT.mkdir(parents=True, exist_ok=True)
    out = []
    for f in G.figures(pdf, min_labels=2):
        fid = f"ncert-{ch['ncert']}-fig-{f['no'].replace('.', '-')}-book"
        png, w, h = G.render_plain(pdf, f)
        (FIG_OUT / f"{fid}.png").write_bytes(png)
        title = f["caption"].split(":")[0].strip().rstrip(".")
        name = re.split(r"\s*[:(]", f["caption"])[0].strip()  # "Oxygen dissociation curve" counts as one of its parts
        out.append({"id": fid, "w": w, "h": h, "labels": [l["text"] for l in f["labels"]] + ([name] if len(name.split()) >= 2 else []), "title": f"NCERT Figure {f['no']} · {title}",
                    "credit": f"NCERT Biology XI, Figure {f['no']}", "words": f["caption"]})
    return out


def figure_items(ch) -> list:
    """Label cards from NCERT's own figures (Biology): one card per lettered part, the book's label is the answer."""
    if ch["subject"] != "Biology" or ch.get("figures") is False:
        return []
    pdf = C.PILOT_SRC / f"{ch['ncert']}.pdf"
    FIG_OUT.mkdir(parents=True, exist_ok=True)
    out = []
    rnd = random.Random(ch["ncert"])
    for f in G.figures(pdf):
        png, w, h, marks = G.render(pdf, f)
        names = {m["text"].lower() for m in marks}
        if len(names) < 4:
            continue
        fid = f"ncert-{ch['ncert']}-fig-{f['no'].replace('.', '-')}"
        (FIG_OUT / f"{fid}.png").write_bytes(png)
        title = f["caption"].split(":")[0].strip().rstrip(".")
        picture = {"id": fid, "w": w, "h": h, "marks": [{"letter": m["letter"], "x": m["x"], "y": m["y"]} for m in marks],
                   "title": f"NCERT Figure {f['no']} · {title}", "credit": f"NCERT Biology XI, Figure {f['no']} (labels lettered by Witcircle)"}
        for m in marks[:6]:
            right = m["text"][0].upper() + m["text"][1:]
            others = list(dict.fromkeys(x["text"][0].upper() + x["text"][1:] for x in marks if x["text"].lower() != m["text"].lower()))
            if len(others) < 3:
                continue
            options = rnd.sample(others, 3) + [right]
            rnd.shuffle(options)
            out.append(base(ch, _id=f"figure:{fid}:{m['letter']}", source="ncert-figure", tier="A", ref=f"Figure {f['no']} · {m['letter']}",
                            year=None, credit=picture["credit"], stem=f"Which part is marked {m['letter']} in this figure?",
                            options=options, key=options.index(right), picture=picture, figure=None,
                            explanation_src=f"In NCERT Figure {f['no']} ({title}), {m['letter']} marks the {m['text'].lower() if m['text'] != m['text'].upper() else m['text']}.",
                            steps={"clean": {"by": "book labels"}, "key": {"verdict": "the book's own label"}, "explain": {"by": "book labels", "ok": True}}))
        for o in out[-6:]:
            o["explain"] = o["explanation_src"]
    return out


async def collect(d, reread=()):
    """`reread` (sources): read those items again even after later steps, the earlier reading kept under `previous`."""
    for ch in CHAPTERS:
        items = exemplar_items(ch) + examside_items(ch) + figure_items(ch)
        new = 0
        for it in items:  # read again only while no later step has used the item
            old = await d.wc_factory_items.find_one({"_id": it["_id"]})
            if old and (old.get("stem_read") or old["stem"]) == it["stem"] and (old.get("options_read") or old["options"]) == it["options"] \
                    and "dedupe" not in (old.get("steps") or {}) and old.get("steps"):
                continue  # read the same way again: the steps already done (clean) stand
            if old and "dedupe" in (old.get("steps") or {}):
                if it["source"] not in reread:
                    continue
                if (old.get("stem_read") or old["stem"]) == it["stem"] and (old.get("options_read") or old["options"]) == it["options"]:
                    src = it.get("explanation_src") or ""
                    if src != (old.get("explanation_src") or ""):  # only the explanation read better: the key step stands
                        upd = {"explanation_src": src, "previous_explanation": {k: old.get(k) for k in ("explanation_src", "explain", "steps")}}
                        if (old.get("steps") or {}).get("explain", {}).get("by") == "source" and src and " ".join(src.split()) == " ".join((old.get("explanation_src") or "").split()):
                            upd["explain"] = src  # the same words, only joined lines: checked already
                            await d.wc_factory_items.update_one({"_id": it["_id"]}, {"$set": upd})
                        else:
                            await d.wc_factory_items.update_one({"_id": it["_id"]}, {"$set": upd, "$unset": {"steps.explain": "", "explain": ""}})
                    continue
                it["previous"] = {k: old.get(k) for k in ("stem", "options", "holds", "steps", "explain")}
            await d.wc_factory_items.replace_one({"_id": it["_id"]}, {**it, "card_id": card_id(it["_id"])}, upsert=True)
            new += not old
        print(ch["chapter"], "items", len(items), "new", new, "held at reading", sum(bool(i["holds"]) for i in items), flush=True)


async def todo(d, step, extra=None):
    q = {"batch": BATCH, f"steps.{step}": {"$exists": False}, "holds": {"$size": 0}, **(extra or {})}
    items = await d.wc_factory_items.find(q).to_list(None)
    shard = os.environ.get("WC_SHARD")  # "i/n": this run takes only its share (runs side by side never ask the same item)
    if shard:
        i, n = (int(x) for x in shard.split("/"))
        items = [it for it in items if int(hashlib.md5(it["_id"].encode()).hexdigest(), 16) % n == i]
    return items


async def done(d, item, step, value, hold=None, **fields):
    upd = {"$set": {f"steps.{step}": value, **fields}}
    if hold:
        upd["$push"] = {"holds": hold}
    await d.wc_factory_items.update_one({"_id": item["_id"]}, upd)


CLEAN_SYSTEM = "You repair text that a PDF reader damaged in printed exam questions. You never write, improve or reword a question."
CLEAN_ASK = """For each item below, fix ONLY damage from reading the PDF: words wrongly split or joined, a running page header,
page number or footer mixed into the text, a fraction or formula flattened out of order (write it on one line, for
example 2V₁V₂/(V₁+V₂)), stray characters. Keep every other word exactly as printed. Then say whether the question can
be answered from its own text, or needs a picture or a passage/data that is not in the text.
Reply with JSON only: {{"<id>": {{"stem": "...", "options": ["...", "...", "...", "..."], "complete": true|false,
"needs": "" | "picture" | "passage" | "other", "changed": true|false}}}}
Items: {items}"""


def letters_only(s: str) -> str:
    return re.sub(r"[^a-z0-9]", "", s.lower())


async def clean(d):
    items = await todo(d, "clean", {"source": "ncert-exemplar"})
    for i in range(0, len(items), 6):
        part = items[i:i + 6]
        got = await C.ask(d, "clean", C.CHEAP, CLEAN_SYSTEM, CLEAN_ASK, part,
                          lambda it: {"stem": it["stem"], "options": it["options"], "has_figure_on_page": bool(it.get("figure"))})
        for it in part:
            r = got.get(it["_id"])
            if not r:
                continue
            stem, opts = r.get("stem") or it["stem"], r.get("options") or it["options"]
            same = (len(opts) == 4 and fuzz.ratio(letters_only(stem), letters_only(it["stem"])) >= 85
                    and all(fuzz.ratio(letters_only(a), letters_only(b)) >= 60 for a, b in zip(opts, it["options"])))
            hold = None
            if not same:
                hold, stem, opts = "the repair changed more than PDF damage", it["stem"], it["options"]
            elif r.get("needs") == "passage" or (r.get("needs") == "picture" and not it.get("figure")) or (not r.get("complete") and r.get("needs") not in ("picture",)):
                hold = f"needs a {r.get('needs') or 'part'} that is not in the text"
            await done(d, it, "clean", {"changed": bool(r.get("changed")), "needs": r.get("needs", ""), "model": C.CHEAP[1]}, hold,
                       stem=stem, options=opts, stem_read=it["stem"], options_read=it["options"])
        print("clean", min(i + 6, len(items)), "/", len(items), flush=True)


def text_of(it) -> str:
    return it["stem"] + " || " + " | ".join(sorted(it["options"]))


async def dedupe(d):
    items = await d.wc_factory_items.find({"batch": BATCH, "holds": {"$size": 0}, "steps.dedupe": {"$exists": False}}).to_list(None)
    by_chapter = defaultdict(list)
    for it in items:
        by_chapter[(it["subject"], it["chapter"])].append(it)
    rank = {"A": 0, "B": 1, "C": 2}
    for it in [it for it in items if it["source"] == "ncert-figure"]:  # one figure's cards differ only by the letter: not duplicates
        await done(d, it, "dedupe", {"figure": True})
    items = [it for it in items if it["source"] != "ncert-figure"]
    by_chapter = defaultdict(list)
    for it in items:
        by_chapter[(it["subject"], it["chapter"])].append(it)
    for (subject, chapter), group in by_chapter.items():
        old = await d.rf_cards.find({"exam": "NEET", "subject": subject, "chapter": chapter, "retired": {"$ne": True}},
                                    {"_id": 0, "id": 1, "prompt": 1, "options": 1}).to_list(None)
        group.sort(key=lambda it: (rank[it["tier"]], -int((re.findall(r"\d{4}", it.get("year") or "") or ["0"])[0])))
        kept = []
        for it in group:
            twin = next((k for k in kept if fuzz.token_set_ratio(text_of(k), text_of(it)) >= 92), None)
            olds = [o["id"] for o in old if fuzz.token_set_ratio(o["prompt"], it["stem"]) >= 90
                    and len({x.lower() for x in o["options"]} & {x.lower() for x in it["options"]}) >= 3]
            if twin:
                await done(d, it, "dedupe", {"same_as": twin["_id"]}, f"same question as {twin['_id']}")
            else:
                kept.append(it)
                await done(d, it, "dedupe", {"old_twins": olds})
        print("dedupe", chapter, len(group), "kept", len(kept), flush=True)


SOLVE_SYSTEM = "You are a careful NEET examiner. Solve each question yourself, then judge it. Reply with JSON only."
SOLVE_ASK = """For each item, solve the question (the NCERT lines are reference). Reply JSON only:
{{"<id>": {{"answer": "A"|"B"|"C"|"D", "exactly_one": true|false (exactly one option is fully correct),
"clear": true|false (complete and unambiguous as written), "topic": "<one heading from topics>"}}}}
Items: {items}"""
JUDGE_SYSTEM = "You are a senior NEET examiner checking an official answer key. Reply with JSON only."
JUDGE_ASK = """Each item has a question and its key from the source. Decide whether the key is right, exactly one option
is fully correct, and the question is clear and complete. Reply JSON only:
{{"<id>": {{"key_ok": true|false, "exactly_one": true|false, "clear": true|false, "answer": "A"|"B"|"C"|"D", "why": "<one sentence>"}}}}
Items: {items}"""


def solve_view(it):
    v = {"question": it["stem"], "options": letters(it), "topics": C.ncert_topics(it["ncert"]),
         "ncert": C.passages(it["ncert"], it["stem"] + " " + " ".join(it["options"]), 1)}
    if it.get("figure"):
        v["note"] = "a printed figure goes with this question (not shown)"
    return v


async def key(d):
    items = await todo(d, "key", {"steps.dedupe": {"$exists": True}})
    for i in range(0, len(items), 6):
        part = items[i:i + 6]
        a = await C.ask(d, "key", C.CHEAP, SOLVE_SYSTEM, SOLVE_ASK, part, solve_view)
        tier_c = [it for it in part if it["tier"] == "C"]
        b = await C.ask(d, "key", C.CHEAP2, SOLVE_SYSTEM, SOLVE_ASK, tier_c, solve_view) if tier_c else {}
        agree = {}
        for it in part:
            k = C.LETTERS[it["key"]]
            ok_a = (a.get(it["_id"]) or {}).get("answer") == k and (a.get(it["_id"]) or {}).get("exactly_one") is True and (a.get(it["_id"]) or {}).get("clear") is True
            ok_b = (b.get(it["_id"]) or {}).get("answer") == k if it["tier"] == "C" else True
            agree[it["_id"]] = (ok_a, ok_b)
        disputed = [it for it in part if not all(agree[it["_id"]])]
        j = await C.ask(d, "key", C.STRONG, JUDGE_SYSTEM, JUDGE_ASK, disputed, lambda it: {**solve_view(it), "key": C.LETTERS[it["key"]]}) if disputed else {}
        for it in part:
            ok_a, ok_b = agree[it["_id"]]
            r = j.get(it["_id"]) or {}
            if ok_a and ok_b:
                verdict, hold = "agreed", None
            elif r.get("key_ok") is True and r.get("exactly_one") is True and r.get("clear") is True and (it["tier"] != "C" or ok_a or ok_b):
                verdict, hold = "strong model agreed", None
            else:
                verdict, hold = "disputed", "key disputed: " + (r.get("why") or "the checks did not agree")[:200]
            topic = (a.get(it["_id"]) or {}).get("topic") or ""
            await done(d, it, "key", {"verdict": verdict, "cheap": a.get(it["_id"]), "cheap2": b.get(it["_id"]), "strong": r or None}, hold,
                       topic=re.sub(r"^\d+(\.\d+)*\s+", "", topic)[:60])
        print("key", min(i + 6, len(items)), "/", len(items), flush=True)


EXPLAIN_SYSTEM = "You write short, exact NEET explanations from NCERT's own text. Reply with JSON only."
EXPLAIN_ASK = """For each item write the explanation a student sees after answering: 1 to 3 short sentences, only facts
found in the NCERT lines given (or in the source explanation, when there is one), saying why the key is right.
Reply JSON only: {{"<id>": {{"explanation": "..."}}}}
Items: {items}"""
CHECK_SYSTEM = "You check NEET explanations against NCERT. Reply with JSON only."
CHECK_ASK = """For each item: is the explanation correct, does it support the key, and does it agree with the NCERT lines?
Reply JSON only: {{"<id>": {{"ok": true|false, "why": "<one sentence>"}}}}
Items: {items}"""


def explain_view(it):
    v = {"question": it["stem"], "options": letters(it), "key": C.LETTERS[it["key"]],
         "ncert": C.passages(it["ncert"], it["stem"] + " " + it["options"][it["key"]], 3)}
    if it.get("explanation_src"):
        v["source_explanation"] = it["explanation_src"]
    return v


async def explain(d):
    items = await todo(d, "explain", {"steps.key": {"$exists": True}})
    for i in range(0, len(items), 6):
        part = items[i:i + 6]
        drafts = {}
        short = [it for it in part if it.get("explanation_src") and len(it["explanation_src"]) <= 420]
        for it in short:
            drafts[it["_id"]] = (it["explanation_src"], "source")
        rest = [it for it in part if it["_id"] not in drafts]
        w = await C.ask(d, "explain", C.CHEAP, EXPLAIN_SYSTEM, EXPLAIN_ASK, rest, explain_view) if rest else {}
        for it in rest:
            if (w.get(it["_id"]) or {}).get("explanation"):
                drafts[it["_id"]] = (w[it["_id"]]["explanation"], "cheap")
        checked = await C.ask(d, "explain", C.CHEAP2, CHECK_SYSTEM, CHECK_ASK, [it for it in part if it["_id"] in drafts],
                              lambda it: {**explain_view(it), "explanation": drafts[it["_id"]][0]})
        again = [it for it in part if not (checked.get(it["_id"]) or {}).get("ok")]
        if again:
            s = await C.ask(d, "explain", C.STRONG, EXPLAIN_SYSTEM, EXPLAIN_ASK, again, explain_view)
            for it in again:
                if (s.get(it["_id"]) or {}).get("explanation"):
                    drafts[it["_id"]] = (s[it["_id"]]["explanation"], "strong")
            rechecked = await C.ask(d, "explain", C.CHEAP2, CHECK_SYSTEM, CHECK_ASK, [it for it in again if drafts.get(it["_id"], ("", ""))[1] == "strong"],
                                    lambda it: {**explain_view(it), "explanation": drafts[it["_id"]][0]})
            checked.update(rechecked)
        for it in part:
            text, by = drafts.get(it["_id"], ("", ""))
            ok = bool((checked.get(it["_id"]) or {}).get("ok"))
            await done(d, it, "explain", {"by": by, "ok": ok, "why": (checked.get(it["_id"]) or {}).get("why")},
                       explain=text.strip() if ok else "")
        print("explain", min(i + 6, len(items)), "/", len(items), flush=True)


async def finish(d):
    """Step 8-9: a ready item has every step; an owner sample of each chapter (all picture items, then 10 more)."""
    items = await d.wc_factory_items.find({"batch": BATCH}).to_list(None)
    random.seed(BATCH)
    by_chapter = defaultdict(list)
    for it in items:
        ready = not it["holds"] and all(s in it.get("steps", {}) for s in ("dedupe", "key", "explain")) and (it["source"] != "ncert-exemplar" or "clean" in it["steps"])
        await d.wc_factory_items.update_one({"_id": it["_id"]}, {"$set": {"status": "ready" if ready else "held"}})
        if ready:
            by_chapter[it["chapter"]].append(it)
    for ch in CHAPTERS:  # Biology: the NCERT figure a card is about, shown with its labels after the card is answered
        figs = reveal_figures(ch)
        for it in by_chapter.get(ch["chapter"], []):
            await d.wc_factory_items.update_one({"_id": it["_id"]}, {"$unset": {"reveal": ""}})
            it.pop("reveal", None)
            if it.get("picture") or it.get("figure"):
                continue
            answer = " " + re.sub(r"[^a-z]+", " ", (it["options"][it["key"]] + " " + (it.get("explain") or "")).lower()) + " "

            def score(f):  # only the figure's own specific parts, named in the answer or its explanation, count
                return sum(f" {w} " in answer for w in {re.sub(r"[^a-z]+", " ", l.lower()).strip() for l in f["labels"]}
                           if w and w not in GENERIC and len(w) > 4)
            best = max(figs, default=None, key=score)
            if best and score(best) >= 1:
                reveal = {k: best[k] for k in ("id", "w", "h", "title", "credit")}
                await d.wc_factory_items.update_one({"_id": it["_id"]}, {"$set": {"reveal": reveal}})
                it["reveal"] = reveal
    for chapter, group in by_chapter.items():
        pics = [it for it in group if it.get("figure") or it.get("picture")]
        rest = [it for it in group if it not in pics]
        pick = pics + random.sample(rest, min(10, len(rest)))
        await d.wc_factory_items.update_many({"_id": {"$in": [it["_id"] for it in pick]}}, {"$set": {"sample": True}})
        print("sample", chapter, len(pick), "of", len(group), flush=True)


async def report(d):
    items = await d.wc_factory_items.find({"batch": BATCH}).to_list(None)
    rows = Counter((it["chapter"], it["source"], it.get("status", "?")) for it in items)
    for k in sorted(rows):
        print(k, rows[k])
    reasons = Counter(re.sub(r"\S+:\S+", "<item>", h.split(":")[0]) for it in items for h in it["holds"])
    print("holds:", reasons.most_common())
    cost = await d.wc_factory_cost.aggregate([{"$group": {"_id": {"step": "$step", "model": "$model"}, "usd": {"$sum": "$usd"}, "calls": {"$sum": 1},
                                                          "in": {"$sum": "$in"}, "out": {"$sum": "$out"}}}]).to_list(None)
    total = sum(c["usd"] for c in cost)
    for c in sorted(cost, key=lambda c: -c["usd"]):
        print(c["_id"], round(c["usd"], 4), c["calls"], c["in"], c["out"])
    ready = sum(it.get("status") == "ready" for it in items)
    bio = [it for it in items if it.get("status") == "ready" and it["subject"] == "Biology"]
    print("biology ready", len(bio), "with a picture before answering", sum(bool(it.get("picture") or it.get("figure")) for it in bio),
          "with a picture after answering", sum(bool(it.get("reveal")) for it in bio))
    print("ready", ready, "total cost $", round(total, 4), "per 100 ready $", round(total / max(ready, 1) * 100, 4))


async def main(step):
    d = C.db()
    if step == "reread":
        return await collect(d, reread=("ncert-exemplar",))
    if step == "reread-examside":
        return await collect(d, reread=("neet-pyq-examside",))
    await {"collect": collect, "clean": clean, "dedupe": dedupe, "key": key, "explain": explain, "finish": finish, "report": report}[step](d)


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1]))
