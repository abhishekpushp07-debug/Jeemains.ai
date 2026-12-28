"""Phase 110 · L4 content quality gate ($0 AI). Read-only by default.

    cd /app/backend && python3 -m content_build.quality report            # validators + per-chapter health (MD + JSON)
    cd /app/backend && python3 -m content_build.quality apply <release>   # safe fixes + quarantine, logged with before-state
    cd /app/backend && python3 -m content_build.quality revert <release>  # one command: puts every touched doc back

REQ-11001 validators: Wit Cards, Rapid Fire, Match, Stories, Colleges, Rank data.
REQ-11003 quarantine = a hidden flag + reason, never a delete:
  - Wit Cards: hidden=True, hidden_reason="p110 quarantine: …" (production keeps it through the bundle's hash resync);
  - Rapid Fire: wc.served=False, wc.removed={at, reason}, wc.history += event (the bundle's content_cards sync mark carries it).
REQ-11007: an item is quarantined only if its chapter keeps >= its minimum (Wit Cards 10, RF 20 served); otherwise it stays served
and the chapter is flagged for P114/P115.
REQ-11004 safe fixes: whitespace (trim, doubled spaces, NBSP), zero-width / control characters, doubled LaTeX backslashes before a
known command (\\\\frac -> \\frac) - each with a before/after line in the diff log.
Outputs go to /app/memory/product/phase110/ (small text files only).
"""
import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

from dotenv import dotenv_values
from pymongo import MongoClient

OUT = Path("/app/memory/product/phase110")
LOGS = OUT / "releases"
WC_MIN, RF_MIN = 10, 20
ZW = re.compile("[\u200b\u200c\u200d\u2060\ufeff\u00ad]")
CTRL = re.compile("[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
LATEX_CMDS = "frac|sqrt|vec|text|mathrm|times|cdot|alpha|beta|gamma|delta|theta|lambda|mu|pi|sigma|omega|Delta|sum|int|lim|infty|left|right|le|ge|ne|approx|propto|rightarrow|Rightarrow|circ|hat|bar|dot|ddot|over|partial|nabla|pm|mp"
DOUBLE_ESC = re.compile(r"\\\\(" + LATEX_CMDS + r")(?![A-Za-z])")
NEET_LABELS = {"NEET": "NEET", "NEET UG": "NEET", "NEET-UG": "NEET", "NEET (UG)": "NEET"}  # REQ-11005: one display/exam label
STATES = {"Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chhattisgarh", "Goa", "Gujarat", "Haryana", "Himachal Pradesh", "Jharkhand",
          "Karnataka", "Kerala", "Madhya Pradesh", "Maharashtra", "Manipur", "Meghalaya", "Mizoram", "Nagaland", "Odisha", "Punjab", "Rajasthan",
          "Sikkim", "Tamil Nadu", "Telangana", "Tripura", "Uttar Pradesh", "Uttarakhand", "West Bengal", "Andaman and Nicobar Islands", "Chandigarh",
          "Dadra and Nagar Haveli and Daman and Diu", "Delhi", "Jammu and Kashmir", "Ladakh", "Lakshadweep", "Puducherry"}


def db():
    e = dotenv_values("/app/backend/.env")
    return MongoClient(e["MONGO_URL"])[e["DB_NAME"]]


def norm(s) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", str(s or ""))).strip().lower()


def braces_ok(s: str) -> bool:
    d = 0
    for i, ch in enumerate(s or ""):
        if ch == "{" and (i == 0 or s[i - 1] != "\\"):
            d += 1
        elif ch == "}" and (i == 0 or s[i - 1] != "\\"):
            d -= 1
            if d < 0:
                return False
    return d == 0


def dollars_ok(s: str) -> bool:
    return (len(re.findall(r"(?<!\\)\$", s or "")) % 2) == 0


def safe_fix(s):
    """REQ-11004: returns the fixed string (or the same object when nothing is safe to change)."""
    if not isinstance(s, str):
        return s
    t = CTRL.sub("", ZW.sub("", s)).replace("\u00a0", " ")
    t = re.sub(r"[ \t]{2,}", " ", t).strip()
    t = DOUBLE_ESC.sub(lambda m: "\\" + m.group(1), t)
    return t


# ---------------------------------------------------------------- validators (REQ-11001)
def check_witcard(c: dict) -> list:
    bad = []
    if not norm(c.get("title")) or not norm(c.get("core")):
        bad.append("empty: title or core")
    core = c.get("core") or ""
    if core and not (20 <= len(core) <= 1500):  # long cores are by design (depth cards); empty/stub or runaway text is not
        bad.append(f"length: core {len(core)} chars")
    f = c.get("formula") or ""
    if f and not braces_ok(f):
        bad.append("latex: unbalanced braces in formula")
    if f and not c.get("formula_svg"):
        bad.append("latex: formula has no rendered svg")
    for k in ("core", "insight", "trap", "shortcut", "example"):
        if c.get(k) and not dollars_ok(c[k]):
            bad.append(f"latex: odd $ in {k}")
    return bad


def check_rf(c: dict) -> list:
    bad, opts = [], c.get("options") or []
    if len(opts) != 4:
        bad.append(f"options: {len(opts)} (need 4)")
    if not isinstance(c.get("answer"), int) or not 0 <= c["answer"] < max(1, len(opts)):
        bad.append("key: answer is not exactly one valid option")
    if len({norm(o) for o in opts}) != len(opts) or any(not norm(o) for o in opts):
        bad.append("options: duplicate or empty option")
    if not norm(c.get("prompt")):
        bad.append("empty: prompt")
    if not norm(c.get("explain")):
        bad.append("explanation: missing")
    for k in ("prompt", "explain"):
        if c.get(k) and (not braces_ok(c[k]) or not dollars_ok(c[k])):
            bad.append(f"latex: unbalanced in {k}")
    if any(o and (not braces_ok(o) or not dollars_ok(o)) for o in opts):
        bad.append("latex: unbalanced in an option")
    return bad


def check_story(r: dict, svgs: set) -> list:
    bad = []
    for sl in r.get("slides") or []:
        if not norm(sl.get("title")) and not norm(sl.get("text")):
            bad.append(f"slide {sl.get('id')}: empty")
        if sl.get("latex") and not sl.get("svg") and f"{r.get('id')}:{sl.get('id')}" not in svgs:
            bad.append(f"slide {sl.get('id')}: latex without svg")
        img = sl.get("image") or sl.get("img")
        if isinstance(img, dict) and not (img.get("key") or img.get("url")):
            bad.append(f"slide {sl.get('id')}: image ref without key")
    return bad


def check_colleges(rows: list) -> dict:
    out, seen = {}, defaultdict(list)
    from features.colleges.mode import is_test
    for c in rows:
        if is_test(c.get("id")):
            continue  # test fixtures: never served on a production server (features.colleges.mode.hidden)
        bad = [f"missing: {k}" for k in ("id", "name", "short", "city", "state", "stream", "type") if not norm(c.get(k))]
        st = {"pondicherry": "puducherry", "orissa": "odisha"}.get(norm(c.get("state")).replace(" & ", " and "), norm(c.get("state")).replace(" & ", " and "))
        if c.get("state") and st not in {x.lower() for x in STATES}:
            bad.append(f"state: '{c['state']}' is not an Indian state/UT")
        seen[(norm(c.get("name")), norm(c.get("city")), c.get("stream"))].append(c.get("id"))
        if bad:
            out[c.get("id")] = bad
    for (n, _, _), ids in seen.items():
        if n and len(ids) > 1:
            for i in ids:
                out.setdefault(i, []).append(f"duplicate name with {[x for x in ids if x != i]}")
    return out


def check_rank() -> dict:
    import gzip
    base = Path("/app/backend/data/rank")
    out = {}
    d = json.load(gzip.open(base / "jee_main_2026.json.gz"))
    cats = {"OPEN", "EWS", "OBC-NCL", "SC", "ST", "OPEN (PwD)", "EWS (PwD)", "OBC-NCL (PwD)", "SC (PwD)", "ST (PwD)"}
    bad_cat = Counter(r[2] for r in d["seats"] if r[2] not in cats)
    order = sum(1 for r in d["seats"] if any(o > c for o, c in zip(r[5], r[6]) if o and c))
    mono = 0
    for paper, m in d["marks"].items():
        for k, xs in m.items():
            if isinstance(xs, list) and all(isinstance(x, (int, float)) for x in xs) and xs != sorted(xs) and xs != sorted(xs, reverse=True):
                mono += 1
    out["jee_main_2026"] = {"rows": len(d["seats"]), "bad_categories": dict(bad_cat), "opening_gt_closing": order, "non_monotonic_mark_tables": mono}
    c = json.load(open(base / "comedk_2026.json"))
    pts_bad = 0
    for src in c.get("marks_rank") or []:
        pts = sorted(src.get("points") or [], key=lambda p: -p[0])
        pts_bad += sum(1 for a, b in zip(pts, pts[1:]) if b[1] < a[1])
    out["comedk_2026"] = {"marks_rank_sources": len(c.get("marks_rank") or []), "rank_not_monotonic": pts_bad}
    return out


# ---------------------------------------------------------------- report (REQ-11002, 11005, 11006, 11008)
def syllabus(ex: str) -> list:
    import urllib.request
    s = json.loads(urllib.request.urlopen(f"http://localhost:8001/api/content/syllabus?exam={ex}", timeout=30).read())
    out = []
    for sub in s["subjects"]:
        for g in sub.get("groups") or [{"classes": sub.get("classes") or []}]:
            for cl in g["classes"]:
                out += [(ch["id"], sub["name"], ch["name"]) for ch in cl["chapters"]]
    return out


def report(write: bool = True) -> dict:
    d = db()
    res = {"at": datetime.now(timezone.utc).isoformat(), "witcards": {}, "rf": {}, "match": {}, "stories": {}, "colleges": {}, "rank": {}}
    wc_by = defaultdict(lambda: Counter())
    wc_broken, fixes = [], []
    for c in d["witcards"].find({}, {"_id": 0, "glyphs": 0, "figure_history": 0}):
        bad = check_witcard(c) if not c.get("hidden") else []
        links = c.get("links") or [c.get("chapter_id")]
        status = "quarantined" if str(c.get("hidden_reason") or "").startswith("p110 quarantine") else "hidden" if c.get("hidden") else "broken" if bad else "verified"
        for ch in links:
            wc_by[ch][status] += 1
        if bad:
            wc_broken.append({"id": c["id"], "chapter": c.get("chapter_id"), "links": links, "why": bad})
        for k in ("title", "core", "insight", "trap", "shortcut", "example", "gist"):
            if isinstance(c.get(k), str) and safe_fix(c[k]) != c[k]:
                fixes.append({"col": "witcards", "id": c["id"], "field": k, "before": c[k], "after": safe_fix(c[k])})
    rf_by = defaultdict(lambda: Counter())
    rf_broken, labels = [], Counter()
    for c in d["content_cards"].find({}, {"_id": 0, "id": 1, "prompt": 1, "options": 1, "answer": 1, "explain": 1, "verified": 1, "review_status": 1, "syllabus": 1,
                                          "wc.served": 1, "wc.links": 1, "wc.chapter_id": 1, "wc.removed": 1, "wc.exam": 1}):
        wc = c.get("wc") or {}
        labels[c.get("syllabus")] += 1
        served = bool(wc.get("served"))
        bad = check_rf(c) if served else []
        q = bool(re.match(r"p1[12]\d\S* quarantine", str((wc.get("removed") or {}).get("reason") or "")))  # p110 + the P114/P115 releases + P124
        status = "quarantined" if q else ("broken" if bad else ("verified" if c.get("verified") == 1 else "pending")) if served else "not_served"
        for ch in wc.get("links") or [wc.get("chapter_id")]:
            rf_by[ch][status] += 1
        if bad:
            rf_broken.append({"id": c["id"], "chapter": wc.get("chapter_id"), "links": wc.get("links") or [], "why": bad})
        for k in ("prompt", "explain"):
            if served and isinstance(c.get(k), str) and safe_fix(c[k]) != c[k]:
                fixes.append({"col": "content_cards", "id": c["id"], "field": k, "before": c[k], "after": safe_fix(c[k])})
        for i, o in enumerate(c.get("options") or []):
            if served and isinstance(o, str) and safe_fix(o) != o and safe_fix(o):
                fixes.append({"col": "content_cards", "id": c["id"], "field": f"options.{i}", "before": o, "after": safe_fix(o)})
    # Match is checked by its own offline tool (Match's module boundary: nothing outside it imports Match); its result is read here
    mp = OUT / "match_health.json"
    m_bad = json.loads(mp.read_text())["broken"] if mp.exists() else {"_": ["run the Match health tool first (see README in content_health.md)"]}
    svgs = set()
    st_bad = {r["id"]: b for r in d["story_rings"].find({}, {"_id": 0}) if (b := check_story(r, svgs))}
    col_bad = check_colleges(list(d["colleges"].find({}, {"_id": 0})))
    # chapters, minimums, verified-first eligibility
    chapters = {}
    for ex in ("JEE", "NEET"):
        for cid, subj, name in syllabus(ex):
            w, r = wc_by.get(cid, Counter()), rf_by.get(cid, Counter())
            wc_live = w["verified"] + w["broken"]
            rf_live = r["verified"] + r["pending"] + r["broken"]
            chapters[cid] = {"exam": ex, "subject": subj, "name": name,
                             "witcards": {"verified": w["verified"], "broken": w["broken"], "quarantined": w["quarantined"], "hidden": w["hidden"]},
                             "rf": {"verified": r["verified"], "pending": r["pending"], "broken": r["broken"], "quarantined": r["quarantined"]},
                             "wc_below_min": wc_live < WC_MIN, "rf_below_min": rf_live < RF_MIN,
                             "rf_verified_first": r["verified"] >= RF_MIN,
                             "flag": ("P115" if ex == "NEET" else "P114") if (rf_live < RF_MIN or r["verified"] < RF_MIN) else ("P115" if wc_live < WC_MIN and ex == "NEET" else "")}
    neet_missing = sorted([cid for cid, x in chapters.items() if x["exam"] == "NEET" and (x["witcards"]["verified"] + x["witcards"]["broken"]) == 0])
    neet_thin = sorted([cid for cid, x in chapters.items() if x["exam"] == "NEET" and 0 < (x["witcards"]["verified"] + x["witcards"]["broken"]) < WC_MIN])
    served_v = sum(x["rf"]["verified"] for x in chapters.values()); served_p = sum(x["rf"]["pending"] for x in chapters.values())
    res.update({"witcards": {"broken": wc_broken}, "rf": {"broken": rf_broken, "labels": dict(labels), "label_map": NEET_LABELS},
                "match": {"broken": m_bad}, "stories": {"broken": st_bad}, "colleges": {"broken": col_bad}, "rank": check_rank(),
                "fixes": fixes, "chapters": chapters, "neet_witcards_missing": neet_missing, "neet_witcards_thin": neet_thin,
                "rf_serving": {"verified_link_rows": served_v, "pending_link_rows": served_p,
                               "verified_share": round(served_v / max(1, served_v + served_p), 3),
                               "verified_first_chapters": sum(1 for x in chapters.values() if x["rf_verified_first"]), "chapters": len(chapters)}})
    if write:
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / "content_health.json").write_text(json.dumps(res, indent=1, ensure_ascii=False, default=str))
        write_md(res)
    return res


def write_md(r: dict) -> None:
    ch = r["chapters"]
    L = ["# Phase 110 · Content health (per chapter)", "", f"Generated {r['at'][:19]}Z by `python3 -m content_build.quality report`. Machine-readable: `content_health.json`.", "",
         "## Totals", "",
         f"- Wit Cards broken (served): **{len(r['witcards']['broken'])}**; Rapid Fire broken (served): **{len(r['rf']['broken'])}**; Match published sets failing a rule: **{len(r['match']['broken'])}**;"
         f" story rings with a bad slide: **{len(r['stories']['broken'])}**; colleges with a field problem: **{len(r['colleges']['broken'])}**.",
         f"- Rank data: `{json.dumps(r['rank'])}`",
         f"- Safe mechanical fixes available: **{len(r['fixes'])}** (whitespace / invisible characters / doubled LaTeX escapes).",
         f"- RF serving today: verified share **{r['rf_serving']['verified_share']*100:.1f}%** of chapter-served rows; verified-first possible in **{r['rf_serving']['verified_first_chapters']} / {r['rf_serving']['chapters']}** chapters (≥ {RF_MIN} verified).",
         f"- Syllabus labels in RF data: `{json.dumps(r['rf']['labels'])}` → shown as one label via `{json.dumps(r['rf']['label_map'])}`.",
         f"- NEET chapters with **no** Wit Cards after id mapping: **{len(r['neet_witcards_missing'])}**; with 1–{WC_MIN - 1}: **{len(r['neet_witcards_thin'])}**.", "",
         "## Chapters", "", "| Chapter | Exam | WC ok / broken / quar. | RF verified / pending / broken / quar. | Flag |", "|---|---|---|---|---|"]
    for cid, x in sorted(ch.items(), key=lambda kv: (kv[1]["exam"], kv[1]["subject"], kv[0])):
        w, f = x["witcards"], x["rf"]
        mark = (" ⚠WC<10" if x["wc_below_min"] else "") + (" ⚠RF<20" if x["rf_below_min"] else "")
        L.append(f"| {x['name']} (`{cid}`) | {x['exam']} | {w['verified']} / {w['broken']} / {w['quarantined']} | {f['verified']} / {f['pending']} / {f['broken']} / {f['quarantined']} | {x['flag']}{mark} |")
    L += ["", "## NEET Wit Cards: truly missing chapters", ""] + [f"- `{c}` {ch[c]['subject']} · {ch[c]['name']}" for c in r["neet_witcards_missing"]] + ["", "## NEET Wit Cards: thin chapters (< 10)", ""] + \
         [f"- `{c}` {ch[c]['subject']} · {ch[c]['name']} ({ch[c]['witcards']['verified']})" for c in r["neet_witcards_thin"]]
    (OUT / "content_health.md").write_text("\n".join(L) + "\n")


# ---------------------------------------------------------------- apply / revert (REQ-11003, 11004, 11007, 11011)
def apply(release: str) -> dict:
    d, r = db(), report(write=False)
    LOGS.mkdir(parents=True, exist_ok=True)
    log = {"release": release, "at": datetime.now(timezone.utc).isoformat(), "fixes": [], "quarantine": [], "held": []}
    for f in r["fixes"]:
        col = d[f["col"]]
        doc = col.find_one({"id": f["id"]}, {"_id": 0, f["field"].split(".")[0]: 1})
        cur = doc
        for part in f["field"].split("."):
            cur = cur[int(part)] if isinstance(cur, list) else (cur or {}).get(part)
        if cur != f["before"]:
            continue
        extra = {"wc.synced.at": datetime.now(timezone.utc).isoformat()} if f["col"] == "content_cards" else {}  # production re-applies newer marks
        col.update_one({"id": f["id"]}, {"$set": {f["field"]: f["after"], **extra}})
        log["fixes"].append(f)
    # a formula that only lacks its rendered SVG is fixed mechanically (the same local TeX->SVG + 64ex rule the importer uses)
    svg_only = [b for b in r["witcards"]["broken"] if b["why"] == ["latex: formula has no rendered svg"]]
    if svg_only:
        import hashlib
        from features.witcards.engine.tex77 import _svg
        docs = {x["id"]: x for x in d["witcards"].find({"id": {"$in": [b["id"] for b in svg_only]}}, {"_id": 0})}
        rendered = _svg({i: x["formula"] for i, x in docs.items()})
        now = datetime.now(timezone.utc).isoformat()
        for i, sv in rendered.items():
            if sv.get("error"):
                continue
            x = docs[i]
            doc = {k: v for k, v in x.items() if k not in ("hash", "created_at")}
            doc.update(formula_svg=sv["svg"], glyphs=sv["glyphs"])
            h = hashlib.sha256(json.dumps(doc, sort_keys=True, default=str).encode()).hexdigest()[:16]
            d["witcards"].update_one({"id": i}, {"$set": {"formula_svg": sv["svg"], "glyphs": sv["glyphs"], "hash": h},
                                                 "$push": {"text_history": {"at": now, "field": "formula_svg", "event": f"p110 render missing svg ({release})"}}})
            log["fixes"].append({"col": "witcards", "id": i, "field": "formula_svg+glyphs+hash", "before": {k: x.get(k) for k in ("formula_svg", "glyphs", "hash")}, "after": "rendered"})
        r["witcards"]["broken"] = [b for b in r["witcards"]["broken"] if not (b in svg_only and not rendered.get(b["id"], {}).get("error"))]
    live_wc = {cid: x["witcards"]["verified"] + x["witcards"]["broken"] for cid, x in r["chapters"].items()}
    live_rf = {cid: x["rf"]["verified"] + x["rf"]["pending"] + x["rf"]["broken"] for cid, x in r["chapters"].items()}
    at = datetime.now(timezone.utc).isoformat()
    for b in r["witcards"]["broken"]:
        chs = [c for c in b["links"] if c in live_wc]
        if any(live_wc[c] - 1 < WC_MIN for c in chs):
            log["held"].append({"col": "witcards", "id": b["id"], "why": b["why"], "chapters": chs})
            continue
        before = d["witcards"].find_one({"id": b["id"]}, {"_id": 0, "hidden": 1, "hidden_reason": 1})
        d["witcards"].update_one({"id": b["id"]}, {"$set": {"hidden": True, "hidden_reason": f"p110 quarantine ({release}): " + "; ".join(b["why"])}})
        for c in chs:
            live_wc[c] -= 1
        log["quarantine"].append({"col": "witcards", "id": b["id"], "why": b["why"], "before": before, "chapters": chs})
    for b in r["rf"]["broken"]:
        chs = [c for c in b["links"] if c in live_rf]
        if any(live_rf[c] - 1 < RF_MIN for c in chs):
            log["held"].append({"col": "content_cards", "id": b["id"], "why": b["why"], "chapters": chs})
            continue
        before = d["content_cards"].find_one({"id": b["id"]}, {"_id": 0, "wc.served": 1, "wc.removed": 1})
        d["content_cards"].update_one({"id": b["id"]}, {"$set": {"wc.served": False, "wc.removed": {"at": at, "reason": f"p110 quarantine ({release}): " + "; ".join(b["why"])}},
                                                         "$push": {"wc.history": {"at": at, "event": f"p110 quarantine ({release})", "why": b["why"]}}})
        for c in chs:
            live_rf[c] -= 1
        log["quarantine"].append({"col": "content_cards", "id": b["id"], "why": b["why"], "before": before, "chapters": chs})
    (LOGS / f"{release}.json").write_text(json.dumps(log, indent=1, ensure_ascii=False, default=str))
    return log


def revert(release: str) -> dict:
    d = db()
    log = json.loads((LOGS / f"{release}.json").read_text())
    n = 0
    for f in log["fixes"]:
        if f["field"] == "formula_svg+glyphs+hash":  # put the card back exactly as it was (no svg, old glyphs, old hash)
            n += d["witcards"].update_one({"id": f["id"]}, {"$set": f["before"]}).modified_count
            continue
        n += d[f["col"]].update_one({"id": f["id"], f["field"]: f["after"]}, {"$set": {f["field"]: f["before"]}}).modified_count
    at = datetime.now(timezone.utc).isoformat()
    for q in log["quarantine"]:
        b = q["before"] or {}
        if q["col"] == "witcards":
            upd = {"$set": {"hidden": b.get("hidden", False), "hidden_reason": b["hidden_reason"]}} if b.get("hidden_reason") else \
                {"$set": {"hidden": b.get("hidden", False)}, "$unset": {"hidden_reason": ""}}
            n += d["witcards"].update_one({"id": q["id"]}, upd).modified_count
        else:
            w = b.get("wc") or {}
            # a newer mark than the quarantine's, so production's sync re-applies the restored card too
            upd = {"$set": {"wc.served": w.get("served", True), "wc.synced.at": at}, "$push": {"wc.history": {"at": at, "event": f"p110 revert ({release})"}}}
            if w.get("removed"):
                upd["$set"]["wc.removed"] = w["removed"]
            else:
                upd["$unset"] = {"wc.removed": ""}
            n += d["content_cards"].update_one({"id": q["id"]}, upd).modified_count
    return {"reverted_docs": n, "release": release}


def _bundle_ids(name: str, key: str) -> dict:
    import gzip
    import hashlib
    p = Path("/app/backend/data/bundle") / f"{name}.jsonl.gz"
    out = {}
    if p.exists():
        for ln in gzip.open(p, "rt", encoding="utf-8"):
            d = json.loads(ln)
            k = d.get(key)
            out[str(k if not isinstance(k, dict) else json.dumps(k))] = hashlib.sha256(ln.encode()).hexdigest()
    return out


def export(release: str, kind: str = "release") -> dict:
    """REQ-11011: rebuild the deploy bundle (witcards: hash-resynced in production; content_cards: newer sync marks re-applied)
    and write the student-visible diff: which ids appear, change or disappear versus the bundle that was there before."""
    import gzip
    import hashlib
    from content_build.export_bundle import OUT as BOUT, clean, export_r1
    d = db()
    before = {"witcards": _bundle_ids("witcards", "id"), "content_cards": _bundle_ids("content_cards", "id")}
    export_r1(d, ["witcards"])
    docs = sorted((clean(x) for x in d["content_cards"].find({})), key=lambda x: str(x["id"]))
    path = BOUT / "content_cards.jsonl.gz"
    raw = "".join(json.dumps(x, sort_keys=True, ensure_ascii=False, default=str) + "\n" for x in docs).encode("utf-8")
    with gzip.GzipFile(path, "wb", compresslevel=9, mtime=0) as g:
        g.write(raw)
    man_p = BOUT / "manifest.json"
    man = json.loads(man_p.read_text())
    man["collections"]["content_cards"].update({"count": len(docs), "sha256": hashlib.sha256(raw).hexdigest(),
                                                "sync_mark": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S+00:00"), "release": release})
    man["release"] = {"id": release, "kind": kind, "at": datetime.now(timezone.utc).isoformat()}
    man_p.write_text(json.dumps(man, indent=1))
    after = {"witcards": _bundle_ids("witcards", "id"), "content_cards": _bundle_ids("content_cards", "id")}
    diff = {n: {"added": sorted(set(after[n]) - set(before[n])), "removed": sorted(set(before[n]) - set(after[n])),
                "changed": sorted(k for k in set(after[n]) & set(before[n]) if after[n][k] != before[n][k])} for n in after}
    return diff


def release_notes(release: str, log: dict, diff: dict) -> Path:
    q = Counter((x["col"], c) for x in log["quarantine"] for c in x["chapters"])
    L = [f"# Content release {release}", "", f"Built {log['at'][:19]}Z. Revert in one command: `cd /app/backend && python3 -m content_build.quality revert {release}`", "",
         "## What students will see change", "",
         f"- Quarantined (hidden, never deleted): **{sum(1 for x in log['quarantine'] if x['col'] == 'witcards')} Wit Cards**, **{sum(1 for x in log['quarantine'] if x['col'] == 'content_cards')} Rapid Fire questions**.",
         f"- Held back (kept serving, chapter would fall below its minimum, flagged for P114/P115): **{len(log['held'])}**.",
         f"- Safe text fixes (spaces, invisible characters, doubled LaTeX escapes): **{len(log['fixes'])}** - no visible wording change.", "",
         "| Content | Chapter | Items hidden |", "|---|---|---|"] + [f"| {'Wit Cards' if col == 'witcards' else 'Rapid Fire'} | `{ch}` | {n} |" for (col, ch), n in sorted(q.items())] + ["",
         "## Bundle diff against the previous deploy bundle (every id a student could notice)", ""]
    for n, x in diff.items():
        L.append(f"- **{n}**: {len(x['added'])} added, {len(x['changed'])} changed, {len(x['removed'])} removed" + (f" (changed: {', '.join(x['changed'][:25])}{' …' if len(x['changed']) > 25 else ''})" if x["changed"] else ""))
    L += ["", "## Items", ""] + [f"- {x['col']} `{x['id']}`: {'; '.join(x['why'])}" for x in log["quarantine"]] + \
         [f"- held {x['col']} `{x['id']}`: {'; '.join(x['why'])} (chapters {x['chapters']})" for x in log["held"]]
    p = LOGS / f"{release}.md"
    p.write_text("\n".join(L) + "\n")
    (LOGS / f"{release}.diff.json").write_text(json.dumps(diff, indent=1))
    return p


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "report"
    if cmd == "report":
        x = report()
        print(json.dumps({k: (len(v["broken"]) if isinstance(v, dict) and "broken" in v else None) for k, v in x.items() if isinstance(v, dict) and "broken" in v}),
              "fixes", len(x["fixes"]), "neet_missing", len(x["neet_witcards_missing"]), "neet_thin", len(x["neet_witcards_thin"]), json.dumps(x["rf_serving"]))
    elif cmd == "apply":  # quarantine + safe fixes, then the bundle, the notes and the diff
        lg = apply(sys.argv[2])
        df = export(sys.argv[2])
        print("fixes", len(lg["fixes"]), "quarantined", len(lg["quarantine"]), "held", len(lg["held"]), "notes", release_notes(sys.argv[2], lg, df),
              {n: {k: len(v) for k, v in x.items()} for n, x in df.items()})
        report()
    elif cmd == "revert":  # the database back to before the release, and the bundle rebuilt from it
        print(revert(sys.argv[2]), {n: {k: len(v) for k, v in x.items()} for n, x in export(sys.argv[2] + "-revert", "revert").items()})
        report()
