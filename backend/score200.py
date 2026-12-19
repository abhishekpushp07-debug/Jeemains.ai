"""Score 200 (Home's old BITSAT tile): Bloodline (Push to 160) and Wing Fire (Fly to 200), JEE Main target mocks.

Who owns what. jeelive.ai owns the two released banks (1,800 questions each, the PDF crops, keys and worked solutions),
issues every paper (the 24 published forms, and generated forms made against a reference recipe), runs the attempt
and grades it. This server owns three small things:
  1. The student's door  GET /api/score200/{track}: the track's 24 published mocks with this student's own state on
     each (start / resume / done), read from the website as the student (website: GET /score200/{series}, its names in
     handoff/website_to_app/05_SCORE200_CONNECTION.md: live, weightage_on, server_now, rules, phases[].mocks[] with
     mock / open / paper_id / mine, weightage[]) and handed to the phone in the shape it draws. Until the website has the
     door (404 / 405), every mock is "soon". A paper is started, and a Weightage Precised Mock asked for (website: POST
     /score200/{series}/weightage), through the website proxy (/api/jl/...), never here. Nothing is written.
  2. The bank's DNA (score200_dna/*.json, made by tools/score200_dna.py from the owner's workbooks): IDs, subject,
     format, mock and position, /85 score, figure credit, allocation chapter, route and phase. No stem, option, key or
     solution. It checks that an issued paper keeps the brief's paper rules.
  3. The owner's page  /api/owner/score200: both banks reconciled, the 24 reference recipes, what the website's door
     last answered, and "Check a paper" (paste its 75 question IDs in order)."""
import json
import math
import os
import re
import time
from collections import Counter
from functools import lru_cache
from html import escape
from pathlib import Path as FilePath
import secrets

from fastapi import APIRouter, HTTPException, Path, Request
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from choice import BUSY, NeedsSession
from jl_transport import UpstreamError, canonical_request
from matched import site_data
from owner_panel import NO_STORE, owner_session
from rf_access import verified_grant

DNA_DIR = FilePath(__file__).resolve().parent / "score200_dna"
TRACKS = ("bloodline", "wingfire")
SUBJECTS = ("P", "C", "M")
SUBJECT_NAMES = {"P": "Physics", "C": "Chemistry", "M": "Mathematics"}
MOCKS, PER_SUBJECT, MCQ, NUM = 24, 25, 20, 5
FAMILIES_AT_LEAST = {"P": 14, "C": 16, "M": 16}
CREDITED_TARGET = 8
WORKLOAD_TARGET_MIN = 190
# The brief's allowed whole-paper band splits (low → high).
BAND_SPLITS = {"bloodline": {(53, 22), (52, 23)}, "wingfire": {(23, 37, 15), (22, 38, 15)}}
TOP_BAND_PER_SUBJECT = {"wingfire": 5}  # Wing Fire keeps each subject's five questions at 80-85
ID_RE = re.compile(r"^[A-Z0-9][A-Z0-9_-]{0,63}$")
SET_RE = re.compile(r"^[A-Za-z0-9_-]{1,64}$")
NO_CACHE = {"Cache-Control": "no-store"}
_seen: dict = {}  # what the website's door last answered, per track (for the owner's page)


@lru_cache(maxsize=2)
def dna(track: str) -> dict:
    d = json.loads((DNA_DIR / f"{track}.json").read_text())
    d["by_id"] = {i["id"]: i for i in d["items"]}
    d["published"] = {m: [i["id"] for i in sorted((x for x in d["items"] if x["mock"] == m), key=lambda x: x["q"])] for m in range(1, MOCKS + 1)}
    return d


def _inside(score: float, edge) -> bool:
    lo, left, hi, right = edge
    return (score > lo if left == "(" else score >= lo) and (score < hi if right == ")" else score <= hi)


def band_of(d: dict, score: float) -> int:
    """Which broad band a released /85 score falls in, by the brief's exact boundaries (never a rounded score); -1 = none."""
    return next((k for k, e in enumerate(d["bands"]) if _inside(score, e)), -1)


def bin_of(d: dict, score: float) -> int:
    return next((k for k, e in enumerate(d["bins"]) if _inside(score, e)), -1)


def _label(edge) -> str:
    lo, left, hi, right = edge
    return f"{left}{lo},{hi}{right}"


def profile(d: dict, ids: list) -> dict:
    """The counts a paper is judged by: bands, credited figures, allocation families, routes, cells, minutes."""
    rows = [d["by_id"][i] for i in ids if i in d["by_id"]]
    out = {"bands": [0] * len(d["bands"]), "subject_bands": {s: [0] * len(d["bands"]) for s in SUBJECTS},
           "credited": {s: 0 for s in SUBJECTS}, "figures": {s: 0 for s in SUBJECTS}, "families": {}, "cells": Counter(),
           "routes": Counter(r["rt"] for r in rows if r["rt"]), "minutes": round(sum(r["est"] for r in rows) / 60, 1)}
    for r in rows:
        b = band_of(d, r["sc"])
        if b >= 0:
            out["bands"][b] += 1
            out["subject_bands"][r["s"]][b] += 1
        out["credited"][r["s"]] += r["cr"]
        out["figures"][r["s"]] += r["fig"]
        out["cells"][(r["s"], r["ch"], bin_of(d, r["sc"]))] += 1
    out["families"] = {s: len({r["ch"] for r in rows if r["s"] == s}) for s in SUBJECTS}
    return out


def check(track: str, ids: list, reference: int | None = None) -> dict:
    """Does this ordered list of question IDs make a valid paper of this series? Hard problems make it invalid;
    notes are for the owner. A published form is recognised (mode "published"); anything else is "generated"."""
    d = dna(track)
    ids = [str(i).strip().upper() for i in ids if str(i).strip()]
    problems, notes = [], []
    if len(ids) != 75:
        problems.append(f"{len(ids)} questions: a full paper has exactly 75.")
    dup = [i for i, n in Counter(ids).items() if n > 1]
    if dup:
        problems.append("Repeated: " + ", ".join(dup[:10]))
    unknown = [i for i in ids if i not in d["by_id"]]
    if unknown:
        other = [i for i in unknown if any(i in dna(t)["by_id"] for t in TRACKS if t != track)]
        problems.append(f"Not in {d['name']}'s released bank: " + ", ".join(unknown[:10]) + (" (from the other series)" if other else ""))
    held = [i for i in ids if i in d["by_id"] and not d["by_id"][i]["ok"]]
    if held:
        problems.append("Not released: " + ", ".join(held[:10]))
    rows = [d["by_id"].get(i) for i in ids]
    published = next((m for m, form in d["published"].items() if form == ids), None)
    mode = "published" if published else "generated"
    if len(ids) == 75 and not unknown:
        for k, s in enumerate(SUBJECTS):
            block = rows[k * PER_SUBJECT:(k + 1) * PER_SUBJECT]
            if any(r["s"] != s for r in block):
                problems.append(f"Questions {k * 25 + 1}-{k * 25 + 25} must all be {SUBJECT_NAMES[s]}.")
            elif [r["f"] for r in block] != ["m"] * MCQ + ["n"] * NUM:
                problems.append(f"{SUBJECT_NAMES[s]} must be 20 single-correct MCQs, then 5 numericals.")
    p = profile(d, ids)
    split = tuple(p["bands"])
    if split not in BAND_SPLITS[track]:
        problems.append(f"Band split {'/'.join(map(str, split))}; allowed " + " or ".join('/'.join(map(str, x)) for x in sorted(BAND_SPLITS[track], reverse=True)) + ".")
    top = TOP_BAND_PER_SUBJECT.get(track)
    if top is not None:
        off = [SUBJECT_NAMES[s] for s in SUBJECTS if p["subject_bands"][s][-1] != top]
        if off:
            problems.append(f"Each subject needs exactly {top} questions at 80-85: " + ", ".join(off) + ".")
    for s in SUBJECTS:
        if p["credited"][s] < CREDITED_TARGET:
            problems.append(f"{SUBJECT_NAMES[s]}: {p['credited'][s]} credited figures (at least {CREDITED_TARGET}).")
        elif p["credited"][s] > CREDITED_TARGET:
            notes.append(f"{SUBJECT_NAMES[s]}: {p['credited'][s]} credited figures (the reference keeps {CREDITED_TARGET}; more needs the owner's yes).")
        if p["families"][s] < FAMILIES_AT_LEAST[s]:
            problems.append(f"{SUBJECT_NAMES[s]}: {p['families'][s]} allocation chapters (at least {FAMILIES_AT_LEAST[s]}).")
    if mode == "generated":
        twice = [r for r, n in p["routes"].items() if n > 1]
        if twice:
            problems.append("Same route twice: " + ", ".join(twice[:8]) + ".")
        same = next((m for m, form in d["published"].items() if sorted(form) == sorted(ids)), None)
        if same:
            problems.append(f"Same 75 questions as published Mock {same}: not a new paper.")
    cells = []
    if reference:
        want = profile(d, d["published"][reference])
        for s in SUBJECTS:
            if want["subject_bands"][s] != p["subject_bands"][s]:
                problems.append(f"{SUBJECT_NAMES[s]} bands {'/'.join(map(str, p['subject_bands'][s]))}, Mock {reference} has {'/'.join(map(str, want['subject_bands'][s]))}.")
        for key in sorted(set(want["cells"]) | set(p["cells"])):
            if want["cells"][key] != p["cells"][key]:
                s, ch, b = key
                cells.append({"subject": SUBJECT_NAMES[s], "chapter": d["chapters"][ch], "bin": _label(d["bins"][b]) if b >= 0 else "?",
                              "want": want["cells"][key], "got": p["cells"][key]})
        if cells:
            problems.append(f"{len(cells)} chapter × score cells differ from Mock {reference}'s recipe.")
        overlap = len(set(ids) & set(d["published"][reference]))
        notes.append(f"{overlap} of 75 questions are Mock {reference}'s own.")
    if p["minutes"] > WORKLOAD_TARGET_MIN:
        notes.append(f"Author estimate {p['minutes']} min, over the {WORKLOAD_TARGET_MIN}-minute workload target: review under the owner's policy.")
    return {"track": track, "valid": not problems, "mode": mode, "published_mock": published, "reference": reference,
            "problems": problems, "notes": notes, "cells": cells[:60],
            "counts": {"bands": p["bands"], "subject_bands": {SUBJECT_NAMES[s]: v for s, v in p["subject_bands"].items()},
                       "credited": {SUBJECT_NAMES[s]: v for s, v in p["credited"].items()},
                       "families": {SUBJECT_NAMES[s]: v for s, v in p["families"].items()}, "minutes": p["minutes"]}}


# What the owner should know about a bank before Live (the website's pack 05_SCORE200_CONNECTION.md §6.2, 1 Dec 2026).
OWNER_NOTES = {"wingfire": [
    "WF-06-23 (Mock 06, Physics Q23, PDF page 599) prints a figure (solid sphere on a plank) that the source text does not list: "
    "the PDF has 598 figures, the text 597 (this page counts the text). Credited stays 576, so no recipe changes and the question "
    "shows its figure. Not a Live blocker: look at it in the website's Mock 06 gallery and pass the mock."]}


def inventory(track: str) -> dict:
    """The bank, reconciled: every count the brief names, and each of the 24 reference recipes judged by check()."""
    d = dna(track)
    items = d["items"]
    bands = [0] * len(d["bands"])
    bins = [0] * len(d["bins"])
    for i in items:
        bands[band_of(d, i["sc"])] += 1
        bins[bin_of(d, i["sc"])] += 1
    mocks = []
    for m in range(1, MOCKS + 1):
        c = check(track, d["published"][m])
        mocks.append({"n": m, "phase": d["phases"][d["mocks"][str(m)]["phase"] - 1], "estimate_min": d["mocks"][str(m)]["estimate_min"],
                      "valid": c["valid"], "problems": c["problems"], "bands": c["counts"]["bands"],
                      "credited": list(c["counts"]["credited"].values()), "families": list(c["counts"]["families"].values())})
    return {"track": track, "name": d["name"], "tag": d["tag"], "source": d["source"], "notes": OWNER_NOTES.get(track, []),
            "items": len(items), "distinct": len(d["by_id"]), "released": sum(i["ok"] for i in items),
            "subjects": {SUBJECT_NAMES[s]: sum(1 for i in items if i["s"] == s) for s in SUBJECTS},
            "mcq": sum(1 for i in items if i["f"] == "m"), "numerical": sum(1 for i in items if i["f"] == "n"),
            "figures": sum(i["fig"] for i in items), "credited": sum(i["cr"] for i in items),
            "bands": [{"band": _label(e), "count": n} for e, n in zip(d["bands"], bands)],
            "bins": [{"bin": _label(e), "count": n} for e, n in zip(d["bins"], bins)],
            "chapters": len(d["chapters"]), "routes": len({i["rt"] for i in items if i["rt"]}), "phases": d["phases"], "mocks": mocks}


# ----- the student's door ------------------------------------------------------------------------------------------

def _whole(v, top: int):
    if isinstance(v, str) and v.strip().isdigit():  # "3" as well as 3
        v = int(v.strip())
    return v if isinstance(v, int) and not isinstance(v, bool) and 0 <= v <= top else None


def _num(v):
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) else None


def _set(v):
    return v if isinstance(v, str) and SET_RE.match(v) else None


def shape_mine(a, now: float, top: int) -> dict:
    """One paper's state for this student, by the website's own rule (its rowState): Resume while the latest attempt is
    active and its clock has time left, Result once it is completed (or its clock ran out), else Start. The score shown
    is the student's best on that paper, out of the paper's maximum."""
    if not isinstance(a, dict) or not _set(a.get("attempt_id")):
        return {"state": "start"}
    status, deadline = a.get("status"), _num(a.get("deadline"))
    if status == "active" and deadline is not None and deadline > now:
        return {"state": "resume", "attempt": a["attempt_id"], "left": min(int(deadline - now), 4 * 3600)}
    if status in ("completed", "active"):
        out, best = {"state": "done", "attempt": a["attempt_id"]}, _num(a.get("best"))
        if best is not None:
            best = round(best, 2)
            out.update(score=int(best) if best.is_integer() else best, max=top)
        return out
    return {"state": "start"}


def shape_track(data) -> dict:
    """The website's series page (GET /api/score200/{series}) as the phone draws it: always Mock 1 … Mock 24 in order.
    A mock the website has not opened (or the whole series while it is not Live) is "soon"; the Weightage Precised Mocks
    card shows only while the website says `weightage_on`, with the student's own weightage papers, newest first."""
    live = isinstance(data, dict) and data.get("live") is True
    if not live:
        return {"ready": False, "mocks": [{"n": n, "state": "soon"} for n in range(1, MOCKS + 1)], "fresh_open": False, "fresh": []}
    now = _num(data.get("server_now")) or time.time()
    rules = data.get("rules") if isinstance(data.get("rules"), dict) else {}
    q, c = _whole(rules.get("questions"), 1000), _whole(rules.get("correct"), 100)
    top = q * c if q and c else 300
    given = {}
    for phase in data.get("phases") if isinstance(data.get("phases"), list) else []:
        for row in (phase.get("mocks") if isinstance(phase, dict) and isinstance(phase.get("mocks"), list) else []):
            n = _whole(row.get("mock"), MOCKS) if isinstance(row, dict) else None
            paper = _set(row.get("paper_id")) if n else None
            if paper and row.get("open") is True and n not in given:
                given[n] = {"n": n, "paper": paper, **shape_mine(row.get("mine"), now, top)}
    fresh = []
    for row in (data.get("weightage") if isinstance(data.get("weightage"), list) else [])[:20]:
        paper = _set(row.get("paper_id")) if isinstance(row, dict) else None
        if paper:
            fresh.append({"paper": paper, "reference": _whole(row.get("mock"), MOCKS), "number": _whole(row.get("number"), 100000),
                          **shape_mine(row.get("mine"), now, top)})
    return {"ready": bool(given), "mocks": [given.get(n) or {"n": n, "state": "soon"} for n in range(1, MOCKS + 1)],
            "fresh_open": data.get("weightage_on") is True, "fresh": fresh}


class Check(BaseModel):
    model_config = ConfigDict(extra="forbid")
    track: str = Field(pattern="^(bloodline|wingfire)$")
    ids: list[str] = Field(min_length=1, max_length=120)
    reference: int | None = Field(default=None, ge=1, le=MOCKS)


def make_router(db, client):
    r = APIRouter()

    async def student(request: Request) -> str:
        try:
            grant = await verified_grant(db, request.headers.get("authorization", "").removeprefix("Bearer "))
        except HTTPException:
            raise HTTPException(401, "Please sign in again.")
        return grant.get("sid") or ""

    async def site(sid: str, path: str):
        base, http = os.environ.get("JEELIVE_API", "").rstrip("/"), client()
        if not base or http is None:
            raise HTTPException(503, BUSY)
        jar = await db.jl_jars.find_one({"sid": sid, "site": {"$ne": "neetlive"}}, {"_id": 0, "cookies.access_token": 1}) if sid else None  # jeelive.ai's papers: a NeetLive session's cookie never goes there (jl_sites.py)
        cookie = ((jar or {}).get("cookies") or {}).get("access_token")
        headers = {"Accept": "application/json"}
        if isinstance(cookie, str) and cookie and not re.search(r"[\r\n;]", cookie):
            headers["Cookie"] = "access_token=" + cookie
        try:
            res = await canonical_request(http, "GET", f"{base}/{path}", path=path, params=None, body=None, headers=headers)
        except UpstreamError:
            raise HTTPException(503, BUSY)
        if res.status_code in (401, 403):
            raise NeedsSession()
        try:
            return res.status_code, site_data(res.json()) if res.is_success else None
        except ValueError:
            return res.status_code, None

    @r.get("/score200/{track}")
    async def track_mocks(request: Request, track: str = Path(..., pattern="^(bloodline|wingfire)$")):
        sid = await student(request)
        try:
            status, data = await site(sid, f"score200/{track}")
        except NeedsSession:
            return JSONResponse({"detail": "Please sign in again.", "code": "website_session"}, status_code=401, headers=NO_CACHE)
        if status >= 500:
            raise HTTPException(503, BUSY)
        shaped = shape_track(data if status == 200 else None)  # 404 / 405: the website has no door yet, every mock "soon"
        _seen[track] = {"status": status, "at": int(time.time()), "papers": sum(1 for m in shaped["mocks"] if m["state"] != "soon"),
                        "fresh_open": shaped["fresh_open"]}
        return JSONResponse(shaped, headers=NO_CACHE)

    @r.get("/owner/score200", response_class=HTMLResponse, include_in_schema=False)
    async def page():
        nonce = secrets.token_urlsafe(16)
        csp = (f"default-src 'none'; style-src 'unsafe-inline'; script-src 'nonce-{nonce}'; connect-src 'self'; img-src 'self'; "
               "base-uri 'none'; form-action 'none'; frame-ancestors 'none'")
        return HTMLResponse(PAGE.replace("__NONCE__", escape(nonce)), headers={**NO_STORE, "Content-Security-Policy": csp, "X-Frame-Options": "DENY",
                                                                             "Referrer-Policy": "no-referrer", "X-Content-Type-Options": "nosniff", "X-Robots-Tag": "noindex"})

    @r.get("/owner/score200/data")
    async def data(request: Request):
        s = await owner_session(db, request)
        return JSONResponse({"who": s["who"], "tracks": [inventory(t) for t in TRACKS], "seen": _seen}, headers=NO_STORE)

    @r.post("/owner/score200/check")
    async def check_paper(request: Request):
        await owner_session(db, request)  # who asks comes first: a stranger learns nothing, not even the body's rules
        try:
            body = Check.model_validate(await request.json())
        except (ValueError, ValidationError):
            raise HTTPException(422, "Check the series, the IDs (one per line) and the reference mock.")
        ids = [i for i in (x.strip().upper() for x in body.ids) if i]
        if any(not ID_RE.match(i) for i in ids):
            raise HTTPException(400, "Paste question IDs only, like WF-01-01, one per line.")
        return JSONResponse(check(body.track, ids, body.reference), headers=NO_STORE)

    return r


PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex"><title>Score 200 — JEELIVE.AI</title><style>
:root{color-scheme:dark}*{box-sizing:border-box}body{margin:0;background:#08080a;color:#f8fafc;font:15px/1.5 system-ui,sans-serif}
main{max-width:980px;margin:auto;padding:28px 20px 64px}.brand{font-size:12px;letter-spacing:2px;color:#ff6974;font-weight:800}
h1{font-size:28px;line-height:1.2;margin:10px 0 4px}h2{font-size:18px;margin:0 0 6px}h3{font-size:15px;margin:14px 0 6px}p{color:#b0b0bf;margin:6px 0}.muted{color:#8a8a9a;font-size:13px}
.card{border:1px solid #2a2a38;background:#111117;border-radius:16px;padding:18px;margin:16px 0}.bl{border-color:#5e0712}.wf{border-color:#6b2a06}
.tiles{display:grid;grid-template-columns:repeat(auto-fill,minmax(140px,1fr));gap:10px;margin:12px 0}
.tile{border:1px solid #2a2a38;background:#0c0c12;border-radius:14px;padding:12px 14px}.tile b{display:block;font-size:20px;line-height:1.2;font-variant-numeric:tabular-nums}
.tile span{color:#8a8a9a;font-size:11.5px;font-weight:700;letter-spacing:.5px;text-transform:uppercase}
.g{color:#4ade80}.a{color:#fbbf24}.r{color:#f87171}
label{display:block;font-weight:700;font-size:13px;margin:14px 0 6px}input,select,textarea{width:100%;min-height:48px;border-radius:12px;border:1px solid #3a3a4a;background:#0c0c12;color:#f8fafc;font:15px system-ui;padding:10px 14px}
textarea{min-height:150px;resize:vertical;font-family:ui-monospace,monospace}
button{min-height:44px;border-radius:999px;border:0;padding:0 18px;font:700 14px system-ui;cursor:pointer}button:disabled{opacity:.5}
.primary{background:#ff3b4f;color:#fff}.ghost{background:transparent;color:#f8fafc;border:1px solid #3a3a4a}
.row{display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin-top:12px}.err{color:#ff8b8b;font-weight:600}.ok{color:#4ade80;font-weight:600}
.bar{display:flex;flex-wrap:wrap;gap:10px 16px;align-items:center;justify-content:space-between}.bar p{margin:0}
table{width:100%;border-collapse:collapse;font-size:13.5px;font-variant-numeric:tabular-nums}th{color:#8a8a9a;font-weight:600;text-align:left;padding:6px 8px;border-bottom:1px solid #2a2a38}
td{padding:6px 8px;border-bottom:1px solid #1c1c26;vertical-align:top}.wrap{overflow-x:auto}ul{margin:8px 0;padding-left:20px}li{margin:3px 0}
@media (max-width:480px){main{padding:20px 14px 48px}h1{font-size:24px}.card{padding:14px}th,td{padding:5px 4px}}
</style></head><body><main data-testid="s200-page">
<div class="brand">JEELIVE.AI · OWNER PANEL</div>
<h1 data-testid="s200-title">Score 200 · Bloodline &amp; Wing Fire</h1>
<p>The two released banks as this server knows them (IDs, subject, format, score, figure credit, chapter and route; never a question, key or solution), the 24 reference recipes of each, and a checker for any paper the website issues.</p>
<section id="login" class="card" data-testid="s200-login" hidden>
<p>Sign in with the website owner (or admin) email and password. They are checked by jeelive.ai and not stored here.</p>
<label for="email">Email</label><input id="email" data-testid="s200-email" type="email" autocomplete="username">
<label for="password">Password</label><input id="password" data-testid="s200-password" type="password" autocomplete="current-password">
<p id="login-error" class="err" role="alert"></p><button id="login-btn" class="primary" data-testid="s200-login-submit">Sign in</button></section>
<section id="panel" hidden>
<div class="bar"><p class="muted" id="who" data-testid="s200-who"></p><div class="row" style="margin:0"><button id="refresh" class="ghost">Refresh</button><button id="logout" class="ghost">Sign out</button></div></div>
<p id="panel-error" class="err" role="alert"></p><div id="tracks"></div>
<div class="card" data-testid="s200-check"><h2>Check a paper</h2><p class="muted">Paste the paper's 75 question IDs in order (one per line, or separated by commas). A published form is recognised; any other paper is judged as a generated one: 25 per subject as 20 MCQs then 5 numericals, the band split, credited figures, chapters, one question per route, and (with a reference mock) every chapter × score cell of that recipe.</p>
<label for="c-track">Series</label><select id="c-track" data-testid="s200-check-track"><option value="bloodline">Bloodline · Push to 160</option><option value="wingfire">Wing Fire · Fly to 200</option></select>
<label for="c-ref">Reference mock (for a generated paper)</label><select id="c-ref" data-testid="s200-check-ref"></select>
<label for="c-ids">Question IDs</label><textarea id="c-ids" data-testid="s200-check-ids" placeholder="BL-01-01&#10;BL-01-02&#10;…"></textarea>
<div class="row"><button id="c-btn" class="primary" data-testid="s200-check-submit">Check</button><button id="c-fill" class="ghost" data-testid="s200-check-fill">Fill published Mock 1</button></div><div id="c-out" data-testid="s200-check-out" role="status"></div></div>
</section></main><script nonce="__NONCE__">
const $=id=>document.getElementById(id);
function el(tag,attrs,...kids){const n=document.createElement(tag);for(const[k,v]of Object.entries(attrs||{})){if(k==="text")n.textContent=v;else n.setAttribute(k,v)}kids.forEach(c=>c!=null&&n.append(c));return n}
async function call(path,opts={}){const r=await fetch("/api/owner/"+path,{credentials:"same-origin",headers:{"Content-Type":"application/json","X-Owner-Panel":"1"},...opts});const b=await r.json().catch(()=>({}));if(!r.ok){const d=b.detail;throw Object.assign(new Error(typeof d==="string"?d:"Check the series, the IDs (one per line) and the reference mock."),{status:r.status})}return b}
function show(on){$("login").hidden=on;$("panel").hidden=!on}
const tile=(label,value,cls)=>el("div",{class:"tile"},el("b",{class:cls||"",text:String(value)}),el("span",{text:label}));
let last=null;
function seenLine(s){if(!s)return"No student has opened this series since the server started.";const when=new Date(s.at*1000).toLocaleString();return s.status===200?("Website door answered "+when+": "+s.papers+" of 24 mocks have a paper"+(s.fresh_open?", generated papers open.":".")):("Website door answered "+s.status+" at "+when+(s.status===404||s.status===405?" (not built yet: students see every mock as coming soon).":"."))}
function render(b){last=b;$("who").textContent="Signed in as "+b.who;$("tracks").replaceChildren(...b.tracks.map(t=>{const ok=t.mocks.every(m=>m.valid);return el("div",{class:"card "+(t.track==="bloodline"?"bl":"wf"),"data-testid":"s200-track-"+t.track},
el("h2",{text:t.name+" · "+t.tag}),el("p",{class:"muted",text:"Source: "+t.source.workbook+" · sha256 "+t.source.sha256.slice(0,16)+"…"}),
el("p",{class:"muted","data-testid":"s200-seen-"+t.track,text:seenLine(b.seen[t.track])}),
...(t.notes||[]).map((x,i)=>el("p",{class:"a","data-testid":"s200-note-"+t.track+"-"+i,text:"Note: "+x})),
el("div",{class:"tiles"},tile("Questions",t.items,t.items===1800?"g":"r"),tile("Distinct IDs",t.distinct,t.distinct===1800?"g":"r"),tile("Released",t.released,t.released===t.items?"g":"a"),
tile("Physics · Chem · Maths",Object.values(t.subjects).join(" · ")),tile("MCQ · Numerical",t.mcq+" · "+t.numerical),tile("Figures · credited",t.figures+" · "+t.credited),
tile("Allocation chapters",t.chapters),tile("Routes",t.routes),tile("Reference mocks valid",t.mocks.filter(m=>m.valid).length+" / 24",ok?"g":"r")),
el("h3",{text:"Bands"}),el("p",{class:"muted",text:t.bands.map(x=>x.band+": "+x.count).join(" · ")+"   |   bins "+t.bins.map(x=>x.bin+": "+x.count).join(" · ")}),
el("h3",{text:"The 24 reference recipes"}),el("div",{class:"wrap"},el("table",{},el("thead",{},el("tr",{},...["Mock","Phase","Bands","Credited P/C/M","Chapters P/C/M","Author min","Rules"].map(h=>el("th",{text:h})))),
el("tbody",{},...t.mocks.map(m=>el("tr",{},el("td",{text:String(m.n)}),el("td",{text:m.phase}),el("td",{text:m.bands.join("/")}),el("td",{text:m.credited.join("/")}),el("td",{text:m.families.join("/")}),el("td",{text:String(m.estimate_min)}),el("td",{class:m.valid?"ok":"err",text:m.valid?"Kept":m.problems.join(" ")})))))))}));
const keep=$("c-ref").value;$("c-ref").replaceChildren(el("option",{value:"",text:"None"}),...Array.from({length:24},(_,i)=>el("option",{value:String(i+1),text:"Mock "+(i+1)})));$("c-ref").value=keep}
async function load(){$("panel-error").textContent="";try{render(await call("score200/data",{method:"GET",headers:{}}));show(true)}catch(x){if(x.status===401)show(false);else{show(true);$("panel-error").textContent=x.message}}}
$("c-fill").addEventListener("click",()=>{const p=$("c-track").value==="bloodline"?"BL-01-":"WF-01-";$("c-ids").value=Array.from({length:75},(_,i)=>p+String(i+1).padStart(2,"0")).join("\\n")});
$("c-btn").addEventListener("click",async()=>{const out=$("c-out");out.className="muted";out.textContent="Checking…";try{const ids=$("c-ids").value.split(/[\\s,;]+/).filter(Boolean);const ref=$("c-ref").value;
const r=await call("score200/check",{method:"POST",body:JSON.stringify({track:$("c-track").value,ids,reference:ref?Number(ref):null})});out.className="";
out.replaceChildren(el("p",{class:r.valid?"ok":"err","data-testid":"s200-check-verdict",text:(r.valid?"Valid ":"Not valid · ")+(r.mode==="published"?"published Mock "+r.published_mock:"generated paper"+(r.reference?" against Mock "+r.reference:""))}),
r.problems.length?el("ul",{},...r.problems.map(x=>el("li",{class:"err",text:x}))):null,r.notes.length?el("ul",{},...r.notes.map(x=>el("li",{class:"muted",text:x}))):null,
el("p",{class:"muted",text:"Bands "+r.counts.bands.join("/")+" · credited "+Object.values(r.counts.credited).join("/")+" · chapters "+Object.values(r.counts.families).join("/")+" · author estimate "+r.counts.minutes+" min"}),
r.cells.length?el("div",{class:"wrap"},el("table",{},el("thead",{},el("tr",{},...["Subject","Chapter","Score bin","Recipe","Paper"].map(h=>el("th",{text:h})))),el("tbody",{},...r.cells.map(c=>el("tr",{},el("td",{text:c.subject}),el("td",{text:c.chapter}),el("td",{text:c.bin}),el("td",{text:String(c.want)}),el("td",{text:String(c.got)})))))):null)}catch(x){out.className="err";out.textContent=x.message}});
$("refresh").addEventListener("click",load);$("logout").addEventListener("click",async()=>{await call("logout",{method:"POST",body:"{}"}).catch(()=>{});show(false)});
async function login(){const b=$("login-btn");b.disabled=true;$("login-error").textContent="";try{await call("session",{method:"POST",body:JSON.stringify({email:$("email").value,password:$("password").value})});$("password").value="";await load()}catch(x){$("login-error").textContent=x.message}finally{b.disabled=false}}
$("login-btn").addEventListener("click",login);$("password").addEventListener("keydown",e=>{if(e.key==="Enter")login()});load();
</script></body></html>"""
