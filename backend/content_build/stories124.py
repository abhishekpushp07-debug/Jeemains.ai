"""Phase 124 bucket 3 `stories-copy` (ledger bucket launch-copy, $7): every served Story/Formula slide (REQ-12404).

    python -m content_build.stories124 code                  $0: LaTeX renders, both SVGs present AND made from this LaTeX, each SVG
                                                             served by /api/stories/svg, text/title present, source card present
    python -m content_build.stories124 calibrate <flash|pro> seeded faults on slides with their source card -> catch rate (need >= 0.90)
    python -m content_build.stories124 facts <flash|pro> [--cap $]  every slide vs its source Wit Card (no card: vs NCERT, flagged as such)
    python -m content_build.stories124 hide <release>        a failing slide is hidden: a NEW ring version without it (older versions kept)
    python -m content_build.stories124 revert <release>      a newer version identical to the one before the release (never deleted)
Fixes are written only from a quoted source; this tool never rewrites a slide, so a failing slide is hidden.
Work files: /app/memory/product/phase124/work/stories_*."""
import hashlib
import json
import random
import re
import sys
from collections import Counter
from datetime import datetime, timezone

from content_build.quality import dollars_ok, braces_ok, db, norm
from content_build.rfgap124 import WORK, _append, _json, _rows, card_text, CARD_F
from features.stories import svg
from features.witcards.engine.core import Run

BUCKET = "launch-copy"
FLASH, PRO = ("gemini", "gemini-3-flash-preview"), ("gemini", "gemini-3.1-pro-preview")
MODEL = {"flash": FLASH, "pro": PRO}
EST = {"flash": 0.0012, "pro": 0.006}
CHECK = """You check short revision slides for NEET/JEE students. Each slide (title, text, and an optional LaTeX formula) was written from ONE
source card (given with it; when no card is given, judge by standard NCERT facts). A slide is NOT ok if: a number, unit, sign,
exponent, constant or term in the text or the formula is wrong; the formula does not match the text or the title; the slide states
something that contradicts its source card or NCERT; the slide is misleading or unreadable. Small wording differences are fine.
Recompute numbers and check each formula symbol by symbol.
Return JSON: {"items": [{"id": "...", "ok": true|false, "fault": "wrong_value|wrong_formula|contradicts_card|misleading|other|", "why": "<= 20 words"}]} with one entry per slide, same ids.

SLIDES:
"""


def latest(d) -> list:
    out = {}
    for r in d["story_rings"].find({}, {"_id": 0}).sort("version", -1):
        out.setdefault(r["id"], r)
    return [out[k] for k in sorted(out)]


def code() -> dict:
    d = db()
    rings = latest(d)
    stored = {x["name"] for x in d["story_svgs"].find({}, {"_id": 0, "name": 1})}
    slides = [(r["id"], s) for r in rings for s in r["slides"]]
    lx = list(dict.fromkeys(s["latex"] for _, s in slides if s.get("latex")))
    errs = dict(zip(lx, svg.errors(lx))) if lx else {}
    cards = {c["id"]: c for c in d["witcards"].find({"id": {"$in": [s["card_id"] for _, s in slides if s.get("card_id")]}}, {"_id": 0, "id": 1, "hidden": 1})}
    served = {}
    bad = []
    import requests
    http = requests.Session()
    for rid, s in slides:
        why = []
        if not norm(s.get("title")) or not norm(s.get("text")):
            why.append("empty title or text")
        if not dollars_ok(s.get("text") or "") or not dollars_ok(s.get("title") or ""):
            why.append("odd $ in text")
        if s.get("latex"):
            if not braces_ok(s["latex"]):
                why.append("latex: unbalanced braces")
            if errs.get(s["latex"]):
                why.append(f"latex does not render: {errs[s['latex']]}")
            for look in svg.LOOKS:
                n = ((s.get("svg") or {}).get(look) or {}).get("name")
                if not n:
                    why.append(f"svg {look} missing")
                    continue
                if n != svg.name_of(s["latex"], look):
                    why.append(f"svg {look} is not made from this latex")
                if n not in stored:
                    why.append(f"svg {look} not in the store list")
                if n not in served:
                    try:
                        b = http.get(f"http://127.0.0.1:8001/api/stories/svg/{n}", timeout=30).content  # one keep-alive session
                        served[n] = b.lstrip().startswith(b"<svg")
                    except Exception:  # noqa: BLE001
                        served[n] = False
                if not served[n]:
                    why.append(f"svg {look} not served")
        if s.get("card_id"):
            c = cards.get(s["card_id"])
            if not c:
                why.append("source card missing")
            elif c.get("hidden"):
                why.append("source card hidden")
        if why:
            bad.append({"ring": rid, "slide": s["id"], "why": why})
    res = {"rings": len(rings), "slides": len(slides), "formula_slides": sum(1 for _, s in slides if s.get("latex")),
           "with_card": sum(1 for _, s in slides if s.get("card_id")), "svgs_checked": len(served), "bad": bad,
           "by_reason": Counter(w.split(":")[0] for b in bad for w in b["why"])}
    (WORK / "stories_code.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    return res


def _items(d) -> tuple[list, dict]:
    rings = latest(d)
    sl = [{"id": f"{r['id']}:{s['id']}", "ring": r["id"], "title": s.get("title"), "text": s.get("text"), "latex": s.get("latex") or "",
           "card_id": s.get("card_id")} for r in rings for s in r["slides"]]
    cm = {c["id"]: c for c in d["witcards"].find({"id": {"$in": [x["card_id"] for x in sl if x["card_id"]]}}, {"_id": 0, "id": 1, **{k: 1 for k in CARD_F}})}
    return sl, cm


def run_check(key: str, items: list, cm: dict, name: str, cap: float, tag: str, batch: int = 15) -> int:
    run = Run(f"{BUCKET}:{tag}", cap, BUCKET)
    n = 0
    for i in range(0, len(items), batch):
        part = items[i:i + batch]
        body = [{"id": x["id"], "title": x["title"], "text": x["text"], "formula": x["latex"],
                 "source_card": card_text(cm[x["card_id"]]) if x.get("card_id") in cm else ""} for x in part]
        try:
            raw = run.ai("text", *MODEL[key], "Reply with JSON only.", CHECK + json.dumps(body, ensure_ascii=False), est=round(EST[key] * len(part), 4))
        except Exception as e:  # noqa: BLE001
            print("stopped:" if "cap" in str(e).lower() else "skipped:", str(e)[:160], flush=True)
            if "cap" in str(e).lower():
                break
            continue
        got = {str(v.get("id")): v for v in (_json(raw) or {}).get("items", []) if isinstance(v, dict)}
        rows = [{"id": x["id"], "ok": got[x["id"]]["ok"], "fault": got[x["id"]].get("fault") or "", "why": got[x["id"]].get("why") or "",
                 "card": bool(x.get("card_id") in cm), "model": MODEL[key][1], "at": datetime.now(timezone.utc).isoformat()}
                for x in part if x["id"] in got and isinstance(got[x["id"]].get("ok"), bool)]
        _append(name, rows)
        n += len(rows)
    return n


NEG = {"is": "is not", "are": "are not", "increases": "decreases", "decreases": "increases", "does": "does not", "can": "cannot", "higher": "lower", "lower": "higher"}


def _formula_fault(t: str) -> str:
    if re.search(r"\^\{?-?\d", t):
        return re.sub(r"\^\{?(-?\d+)\}?", lambda m: "^{" + str(int(m.group(1)) + 1) + "}", t, count=1)
    if "\\frac{" in t:
        return t.replace("\\frac{", "\\frac{2", 1)
    if "+" in t:
        return t.replace("+", "-", 1)
    if "=" in t:
        return t.replace("=", "= 2", 1)
    return t + " \\times 2"


def seed(pool: list, rnd: random.Random, per: int = 10) -> list:
    """40 known slides as they are + 10 seeded faults of each kind, each kind on slides where it can be made (the fault is the truth)"""
    good, rest = pool[: 4 * per], pool[4 * per:]
    out = [dict(x, _truth="ok") for x in good]
    used = set()

    def take(pred):
        got = [x for x in rest if x["id"] not in used and pred(x)][:per]
        used.update(x["id"] for x in got)
        return got
    for x in take(lambda x: re.search(r"\d", x["text"] or "")):
        m = re.search(r"\d+(\.\d+)?", x["text"]); v = m.group(0)
        nv = str(int(float(v) * 3 + 2)) if "." not in v else str(round(float(v) * 1.6, 2))
        out.append(dict(x, id=x["id"] + "-seed", text=x["text"][:m.start()] + nv + x["text"][m.end():], _truth="wrong_value"))
    for x in take(lambda x: bool(x["latex"])):
        out.append(dict(x, id=x["id"] + "-seed", latex=_formula_fault(x["latex"]), _truth="wrong_formula"))
    for x in take(lambda x: re.search(r"\b(" + "|".join(NEG) + r")\b", x["text"] or "")):
        t = re.sub(r"\b(" + "|".join(NEG) + r")\b", lambda m: NEG[m.group(1)], x["text"], count=1)
        out.append(dict(x, id=x["id"] + "-seed", text=t, _truth="contradicts_card"))
    sw = take(lambda x: True)
    for i, x in enumerate(sw):
        out.append(dict(x, id=x["id"] + "-seed", text=sw[(i + 3) % len(sw)]["text"], _truth="swapped_text"))
    return out


def calibrate(key: str, n: int = 80, rs: int = 1243) -> dict:
    d = db()
    sl, cm = _items(d)
    pool = sorted([x for x in sl if x["card_id"] in cm], key=lambda x: x["id"])
    rnd = random.Random(rs)
    rnd.shuffle(pool)
    items = seed(pool, rnd)
    rnd.shuffle(items)
    truth = {x["id"]: x["_truth"] for x in items}
    name = f"stories_cal2_{key}"
    have = _rows(name)
    left = [x for x in items if x["id"] not in have]
    if left:
        run_check(key, left, cm, name, 1.0, f"cal_{key}")
    got = _rows(name)
    seeded = [i for i, t in truth.items() if t != "ok" and i in got]
    goodi = [i for i, t in truth.items() if t == "ok" and i in got]
    caught = [i for i in seeded if got[i]["ok"] is False]
    res = {"checker": MODEL[key][1], "items": len(got), "seeded": len(seeded), "caught": len(caught), "catch_rate": round(len(caught) / max(1, len(seeded)), 3),
           "by_kind": {k: f"{sum(1 for i in caught if truth[i] == k)}/{sum(1 for i in seeded if truth[i] == k)}" for k in ("wrong_value", "wrong_formula", "contradicts_card", "swapped_text")},
           "good_flagged": sum(1 for i in goodi if got[i]["ok"] is False), "good": len(goodi), "spent_bucket": round(Run.spent_bucket(BUCKET), 4)}
    (WORK / f"{name}.result.json").write_text(json.dumps(res, indent=1))
    return res


def facts(key: str, cap: float) -> dict:
    d = db()
    sl, cm = _items(d)
    have = _rows("stories_facts")
    left = [x for x in sl if x["id"] not in have]
    print("to check", len(left), flush=True)
    n = run_check(key, left, cm, "stories_facts", cap, f"facts_{key}")
    got = _rows("stories_facts")
    return {"verdicts": n, "total": len(got), "fail": sum(1 for v in got.values() if not v["ok"]), "spent": round(Run.spent_bucket(BUCKET), 4)}


def _new_version(d, base: dict, slides: list, extra: dict) -> int:
    v = d["story_rings"].find_one({"id": base["id"]}, sort=[("version", -1)], projection={"_id": 0, "version": 1})["version"] + 1
    doc = {k: x for k, x in base.items() if k not in ("key", "version", "sha256", "imported_at", "slides", "is_test", "test_note", "restored_from")}
    raw = json.dumps(slides, sort_keys=True, ensure_ascii=False).encode()
    d["story_rings"].insert_one({**doc, "slides": slides, "key": f"{base['id']}@{v}", "version": v, "sha256": hashlib.sha256(raw).hexdigest(),
                                 "imported_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), **extra})
    return v


def hide(release: str, ids: list) -> dict:
    """ids: 'ring:slide' to hide (each with its reason in the log). One new version per touched ring."""
    from content_build.quality import LOGS
    from features.stories.importer import bundle
    d = db()
    why = {i: r for i, r in ids}
    log = {"release": release, "at": datetime.now(timezone.utc).isoformat(), "rings": []}
    for r in latest(d):
        drop = [s for s in r["slides"] if f"{r['id']}:{s['id']}" in why]
        if not drop:
            continue
        keep = [s for s in r["slides"] if f"{r['id']}:{s['id']}" not in why]
        v = _new_version(d, r, keep, {"release": release, "hidden_slides": [{"id": s["id"], "why": why[f"{r['id']}:{s['id']}"]} for s in drop]})
        log["rings"].append({"ring": r["id"], "from_version": r["version"], "to_version": v, "hidden": [s["id"] for s in drop]})
    LOGS.mkdir(parents=True, exist_ok=True)
    (LOGS / f"{release}.json").write_text(json.dumps(log, indent=1, ensure_ascii=False))
    b = bundle(d)
    return {"rings": len(log["rings"]), "hidden": sum(len(x["hidden"]) for x in log["rings"]), "bundle": b}


def revert(release: str) -> dict:
    from content_build.quality import LOGS
    from features.stories.importer import bundle
    d = db()
    log = json.loads((LOGS / f"{release}.json").read_text())
    n = 0
    for x in log["rings"]:
        prev = d["story_rings"].find_one({"id": x["ring"], "version": x["from_version"]}, {"_id": 0})
        _new_version(d, prev, prev["slides"], {"release": release + "-revert", "restored_from": x["from_version"]})
        n += len(x["hidden"])
    return {"restored_slides": n, "bundle": bundle(d)}


if __name__ == "__main__":
    a = sys.argv[1:]
    cap = float(a[a.index("--cap") + 1]) if "--cap" in a else 2.0
    if a[0] == "code":
        r = code()
        print(json.dumps({k: v for k, v in r.items() if k != "bad"}), len(r["bad"]), json.dumps(r["bad"][:10], ensure_ascii=False))
    elif a[0] == "calibrate":
        print(json.dumps(calibrate(a[1])))
    elif a[0] == "facts":
        print(json.dumps(facts(a[1], cap)))
    elif a[0] == "hide":  # the reviewed decisions: hide the listed slides, keep the NCERT-matching ones (reasons in the file)
        dec = json.load(open(WORK / "stories_decisions.json"))
        print(json.dumps(hide(a[1], list(dec["hide"].items())), default=str))
    elif a[0] == "revert":
        print(json.dumps(revert(a[1]), default=str))
