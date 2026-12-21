"""Root (iteration 103): NEET-plus source 3 - NEET PYQ facts outside NCERT - and the widened strict linker.
Step A ($0): every Biology NEET/AIPMT question vs its chapter's CURRENT NCERT text and its live cards (TF-IDF):
  - far from both  -> a source-3 candidate (the fact may be beyond NCERT);
  - certain match to exactly one live card ($0 rule) -> an 'Asked in' link (the widened linker).
Step B (strong model, calibrated by hand on 10 first): is the fact the official answer needs stated in the NCERT excerpt? does the
explanation agree with the official answer? A card is allowed only when the answer's fact is NOT in NCERT, the explanation and the
model agree with the official answer, and the fact sits in the NMC 2026 chapter."""
import ast
import json
import re
import sys

from .core import Run, db
from . import unique_gate as U

OUT = "/app/memory/product/phase62/pyq3.json"
NCERT_T, CARD_T = 0.30, 0.30  # below both -> candidate
LINK_T, RARE_MIN, MARGIN = 0.35, 3, 0.10
VARIANTS = {"strict": (0.35, 0.10, 3, True), "gen45": (0.45, 0.10, 3, False), "c30": (0.30, 0.10, 3, True), "c30m05": (0.30, 0.05, 2, True)}
vcount: dict = {}
GENERIC = re.compile(r"^(statement|both|neither|all|none|only|[a-d][,)]|\(?[a-d]\)|[ivx]+[,) ])", re.I)


def _opts(q):
    o = q.get("options")
    if isinstance(o, str):
        try:
            o = ast.literal_eval(o)
        except Exception:
            o = [o]
    return [str(x) for x in (o or [])]


def answer_text(q) -> str:
    o, a = _opts(q), str(q.get("answer") or "").strip()
    idx = int(a) if a.isdigit() else ("ABCD".index(a.upper()) if a.upper() in "ABCD" and a else -1)
    return o[idx] if 0 <= idx < len(o) else a


def q_text(q) -> str:
    return f"{q.get('prompt', '')} Answer: {answer_text(q)}"


def year(q) -> str:
    m = re.search(r"(19|20)\d\d", str(q.get("source_label") or ""))
    return m.group(0) if m else ""


def ncert_chunks(ch: str) -> list[str]:
    from .text2 import ncert_sections
    secs = ncert_sections(Run(ch + "-v3", cap=0, bucket="biology"), ch)  # cached harvest - $0
    txt = " ".join(str(v) for v in secs.values())
    words, out = txt.split(), []
    for i in range(0, len(words), 60):
        out.append(" ".join(words[i:i + 80]))
    return out


_BOOK: list = []


def book_chunks() -> list[str]:
    if not _BOOK:
        from . import bio_targets as T
        for ch in T.targets():
            try:
                _BOOK.extend(ncert_chunks(ch))
            except Exception:
                pass
    return _BOOK


def nmc_scope(ch: str) -> str:
    """The official NMC NEET (UG) 2026 wording that follows the chapter's name (the scope a NEET-plus card must sit in)."""
    d = json.load(open("/app/backend/data/syllabus/neet.json"))
    name = []

    def walk(x):
        if isinstance(x, dict):
            if x.get("id") == ch:
                name.append(x.get("name") or "")
            for v in x.values():
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
    walk(d)
    t = open("/app/memory/product/phase2/sources/nmc_neet_ug_2026_syllabus.txt").read()
    m = None
    if name:
        words = [name[0]] + [w for w in re.findall(r"[A-Za-z]{6,}", name[0])]
        for w in words:
            m = re.search(r"•\s*" + re.escape(w), t, re.I) or re.search(re.escape(w), t, re.I)
            if m:
                break
    return re.sub(r"\s+", " ", t[m.start(): m.start() + 900]) if m else ""


def scan() -> dict:
    d = db()
    C, W = d["content_cards"], d["witcards"]
    qs = list(C.find({"hidden": {"$ne": True}, "wc.chapter_id": {"$regex": "^neet-bio-"},
                      "source_label": {"$regex": "NEET|AIPMT", "$options": "i"}}, {"_id": 0}))
    linked = {a.get("qid") for c in W.find({"asked_in.0": {"$exists": True}}, {"asked_in": 1}) for a in c["asked_in"]}
    by = {}
    for q in qs:
        by.setdefault(q["wc"]["chapter_id"], []).append(q)
    cand, links, model_links = [], [], []
    for ch, cq in sorted(by.items()):
        cards = list(W.find({"chapter_id": ch, "hidden": {"$ne": True}}, {"_id": 0, "id": 1, "title": 1, "gist": 1, "core": 1, "asked_in": 1}))
        try:
            chunks = ncert_chunks(ch)
        except Exception:
            chunks = []
        docs = {("q", q["id"]): q_text(q) for q in cq}
        docs.update({("c", c["id"]): f"{c['title']} {c.get('gist', '')} {c.get('core', '')}" for c in cards})
        docs.update({("n", i): t for i, t in enumerate(chunks)})
        vec = U._vecs(docs)
        df = {}
        for v in vec.values():
            for w in v:
                df[w] = df.get(w, 0) + 1
        rare = {w for w, n in df.items() if n <= max(3, len(vec) // 40)}
        nvoc = set().union(*[set(vec[("n", i)]) for i in range(len(chunks))]) if chunks else set()
        cvoc = set().union(*[set(vec[("c", c["id"])]) for c in cards]) if cards else set()
        for q in cq:
            qv = vec[("q", q["id"])]
            sc = sorted(((U._cos(qv, vec[("c", c["id"])]), c) for c in cards), key=lambda x: -x[0])
            sn = max((U._cos(qv, vec[("n", i)]) for i in range(len(chunks))), default=0.0)
            best = sc[0] if sc else (0.0, None)
            if q["id"] not in linked and best[1] is not None:
                av = U._vecs({"a": answer_text(q)})["a"]
                shared = set(qv) & set(vec[("c", best[1]["id"])]) & rare
                second = sc[1][0] if len(sc) > 1 else 0.0
                ans_in = av and all(w in vec[("c", best[1]["id"])] for w in av)
                gen = bool(GENERIC.match(answer_text(q).strip()))
                for vname, (lt, mg, rm, need_ans) in VARIANTS.items():
                    if best[0] >= lt and best[0] - second >= mg and len(shared) >= rm and (ans_in or (gen and not need_ans)):
                        vcount[vname] = vcount.get(vname, 0) + 1
                cv = vec[("c", best[1]["id"])]
                ans_share = (sum(1 for w in av if w in cv) / len(av)) if av else (1.0 if gen else 0.0)
                if best[0] >= 0.25 and best[0] - second >= 0.04 and ans_share >= 0.5:
                    model_links.append({"qid": q["id"], "card": best[1]["id"], "cos": round(best[0], 3), "label": q["source_label"]})
                if best[0] >= LINK_T and len(shared) >= RARE_MIN and (ans_in or (gen and best[0] >= 0.45)) and best[0] - second >= MARGIN:
                    links.append({"qid": q["id"], "card": best[1]["id"], "cos": round(best[0], 3), "label": q["source_label"]})
            at = answer_text(q)
            if chunks and at and not GENERIC.match(at.strip()):
                key = set(U._vecs({"a": at})["a"])
                miss = sorted(w for w in key if w not in nvoc and w not in cvoc)
                if key and miss and len(miss) / len(key) >= 0.5 and any(len(w) >= 6 for w in miss):
                    cand.append({"qid": q["id"], "chapter": ch, "missing": miss, "miss_share": round(len(miss) / len(key), 2),
                                 "ncert": round(sn, 3), "card": round(best[0], 3), "label": q["source_label"]})
    print("LINK-VARIANTS", vcount)
    return {"questions": len(qs), "already_linked": len(linked & {q["id"] for q in qs}), "certain_links": links, "candidates": cand, "model_links": model_links}


def apply_links(links: list) -> int:
    W = db()["witcards"]
    n = 0
    for l in links:
        c = W.find_one({"id": l["card"]}, {"asked_in": 1, "hidden": 1})
        if not c or c.get("hidden") or any(a.get("qid") == l["qid"] for a in c.get("asked_in") or []):
            continue
        W.update_one({"id": l["card"]}, {"$push": {"asked_in": {"qid": l["qid"], "label": l["label"], "via": l.get("via", "iteration-103 strict $0 link")}}})
        n += 1
    return n


PROMPT = """You are checking a NEET Biology past-paper question against the CURRENT NCERT textbook.
QUESTION: {q}
OPTIONS: {o}
OFFICIAL ANSWER: {a}
OFFICIAL EXPLANATION: {e}
NCERT EXCERPTS (closest passages of the WHOLE current Biology NCERT, all chapters):
{n}
NMC NEET-UG 2026 SYLLABUS for this chapter: {nmc}
Answer in JSON only: {{"fact": "<the single fact a student needs to get the official answer, one sentence>",
"in_ncert": "yes" | "no" (is that fact stated in the NCERT excerpts?),
"explanation_agrees": "yes" | "no" (does the explanation support the official answer?),
"model_agrees": "yes" | "no" (is the official answer correct, in your judgement?),
"in_nmc": "yes" | "no" (is the fact inside the NMC syllabus topics above?),
"why": "<one short sentence>"}}"""


def judge(run: Run, item: dict) -> dict:
    d = db()
    q = d["content_cards"].find_one({"id": item["qid"]}, {"_id": 0})
    chunks = book_chunks()  # calibration (iteration 103): a fact can sit in another chapter (contractile vacuole -> Cell)
    vec = U._vecs({**{("n", i): t for i, t in enumerate(chunks)}, "q": q_text(q)})
    top = sorted(range(len(chunks)), key=lambda i: -U._cos(vec["q"], vec[("n", i)]))[:5]
    p = PROMPT.format(q=q.get("prompt", ""), o=" | ".join(_opts(q)), a=answer_text(q), e=str(q.get("explain") or "")[:900],
                      n="\n---\n".join(chunks[i] for i in top), nmc=nmc_scope(item["chapter"]))
    r = run.ai("text", "gemini", "gemini-3.1-pro-preview", "Reply with JSON only.", p, est=0.012,
               params={"max_tokens": 3000, "extra_body": {"thinking_config": {"thinking_level": "low"}}})
    m = re.search(r"\{.*\}", str(r), re.S)
    v = json.loads(m.group(0)) if m else {}
    return {**item, "prompt": q.get("prompt", "")[:300], "answer": answer_text(q), "explain": str(q.get("explain") or "")[:300], **v}


if __name__ == "__main__":
    from .supervised import require_preview
    require_preview("pyq3")
    if sys.argv[1] == "scan":
        r = scan()
        json.dump(r, open(OUT, "w"), indent=1)
        print(json.dumps({"questions": r["questions"], "already_linked": r["already_linked"], "certain_links": len(r["certain_links"]),
                          "candidates": len(r["candidates"])}))
    elif sys.argv[1] == "link":
        print("linked", apply_links(json.load(open(OUT))["certain_links"]))
    elif sys.argv[1] == "calibrate":
        from .approvals import check
        check("pyq3-calibrate", "neet-plus", 0.15)
        run = Run("pyq3-calibrate", 0.15, bucket="neet-plus")
        r = json.load(open(OUT))
        import random
        random.seed(103)
        pick = random.sample(r["candidates"], min(10, len(r["candidates"])))
        res = [judge(run, it) for it in pick]
        json.dump(res, open(OUT.replace(".json", ".calib.json"), "w"), indent=1, ensure_ascii=False)
        print("spent", round(run.spent(), 4))


# ---------- root (iteration 103): source 3 GO - judge all candidates, draft one card per accepted fact, import ----------
DRAFT = """Write ONE exam revision card for NEET Biology from this past-paper question. Use ONLY facts stated in the official answer
and the official explanation below - add nothing else (no extra numbers, examples or claims).
QUESTION: {q}
OFFICIAL ANSWER: {a}
OFFICIAL EXPLANATION: {e}
THE FACT: {f}
JSON only: {{"title": "<5-9 words, names the fact>", "gist": "<one complete sentence stating the fact>",
"core": "<60-110 words: the fact and its explanation, only from the answer/explanation>", "insight": "<one sentence why it matters>",
"trap": "<one sentence: the wrong option a student might pick and why it is wrong, only if the question shows it, else empty>"}}"""


def _nums(t: str) -> set:
    return set(re.findall(r"\d+(?:\.\d+)?", t or ""))


def _prefix(W, ch: str) -> str:
    c = W.find_one({"chapter_id": ch, "id": {"$regex": "-v3-"}}, {"id": 1})
    return c["id"].split("-v3-")[0] if c else "wc-" + ch.replace("neet-", "")


def add_subtopic(ch: str) -> str:
    sid = f"{ch}-s93"
    from features.content import bundle_files  # root 21 Dec: the syllabus write refreshes the bundle checksum in the same step
    rel = "data/syllabus/neet.json"
    d = json.load(open(bundle_files.BACKEND / rel))
    done = []

    def walk(x):
        if isinstance(x, dict):
            if x.get("id") == ch and isinstance(x.get("subtopics"), list):
                if not any(s.get("id") == sid for s in x["subtopics"]):
                    x["subtopics"].append({"id": sid, "name": "NEET questions beyond NCERT", "section": "NEET PYQ"})
                done.append(1)
            for v in x.values():
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
    walk(d)
    bundle_files.write_json(rel, d, indent=1, ensure_ascii=False)
    return sid


def run_all(apply: bool) -> dict:
    from datetime import datetime, timezone
    from .approvals import check
    check("pyq3-run", "neet-plus", 2.5)
    run = Run("pyq3-run", 2.5, bucket="neet-plus")
    d = db()
    W, C = d["witcards"], d["content_cards"]
    import os
    cands = json.load(open(OUT))["candidates"][: int(os.environ.get("PYQ3_LIMIT", "100000"))]
    res, made = [], []
    for it in cands:
        try:
            v = judge(run, it)
        except Exception as e:  # cap / canary stop the pass, keep what is judged
            res.append({**it, "error": str(e)[:200]})
            break
        ok = all(str(v.get(k, "")).lower() == w for k, w in (("in_ncert", "no"), ("explanation_agrees", "yes"), ("model_agrees", "yes"), ("in_nmc", "yes")))
        v["accepted"] = ok
        res.append(v)
        if not ok or not apply:
            continue
        q = C.find_one({"id": it["qid"]}, {"_id": 0})
        src = f"{q.get('prompt', '')} {answer_text(q)} {q.get('explain', '')}"
        r = run.ai("text", "gemini", "gemini-3.1-pro-preview", "Reply with JSON only.",
                   DRAFT.format(q=q.get("prompt", ""), a=answer_text(q), e=str(q.get("explain") or "")[:1200], f=v.get("fact", "")),
                   est=0.015, params={"max_tokens": 3000, "extra_body": {"thinking_config": {"thinking_level": "low"}}})
        m = re.search(r"\{.*\}", str(r), re.S)
        card = json.loads(m.group(0)) if m else {}
        txt = " ".join(str(card.get(k) or "") for k in ("title", "gist", "core", "insight", "trap"))
        if not card.get("title") or not card.get("core") or not _nums(txt) <= _nums(src):
            v["draft_rejected"] = "missing fields" if not card.get("core") else f"numbers not in the question: {sorted(_nums(txt) - _nums(src))}"
            continue
        ch = it["chapter"]
        live = list(W.find({"chapter_id": ch, "hidden": {"$ne": True}}, {"_id": 0, "id": 1, "title": 1, "gist": 1}))
        vec = U._vecs({**{x["id"]: f"{x['title']} {x.get('gist', '')}" for x in live}, "_new": f"{card['title']} {card['gist']}"})
        near = max(((U._cos(vec["_new"], vec[x["id"]]), x["id"]) for x in live), default=(0, None))
        if near[0] >= 0.6:
            v["draft_rejected"] = f"duplicate of {near[1]} ({near[0]:.2f})"
            continue
        sid = add_subtopic(ch)
        n = W.count_documents({"id": {"$regex": f"^{_prefix(W, ch)}-pyq-"}}) + 1
        cid = f"{_prefix(W, ch)}-pyq-{n:03d}"
        ex, yr = (re.match(r"(NEET|AIPMT)", q.get("source_label") or "") or [None, "NEET"])[1] if re.match(r"(NEET|AIPMT)", q.get("source_label") or "") else "NEET", year(q)
        now = datetime.now(timezone.utc)
        W.insert_one({"id": cid, "aliases": [], "chapter_id": ch, "subtopic_id": sid, "title": card["title"], "gist": card["gist"],
                      "core": card["core"], "insight": card.get("insight") or "", "trap": card.get("trap") or "", "shortcut": "",
                      "example": None, "formula_svg": None, "exams": ["NEET"], "format": "witcard.v3", "glyphs": {}, "links": [ch],
                      "hash": f"{abs(hash(cid)) % 16**16:016x}", "pocket": "neet-plus", "beyond_ncert": True, "source_kind": "neet-pyq",
                      "ncert": f"Beyond NCERT - {ex} {yr} question", "source_line": f"{ex} {yr} question · NMC NEET UG 2026 syllabus",
                      "asked_in": [{"qid": q["id"], "label": q.get("source_label"), "via": "source-3 card"}],
                      "created_at": now, "updated_at": now.isoformat(), "hidden": False})
        from . import fix99 as F
        F._cardface(W, W.find_one({"id": cid}, {"_id": 0}), "source-3 card face")
        made.append(cid)
        v["card"] = cid
    out = {"judged": len(res), "accepted": sum(1 for x in res if x.get("accepted")), "made": made, "spent": round(run.spent(), 4), "results": res}
    json.dump(out, open(OUT.replace(".json", ".run.json"), "w"), indent=1, ensure_ascii=False, default=str)
    return out


if __name__ == "__main__" and sys.argv[1] == "run":
    r = run_all("--apply" in sys.argv)
    print(json.dumps({k: (v if k != "results" else None) for k, v in r.items()}))


def model_link(apply: bool, start: int = 0, name: str = "pyq3-modellink", cap: float = 0.10) -> dict:
    """Root (iteration 103, item 2): a link counts only when the model confirms the card teaches the exact fact the question tests."""
    from .approvals import check
    check(name, "neet-plus", cap)
    run = Run(name, cap, bucket="neet-plus")
    d = db()
    W, C = d["witcards"], d["content_cards"]
    pairs = json.load(open(OUT))["model_links"][start:]  # iteration 104: modellink2 = the 19 left unjudged at the $0.10 cap
    yes, no, left = [], 0, 0
    for j in range(0, len(pairs), 20):
        part = pairs[j:j + 20]
        txt = []
        for k, p in enumerate(part):
            q = C.find_one({"id": p["qid"]}, {"_id": 0})
            c = W.find_one({"id": p["card"]}, {"_id": 0, "title": 1, "gist": 1, "core": 1})
            txt.append(f"{k}) QUESTION: {q.get('prompt', '')[:400]} | OFFICIAL ANSWER: {answer_text(q)[:150]}\n   CARD: {c['title']} - {c.get('gist', '')} {str(c.get('core', ''))[:400]}")
        prompt = ("For each pair, answer y only if the CARD teaches the exact fact this question tests (a student who learnt the card "
                  "would get the official answer); otherwise n.\n" + "\n".join(txt) + '\nReply {"v": "0:y 1:n ..."}')
        try:
            r = run.ai("text", "gemini", "gemini-3.1-pro-preview", "Reply with JSON only.", prompt, est=0.015,
                       params={"max_tokens": 3000, "extra_body": {"thinking_config": {"thinking_level": "low"}}})
        except Exception as e:
            left = len(pairs) - j
            print("stopped:", str(e)[:120])
            break
        got = dict(re.findall(r"(\d+):([yn])", str(r)))
        for k, p in enumerate(part):
            if got.get(str(k)) == "y":
                yes.append(p)
            else:
                no += 1
    n = apply_links([dict(p, via="iteration-103 model-confirmed link") for p in yes]) if apply else 0
    out = {"pairs": len(pairs), "confirmed": len(yes), "rejected": no, "unjudged": left, "linked": n, "spent": round(run.spent(), 4)}
    json.dump({**out, "links": yes}, open(OUT.replace(".json", "." + name.split("-", 1)[1] + ".json"), "w"), indent=1)
    return out


if __name__ == "__main__" and sys.argv[1] == "modellink":
    print(json.dumps(model_link("--apply" in sys.argv)))

if __name__ == "__main__" and sys.argv[1] == "modellink2":
    print(json.dumps(model_link("--apply" in sys.argv, 100, "pyq3-modellink2", 0.06)))
