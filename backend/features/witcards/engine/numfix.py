"""Root (iteration 96, approved): rewrite the fact numbers numgate flagged - core / gist / ncert numbers that are not in the card's
NCERT section text - using ONLY that section text. A number stays only if the cached NCERT text has it; otherwise the fact is
stated without it. Every rewrite is re-checked ($0 number gate, field limits, content_audit figure gates) and goes through the
standard verifier (verify_all) before it is saved. Hard cap $0.90 from the repass bucket; Biology first.
Run: python3 -m features.witcards.engine.numfix [--cap 0.90]"""
import json
import os
import re
import sys
from collections import Counter, defaultdict

from . import content_audit as A
from . import numgate as N
from .core import CapReached, Run, db
from .verify import verify_all

ORDER = ("bio", "chem", "math", "phy")
SKIP = "neet-bio-12-human-reproduction"
LIM = {"core": 130, "gist": 160}  # core in words, gist in characters (importer LIMITS_V3)
BATCH = 8


def _sec(d: dict, secs: dict) -> str:
    m = re.search(r"(\d+\.\d+(?:\.\d+)?)", str(d.get("ncert") or ""))
    return secs.get(m.group(1)) if m and secs.get(m.group(1)) else ""


NAMED = {"wc-bio12-hr-v3-151": "the example gives a length (10-12 cm) that NCERT gives for the oviduct, not for this structure",
         "wc-bio12-hr-v3-003": "the example assumes 'exactly 3' tubules per lobule; NCERT says one to three"}


SUB, SUP = "₀₁₂₃₄₅₆₇₈₉", "⁰¹²³⁴⁵⁶⁷⁸⁹"
UNI = re.compile(r"[A-Za-z(\[][A-Za-z0-9()\[\]]*[₀-₉⁰-⁹¹²³⁺⁻][A-Za-z0-9₀-₉⁰-⁹¹²³⁺⁻()\[\]]*")
TEXT = ("title", "gist", "core", "example", "shortcut", "insight", "trap", "formula")


def _ascii(t: str) -> str:
    t = "".join(str(SUB.index(c)) if c in SUB else str(SUP.index(c)) if c in SUP else c for c in t)
    return t.replace("⁺", "+").replace("⁻", "-")


def _uni_tokens(d: dict) -> set:
    return {t for t in UNI.findall(" ".join(str(d.get(k) or "") for k in TEXT)) if _ascii(t) != t}


EXP = str.maketrans("0123456789-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻")


def restore(new: str, toks: set) -> str:
    """Put the card's own Unicode formulas back where a rewrite wrote them in ASCII (CO2 -> CO₂, H+ -> H⁺), and write powers of
    ten in the canonical ×10⁻⁶ style (a rewrite's '× 10–6' / '× 10^-6')."""
    new = re.sub(r"× ?10\^?(?:\(([–−-]?\d+)\)|([–−-]?\d+))(?![\d⁰-⁹])",  # iteration 100: paired brackets only
                 lambda m: "×10" + (m.group(1) or m.group(2)).replace("–", "-").replace("−", "-").translate(EXP), new)
    for t in sorted(toks, key=len, reverse=True):
        new = re.sub(r"(?<![A-Za-z0-9])" + re.escape(_ascii(t)) + r"(?![A-Za-z0-9])", t, new)
    return new


def unicode_lost(new: str, toks: set) -> list:
    """Iteration 98 gate: a formula the card writes with sub/superscripts must never come back as ASCII."""
    return [t for t in toks if re.search(r"(?<![A-Za-z0-9])" + re.escape(_ascii(t)) + r"(?![A-Za-z0-9])", new)]


FACTS_ONLY = bool(os.environ.get("NUMFIX_FACTS_ONLY"))  # iteration 98: the approved pass is the 340 fact numbers, not examples
WHOLE: dict = {}  # chapter -> its whole NCERT text (set by chapter_texts callers)


def _ex(d: dict) -> str:
    return re.sub(r"Check:.*$", "", re.sub(r"(?i)^illustrative( only| example)?\s*:\s*", "", str(d.get("example") or "")))


def _bad(d: dict, ok: set) -> dict:
    """Numbers not in the card's NCERT section text. Biology examples count too (iteration 97: a biological number in an example
    is a fact claim, so it must be NCERT's - labelling it 'illustrative' is not enough)."""
    fs = ("core", "gist", "ncert") + (("example",) if d["chapter_id"].startswith("neet-bio") and not FACTS_ONLY else ())
    whole = WHOLE.get(d["chapter_id"], "")
    out = {}
    for f in fs:
        t = N._strip_tag(d.get(f)) if f == "ncert" else _ex(d) if f == "example" else d.get(f)
        out[f] = sorted(n for n in N.card_nums(t) - ok - N.nums(d.get("formula")) - N.TRIVIAL if not N.same_phrase(t, n, whole))
    out = {f: v for f, v in out.items() if v}
    if d["id"] in NAMED:
        out["note"] = NAMED[d["id"]]
    return out


def excerpt(sec: str, d: dict, n: int = 10) -> str:
    """The NCERT sentences closest to the card (keyword overlap), in text order - a short, relevant prompt."""
    sents = [x.strip() for x in re.split(r"(?<=[.;?!])\s+", re.sub(r"\s+", " ", sec)) if 20 < len(x.strip()) < 600]
    key = {w for w in re.findall(r"[a-z]{4,}", f"{d.get('title')} {d.get('gist')} {d.get('core')}".lower())}
    sc = sorted(range(len(sents)), key=lambda i: -len(key & set(re.findall(r"[a-z]{4,}", sents[i].lower()))))[:n]
    return " ".join(sents[i] for i in sorted(sc))


def rewrite(run: Run, ch: str, cards: list, secs: dict, whole: str) -> dict:
    allnums = N.ncert_nums(whole)
    body, oks = [], {}
    for i, d in enumerate(cards):
        sec = _sec(d, secs) or whole
        oks[d["id"]] = N.ncert_nums(sec)  # iteration 97: the card's own section only
        body.append(f"=== CARD {i} ({d['id']}) ===\nNCERT text (closest sentences):\n{excerpt(sec, d)}\n\nCard title: {d['title']}\ncore: {d.get('core')}\n"
                    f"gist: {d.get('gist')}\n" + (f"example: {d.get('example')}\n" if "example" in _bad(d, oks[d['id']]) or d['id'] in NAMED else "")
                    + f"Problems: {_bad(d, oks[d['id']])}")
    prompt = ("Each revision card below states numbers that do not appear in its NCERT section text. Rewrite ONLY the fields named under Problems "
              "(core, gist and/or example). An example must use only numbers the NCERT text states (drop any 'Illustrative example:' "
              "label once it does); if NCERT gives no number for that fact, state the fact without a number. Rules: use ONLY facts from the given NCERT text; keep a number only if that exact number "
              "is in the NCERT text; otherwise state the same fact WITHOUT the number (never guess or round a value). Keep everything "
              "else in the field unchanged, the same meaning, plain text, whole sentences; core <= 120 words, gist <= 150 characters.\n\n"
              + "\n\n".join(body) + '\n\nReply JSON only: {"cards":[{"i":0,"core":"...","gist":"..."}]} - include only the rewritten fields (core, gist, example).')
    from .text2 import _json
    raw = run.ai("text", "gemini", "gemini-3-flash-preview", "You correct revision cards strictly against the NCERT textbook. Reply with JSON only.",
                     prompt, est=0.008, params={"max_tokens": 8000, "extra_body": {"thinking_config": {"thinking_level": "low"}}})
    r = _json(raw)
    if not (r or {}).get("cards"):  # a fenced / cut reply: read each whole {"i": ...} object on its own
        dec, objs, t = json.JSONDecoder(), [], str(raw)
        for m in re.finditer(r'\{\s*"i"\s*:', t):
            try:
                objs.append(dec.raw_decode(t[m.start():])[0])
            except ValueError:
                pass
        r = {"cards": objs}
    if not (r or {}).get("cards"):
        print("  numfix: unparsed reply", str(raw)[:300].replace("\n", " "), flush=True)
    got = {x.get("i"): x for x in (r or {}).get("cards") or [] if isinstance(x, dict)}
    out = {}
    for i, d in enumerate(cards):
        upd = {f: str(v).strip() for f, v in (got.get(i) or {}).items() if f in ("core", "gist", "example") and str(v or "").strip()}
        if not upd:
            continue
        toks = _uni_tokens(d)
        upd = {f: restore(v, toks) for f, v in upd.items()}
        if any(unicode_lost(v, toks) for v in upd.values()):
            continue  # iteration 98: the rewrite may not turn CO₂ into CO2
        new = dict(d, **upd)
        if {k: v for k, v in _bad(new, oks[d["id"]]).items() if k != "note"} or len(new["core"].split()) > LIM["core"] or len(new.get("gist") or "") > LIM["gist"]:
            continue  # still an un-sourced number, or over the field limits: not saved
        out[d["id"]] = upd
    return out


def main(cap: float, only: list | None = None, bucket: str = "repass", run_name: str | None = None) -> dict:
    from . import verify as V
    V.EFFORT = "low"  # the rewrite only removes / sources numbers; low thinking keeps verification inside the $0.90 cap
    W = db()["witcards"]
    by = defaultdict(list)
    for d in W.find({"hidden": {"$ne": True}}, {"_id": 0}):
        by[d["chapter_id"]].append(d)
    from .approvals import check
    check(run_name or RUN_NAME, bucket, cap, facts_only=FACTS_ONLY,
          chapters="all-but-hr" if only is None else "one-bio" if len(only) == 1 and only[0].startswith("neet-bio") else "custom")
    run = Run(run_name or RUN_NAME, cap, bucket=bucket)
    if only is not None:
        by = defaultdict(list, {c: v for c, v in by.items() if c in only})
    rep, done = Counter(), []
    if only is None:
        by.pop(SKIP, None)  # iteration 98: HR is under root's independent re-check - untouched
    chs = sorted(by, key=lambda c: (c != "neet-bio-12-human-reproduction", ORDER.index(c.split("-")[1]) if c.split("-")[1] in ORDER else 9, c))
    try:
        for ch in chs:
            secs, whole = N.chapter_texts(ch)
            WHOLE[ch] = whole
            subj = ch.split("-")[1]
            allnums = N.ncert_nums(whole)
            by[ch] = [d for d in by[ch] if {k: v for k, v in _bad(d, N.ncert_nums(_sec(d, secs) or whole)).items() if k != "note"} or d["id"] in NAMED and not d.get("numfix_prev")]  # a restart skips fixed cards
            for k in range(0, len(by[ch]), BATCH):
                part = by[ch][k:k + BATCH]
                rep[subj + ":flagged"] += len(part)
                ups = rewrite(run, ch, part, secs, whole)
                cand = [dict(d, **ups[d["id"]]) for d in part if d["id"] in ups]
                if not cand:
                    continue
                log: dict = {}
                kept = {c["id"]: c for c in verify_all(run, cand, log, "numfix96", batch=BATCH, single_retry=False)}
                for d in part:
                    c = kept.get(d["id"])
                    if not c or d["id"] not in ups:
                        continue
                    toks = _uni_tokens(d)
                    c = dict(c, **{f: restore(c[f], toks) for f in TEXT if isinstance(c.get(f), str)})
                    fields = {f: c.get(f) for f in ("core", "gist", "example", "shortcut", "insight", "trap") if c.get(f) != d.get(f)}
                    if any(unicode_lost(str(v or ""), toks) for v in fields.values()):
                        rep[subj + ":rejected (unicode)"] += 1
                        continue
                    if {k: v for k, v in _bad(c, N.ncert_nums(_sec(c, secs) or whole)).items() if k != "note"} or A.figure_problems(c) or len(str(c.get("core") or "").split()) > LIM["core"]:
                        rep[subj + ":rejected after verify"] += 1
                        continue
                    W.update_one({"id": d["id"]}, {"$set": {**fields, "numfix_prev": {f: d.get(f) for f in fields}}})
                    rep[subj + ":fixed"] += 1
                    done.append(d["id"])
            print("NUMFIX", ch, dict(rep), "spent", round(run.spent(), 4), flush=True)
    except CapReached as e:
        print("CAP", str(e)[:120], flush=True)
    except Exception as e:  # noqa: BLE001 - owner (19 Dec): a Universal Key error stops safely, never a retry loop
        if re.search(r"Daily spend limit|[Oo]ut of balance|[Ii]nsufficient (balance|credits?)|[Bb]udget has been exceeded|budget_exceeded", str(e)):
            print("KEY-ERROR", str(e)[:160], flush=True)
        else:
            raise
    json.dump({"report": dict(rep), "fixed": done, "spent": run.spent()}, open(f"/app/memory/product/phase62/{run_name or RUN_NAME}.json", "w"), indent=1)
    return {"report": dict(rep), "spent": round(run.spent(), 4)}


RUN_NAME = "numfix98"  # iteration 98: a fresh $0.90 cap (numfix96 closed at $0.881)


if __name__ == "__main__":
    from .supervised import require
    require("numfix")  # root (iteration 96): lanes run only under the watchdog
    cap = float(sys.argv[sys.argv.index("--cap") + 1]) if "--cap" in sys.argv else 0.90
    print("DONE", main(cap), flush=True)
