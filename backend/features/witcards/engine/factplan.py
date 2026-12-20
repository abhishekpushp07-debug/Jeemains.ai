"""Root (iteration 98): coverage-driven depth planning. Per NCERT section, the atomic facts are extracted ONCE (cheap model, cached);
each fact is marked covered / uncovered by the live cards (free TF-IDF + entity match first, a cheap yes/no only on borderline facts);
drafting is asked only for uncovered facts, 1-2 closely linked facts per card. A chapter is done at >= 95 % coverage."""
import json
import math
import os
import re
from collections import Counter

from .core import Run, db
from .unique_gate import STOP, entity

DIR = "/app/backend/.runlogs/facts"
KEEP_V1 = {"neet-bio-12-molecular-basis-of-inheritance"}  # root: MBI is done; its v1 facts stay
KINDS = "definition, number, structure/label, exception, sequence step, comparison, example organism, named scientist/experiment"
HI, LO = 0.42, 0.12  # TF-IDF: >= HI covered, < LO uncovered, between = borderline (yes/no)


def _toks(t: str) -> list:
    return [w.rstrip("s") for w in re.findall(r"[a-z0-9]+", str(t).lower()) if w not in STOP and len(w) > 2]


def extract(ch: str, secs: dict, sec_of: dict, bucket: str = "biology-depth", cache_key: str | None = None, run_name: str | None = None,
            summary: bool = True, cap: float = 0.12) -> list:
    """[{k, section, fact, type}] for the chapter, from the cached file when it exists (a one-off cost per chapter)."""
    fp = f"{DIR}/{cache_key or ch}.v2.json"  # v2 (root, iteration 98): + tables, figure captions / labels, boxed text, chapter summary
    old = f"{DIR}/{ch}.json"
    if os.path.exists(fp):
        return json.load(open(fp))
    if ch in KEEP_V1 and os.path.exists(old):
        return json.load(open(old))
    from .approvals import check
    from .text2 import _json
    check(run_name or f"factsv2-{ch}", bucket, cap)  # v2 has its own ledger name: v1's spend must not eat its cap
    run = Run(run_name or f"factsv2-{ch}", cap, bucket=bucket)
    out = []
    for k, sec in sec_of.items():
        text = re.sub(r"\s+", " ", secs.get(sec) or "")
        text = text[:40000]  # iteration 104: a mis-parsed last section can hold the rest of the book (P-Block 11.22: 147k) - real ones < 32k
        for i in range(0, len(text), 7000):
            chunk = text[i:i + 7000]
            if len(chunk) < 200:
                continue
            r = _json(run.ai("text", "gemini", "gemini-3-flash-preview", "You list facts from the NCERT textbook. Reply with JSON only.",
                             f"List EVERY atomic fact a NEET student must know from this NCERT text ({KINDS}). One fact per item, "
                             "<= 25 words, in the text's own terms, numbers exactly as written. No facts that are not in the text. "
                             "Do not miss the parts NEET often asks: every TABLE (one fact per row: its item + value / feature), every "
                             "FIGURE caption and each labelled part a figure names (what it is / where it is), BOXED text, and examples "
                             "with organism names.\n\n"
                             f"NCERT {sec}:\n{chunk}\n\n" + 'Reply {"facts":[{"f":"...","t":"definition"}]}',
                             est=0.004, params={"max_tokens": 8000, "extra_body": {"thinking_config": {"thinking_level": "low"}}}))
            for x in (r or {}).get("facts") or []:
                if isinstance(x, dict) and len(str(x.get("f") or "")) > 12:
                    out.append({"k": k, "section": sec, "fact": str(x["f"]).strip(), "type": str(x.get("t") or "")})
    out += _summary_facts(run, ch, secs, sec_of) if summary else []
    os.makedirs(DIR, exist_ok=True)
    json.dump(out, open(fp, "w"), indent=1)
    print("FACTS", ch, len(out), "cost", round(run.spent(), 4), flush=True)
    return out


def _summary_facts(run, ch: str, secs: dict, sec_of: dict) -> list:
    """The chapter's SUMMARY box (cut from the section texts): its points as facts, each filed under the section it matches best."""
    from ..importer import chapter_index
    from .pdftext import text
    from .text2 import _json
    url = ((chapter_index().get(ch) or {}).get("ncert") or {}).get("url")
    full = text(run.fetch(url, binary=True)) if url else ""
    i = full.rfind("SUMMARY")
    j = full.find("EXERCISES", i) if i >= 0 else -1
    summ = re.sub(r"\s+", " ", full[i + 7: j if j > i else i + 8000]) if i >= 0 else ""
    if len(summ) < 200:
        return []
    r = _json(run.ai("text", "gemini", "gemini-3-flash-preview", "You list facts from the NCERT textbook. Reply with JSON only.",
                     "List every atomic fact in this NCERT chapter SUMMARY (one per item, <= 25 words, the text's own terms, numbers "
                     f"exactly as written).\n\n{summ[:8000]}\n\n" + 'Reply {"facts":[{"f":"...","t":"definition"}]}', est=0.003,
                     params={"max_tokens": 4000, "extra_body": {"thinking_config": {"thinking_level": "low"}}}))
    sv = {k: Counter(_toks(secs.get(sec) or "")) for k, sec in sec_of.items()}
    out = []
    for x in (r or {}).get("facts") or []:
        f = str((x or {}).get("f") or "").strip() if isinstance(x, dict) else ""
        if len(f) > 12:
            ft = set(_toks(f))
            k = max(sv, key=lambda q: sum(1 for w in ft if w in sv[q]) / (1 + math.log(1 + sum(sv[q].values()))))
            out.append({"k": k, "section": sec_of[k], "fact": f, "type": str(x.get("t") or ""), "from": "summary"})
    return out


def coverage(ch: str, facts: list, tag: str, bucket: str = "biology-depth", prefix: str = "cover", only: set | None = None) -> list:
    """Each fact gets 'covered' True/False against the chapter's live cards. A fact once covered stays covered across restarts
    (verdicts kept in {ch}.covered.json), so a fresh process never re-drafts what an earlier pass already settled."""
    cov_fp = f"{DIR}/{ch}.covered.json"
    kept = set(json.load(open(cov_fp))) if os.path.exists(cov_fp) else set()
    for x in facts:
        if x["fact"] in kept:
            x["covered"] = True
    cards = list(db()["witcards"].find({"chapter_id": ch, "hidden": {"$ne": True}, "not_in_neet": {"$ne": True}},  # off-syllabus: never a depth target
                                       {"_id": 0, "id": 1, "title": 1, "gist": 1, "core": 1, "example": 1}))
    docs = {("c", c["id"]): Counter(_toks(" ".join(str(c.get(f) or "") for f in ("title", "gist", "core", "example")))) for c in cards}
    docs.update({("f", i): Counter(_toks(x["fact"])) for i, x in enumerate(facts)})
    df, n = Counter(w for v in docs.values() for w in v), len(docs)
    vec = {}
    for key, v in docs.items():
        x = {w: (1 + math.log(c)) * (math.log((n + 1) / (df[w] + 1)) + 1) for w, c in v.items()}
        nm = math.sqrt(sum(a * a for a in x.values())) or 1.0
        vec[key] = {w: a / nm for w, a in x.items()}
    cvs = [(c, vec[("c", c["id"])]) for c in cards]
    border = []
    for i, x in enumerate(facts):
        if x.get("covered") is True:  # new cards never un-cover a fact: a later pass re-checks only the uncovered ones
            continue
        if only is not None and x["fact"] not in only:  # iteration 104: after a batch, only the facts its briefs targeted can change
            continue
        fv = vec[("f", i)]
        ranked = sorted(((sum(a * cv.get(w, 0.0) for w, a in fv.items()), c) for c, cv in cvs), key=lambda t: -t[0])[:3]
        best = ranked[0] if ranked else (0.0, None)
        x["top"] = [c["id"] for _, c in ranked]  # the yes/no sees the top 3 cards: the best lexical match is often not the teaching card
        nums = set(re.findall(r"\d+(?:\.\d+)?", x["fact"]))
        num_ok = not nums or (best[1] and nums <= set(re.findall(r"\d+(?:\.\d+)?", " ".join(str(best[1].get(f) or "") for f in ("gist", "core", "example")))))
        x["best"], x["cos"] = (best[1] or {}).get("id"), round(best[0], 3)
        if best[0] >= HI and num_ok:
            x["covered"] = True
        elif best[0] < LO:
            x["covered"] = False
        else:
            border.append(i)
    if border:
        from .approvals import check
        ccap = round(min(0.80, max(0.15, 0.10 + 0.0012 * len(border))), 2)  # ~$0.0005 per yes/no fact (P-Block, Integrals measured)  # iteration 104: P-Block has ~1,500 facts - the yes/no scales with them
        check(f"{prefix}-{ch}-{tag}t3", bucket, ccap)
        run = Run(f"{prefix}-{ch}-{tag}t3", ccap, bucket=bucket)
        by = {c["id"]: c for c in cards}
        for j in range(0, len(border), 20):
            part = border[j:j + 20]
            txt = "\n".join(f"{q}) FACT: {facts[i]['fact']}\n" + "\n".join(
                f"   CARD: {by[c]['title']}: {by[c].get('gist')} {str(by[c].get('core'))[:260]}" for c in facts[i]["top"]) for q, i in enumerate(part))
            raw = str(run.ai("text", "gemini", "gemini-3-flash-preview", "Reply with JSON only.",
                             "For each FACT: y if ANY of its CARDs already teaches it (a student who learnt that card knows the fact), else n.\n" + txt + '\nReply {"s": "0:y 1:n ..."}', est=0.003,
                             params={"max_tokens": 3000, "extra_body": {"thinking_config": {"thinking_level": "low"}}}))
            got = dict(re.findall(r"(\d+):([yn])", raw))
            for q, i in enumerate(part):
                facts[i]["covered"] = got.get(str(q)) == "y"
    os.makedirs(DIR, exist_ok=True)
    json.dump(sorted(kept | {x["fact"] for x in facts if x.get("covered")}), open(cov_fp, "w"))
    return facts


def groups(facts: list, limit: int) -> dict:
    """Uncovered facts -> card briefs per subtopic key. Root (iteration 98): ONE substantial NCERT fact per card (the HR pilot style);
    a pair only when one half is trivial without the other: a number and its context, or the two halves of one contrast."""
    out, pend = {}, [x for x in facts if not x.get("covered") and not FIGLABEL.match(str(x.get("fact") or ""))]
    i = 0
    while i < len(pend) and sum(len(v) for v in out.values()) < limit:
        a = pend[i]
        b = pend[i + 1] if i + 1 < len(pend) else None
        shared = b is not None and b["k"] == a["k"] and len(set(_toks(a["fact"])) & set(_toks(b["fact"]))) >= 2
        contrast = shared and a.get("type") == b.get("type") == "comparison"
        bare = lambda x: x.get("type") == "number" and (len(x["fact"].split()) <= 5 or re.match(r"(It|This|These|They|Its|Their)\b", x["fact"]))  # noqa: E731
        number_ctx = b is not None and b["k"] == a["k"] and (bare(a) or bare(b))  # a number that cannot stand alone + its context
        pair = contrast or number_ctx
        out.setdefault(a["k"], []).append(a["fact"] + (" | " + b["fact"] if pair else ""))
        i += 2 if pair else 1
    return out


FIGLABEL = re.compile(r"^\s*(?:Figure|Fig\.)\s*\d")  # root (iteration 103): "Figure 7.6a represents Cartilage" is a figure label, not a fact


def share(facts: list) -> float:
    """Coverage of the real facts: figure-label lines are the trivial residue the completion standard allows, so they never count."""
    real = [x for x in facts if not FIGLABEL.match(str(x.get("fact") or ""))]
    return round(sum(1 for x in real if x.get("covered")) / max(1, len(real)), 3)
