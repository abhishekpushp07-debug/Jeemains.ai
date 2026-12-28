"""Phase 111/112 (REQ-11101..11109, 11201..11209): NEET state quota (85 %) from official 2025 counselling files only.

Data: data/rank/neet_state/index.json (+ index_p126.json behind the P126 flag: 12 plan states: body, official link, release flag + reason) and one compact
<code>.json.gz per state that has passed its validation and 20/20 spot-check. A state that is OFF, or a round / category that
isn't in the official file, answers "not_published" with the official link - never an estimate (REQ-11106).
Rank wording is copied from the source ("AIR" or "State merit rank") and never converted (REQ-11205).
"""
import gzip
import json
from functools import lru_cache
from pathlib import Path

from fastapi import APIRouter, Query, Request
from fastapi.responses import JSONResponse, Response

from features.rank import neet_catalog as cat
from features.rank import neet_state_engine as eng

DIR = Path(__file__).resolve().parents[2] / "data" / "rank" / "neet_state"
router = APIRouter(prefix="/rank/neet/state", tags=["rank"])


def p126_on() -> bool:
    """P126 release flag (root): Kerala ON + Gujarat / West Bengal entries + Bihar's new rounds stay OFF until the flip."""
    p = DIR / "release_p126.json"
    return p.exists() and json.loads(p.read_text()).get("on") is True


def p127_on() -> bool:
    """P127 release flag (root): Maharashtra's later rounds + West Bengal ON stay OFF until the full-row check + independent test."""
    p = DIR / "release_p127.json"
    if p.exists() and json.loads(p.read_text()).get("on") is True:
        return True
    # preview-only test window for the independent test before the flip: a /tmp marker outside the repo (Deploy never ships it)
    # and never honoured in production
    from features.colleges.mode import production
    return not production() and Path("/tmp/wit_p127_preview_on").exists()


def p128_on() -> bool:
    """P128 release flag: Tamil Nadu ON (TN.json.gz) + Karnataka's exact reason (index_p128.json). Preview-only test window as P127."""
    p = DIR / "release_p128.json"
    if p.exists() and json.loads(p.read_text()).get("on") is True:
        return True
    from features.colleges.mode import production
    return not production() and Path("/tmp/wit_p128_preview_on").exists()


def p129_on() -> bool:
    """P129 release flag: Madhya Pradesh ON (MP.json.gz) + RJ / UP / PB reasons (index_p129.json). Preview-only test window as P127."""
    p = DIR / "release_p129.json"
    if p.exists() and json.loads(p.read_text()).get("on") is True:
        return True
    from features.colleges.mode import production
    return not production() and Path("/tmp/wit_p129_preview_on").exists()


def p130_on() -> bool:
    """P130 release flag: Delhi ON (DL_p130.json.gz, index_p130.json). Preview-only test window as P127."""
    p = DIR / "release_p130.json"
    if p.exists() and json.loads(p.read_text()).get("on") is True:
        return True
    from features.colleges.mode import production
    return not production() and Path("/tmp/wit_p130_preview_on").exists()


@lru_cache(maxsize=1)
def index() -> dict:  # the flag is read at start-up (a restart applies a flip)
    ix = json.loads((DIR / "index.json").read_text())
    if p126_on():
        have = {s["code"] for s in ix["states"]}
        ix["states"] += [s for s in json.loads((DIR / "index_p126.json").read_text()) if s["code"] not in have]
    if p127_on():  # P127: replaces a state's entry (West Bengal ON, Gujarat's reason)
        over = {s["code"]: s for s in json.loads((DIR / "index_p127.json").read_text())}
        ix["states"] = [over.get(s["code"], s) for s in ix["states"]]
    if p128_on():  # P128: Tamil Nadu ON, Karnataka's reason
        over = {s["code"]: s for s in json.loads((DIR / "index_p128.json").read_text())}
        ix["states"] = [over.get(s["code"], s) for s in ix["states"]]
    if p129_on():  # P129: Madhya Pradesh ON; Rajasthan / Uttar Pradesh / Punjab reasons
        over = {s["code"]: s for s in json.loads((DIR / "index_p129.json").read_text())}
        ix["states"] = [over.get(s["code"], s) for s in ix["states"]]
    if p130_on():  # P130: Delhi ON (MCC DU / IP University / CW quotas)
        over = {s["code"]: s for s in json.loads((DIR / "index_p130.json").read_text())}
        ix["states"] = [over.get(s["code"], s) for s in ix["states"]]
    return ix


@lru_cache(maxsize=16)
def state_data(code: str) -> dict | None:
    p = DIR / f"{code}.json.gz"
    if code == "BR" and p126_on():  # Bihar every round (P126)
        p = DIR / "BR_p126.json.gz"
    if code == "MH" and p127_on():  # Maharashtra every proven round (P127)
        p = DIR / "MH_p127.json.gz"
    if code in ("DL", "RJ"):  # P130 / P130b: Delhi + Rajasthan only from their full-row-checked files, only when the flag is ON
        p = DIR / ("DL_p130.json.gz" if code == "DL" else "RJ_p130b.json.gz")
        if not p130_on():
            return None
    if not p.exists():
        return None
    d = json.loads(gzip.open(p, "rt", encoding="utf-8").read())
    hide = set(_hidden().get(code, []))  # root (iteration 132): a round withdrawn until its full-row re-check is 0 mismatches
    if hide:
        d["rounds"] = [r for r in d["rounds"] if r["key"] not in hide]
        d["rows"] = [r for r in d["rows"] if r[4] not in hide]
        if d.get("final_round") in hide:
            d["final_round"] = d["rounds"][-1]["key"]
        used = {r[3] for r in d["rows"]}
        d["categories"] = [c for c in d["categories"] if c in used]
    return d


def _hidden() -> dict:
    p = DIR / "release_p126.json"
    return json.loads(p.read_text()).get("hidden_rounds", {}) if p.exists() else {}


def _state(code: str) -> dict | None:
    return next((s for s in index()["states"] if s["code"] == code), None)


def _not_published(s: dict | None, why: str) -> dict:
    return {"status": "not_published", "state": s and s["code"], "name": s and s["name"], "body": s and s["body"],
            "link": s["link"] if s else index()["other_link"], "note": why}


@router.get("/meta")
async def meta(request: Request = None):
    """The picker: 9 states + Other, each with its body, official link and whether its data is ON."""
    ix = index()
    out = {"year": ix["year"], "label": ix["label"], "other_link": ix["other_link"],
           "states": [{k: s[k] for k in ("code", "name", "body", "link", "on")} | ({"reason": s["reason"]} if not s["on"] else {}) for s in ix["states"]]}
    if p130_on():  # P130 (REQ-13012): one engine contract - rank type, rounds R1 -> final, quotas, the profile -> state category table, andaza
        for m in out["states"]:
            d = state_data(m["code"]) if m["on"] else None
            m.update(rank_type=eng.RANK_TYPE.get(m["code"], "AIR"), category_map=eng.PROFILE.get(m["code"], {}),
                     andaza=bool(_andaza(m["code"])), source_kind="official" if d else "andaza" if _andaza(m["code"]) else "none")
            if d:
                fin = d.get("final_round") or d["rounds"][-1]["key"]
                m.update(rounds=[{"key": r["key"], "label": r["label"], "final": r["key"] == fin} for r in d["rounds"]], quotas=d["quotas"],
                         courses=sorted({r[1] for r in d["rows"]}))
            if not m["on"] and not m["andaza"]:
                m["reason"] = eng.NO_DATA
        from features.rank import neet_chances
        if neet_chances.on():
            out["ux131"] = True  # P131: the "Meri chances" screen is live
    return _etag(request, out)


def _official_file(code: str) -> str | None:
    if not (s := _state(code)) or not s["on"] or not state_data(code):
        return None
    return {"BR": "BR_p126.json.gz" if p126_on() else "BR.json.gz", "MH": "MH_p127.json.gz" if p127_on() else "MH.json.gz", "DL": "DL_p130.json.gz",
            "RJ": "RJ_p130b.json.gz"}.get(code, f"{code}.json.gz")


def _andaza(code: str) -> tuple:
    return eng.cells(code, _official_file(code)) if p130_on() else ()


def _etag(request: Request | None, payload: dict):
    """P130 (REQ-13014): ETag + 304 for a repeat call (only while the P130 flag is ON; the old answer is byte-for-byte as before)."""
    if not p130_on() or request is None:
        return payload
    import hashlib
    body = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode()
    tag = '"' + hashlib.sha256(body).hexdigest()[:32] + '"'
    if request.headers.get("if-none-match") == tag:
        return Response(status_code=304, headers={"ETag": tag})
    return Response(content=body, media_type="application/json", headers={"ETag": tag, "Cache-Control": "no-cache"})


@router.get("/marks")
async def marks(request: Request):
    """P130 / 130b (REQ-13011 / 13061): NEET 2025 marks -> AIR. Official printed points first; the doc's ranges (andaza) only between them."""
    return _etag(request, eng.marks_table())


@router.get("")
async def state_quota(state: str = Query(...), course: str = "MBBS", quota: str | None = None, category: str | None = None, round: str | None = None,
                      request: Request = None):
    out = _state_quota(state, course, quota, category, round)
    if p130_on() and out.get("status") == "ok":  # P130 engine (additive): rank type, profile -> state categories, andaza cells beside (never in) official cells
        rt = eng.RANK_TYPE.get(state, "AIR")
        out.update(rank_type=rt, category_map=eng.PROFILE.get(state, {}), source_kind="official", **({"rank_ask": eng.RANK_ASK[rt]} if rt in eng.RANK_ASK else {}))
        if out.get("quota_groups"):
            out["quota_groups"] = [{**g, "rank_type": eng.GROUP_RANK_TYPE.get(g["key"], rt)} for g in out["quota_groups"]]
        if (d := state_data(state)) and d.get("view_label"):
            out["label"] = d["view_label"]
        az = [c for c in _andaza(state) if c["course"] == course and (not category or category in c["cats"])]
        if az:
            out["andaza"] = az
    if out.get("status") == "ok" and (pg := cat.pages_for(state)):  # P130 catalog (REQ-13016): every served row opens its college page
        out["pages"] = {r[0]: pg[r[0]] for r in out["rows"] if r[0] in pg}
    return _etag(request, out)


def _state_quota(state: str, course: str, quota: str | None, category: str | None, round: str | None) -> dict:
    s = _state(state)
    if not s:
        return _not_published(None, "Is state ka State quota data hum nahi dikhate. Official counselling site dekho.")
    d = state_data(state) if s["on"] else None
    if not d and p130_on() and (az := _andaza(state)):  # P130b REQ-13053: no official file -> the owner's andaza ranges, always labelled
        order = ["UR", "OBC", "SE", "EWS", "SC", "ST"]
        cats = sorted({c["category"] for c in az if c["course"] == course}, key=lambda x: (order.index(x) if x in order else 99, x))
        rows = [c for c in az if c["course"] == course and (not category or c["category"] == category)]
        return {"status": "andaza", "state": s["code"], "name": s["name"], "body": s["body"], "link": s["link"], "year": 2025,
                "label": f"State quota 85 % · {s['body']} · 2025 · andaza", "rank_type": eng.RANK_TYPE.get(state, "AIR"), "category_map": eng.PROFILE.get(state, {}),
                "source_kind": "andaza", "categories": cats, "andaza": rows, "chip": eng.CHIP,
                "note": f"{s['name']} ki official 2025 file abhi hamare paas nahi hai. Neeche owner ki research ki ranges hain (official nahi)."}
    if not d:
        return _not_published(s, (eng.NO_DATA if p130_on() else None) or s.get("reason") or "Official 2025 data abhi verified nahi hai.")
    rounds = [r["key"] for r in d["rounds"]]
    if round and round not in rounds:
        return _not_published(s, f"{round} ka data official file me published nahi hai.")
    if p127_on():  # P127: only the rounds that have this course (MH's BDS-only special strays never show for MBBS)
        has = {r[4] for r in d["rows"] if r[1] == course}
        d = {**d, "rounds": [r for r in d["rounds"] if r["key"] in has] or d["rounds"]}
        if d.get("final_round") and d["final_round"] not in has and has:
            d["final_round"] = [r["key"] for r in d["rounds"]][-1]
        rounds = [r["key"] for r in d["rounds"]]
        if round and round not in rounds:
            return _not_published(s, f"{round} ka data official file me published nahi hai.")
    rows = [r for r in d["rows"] if r[1] == course and (not quota or r[2] == quota) and (not category or r[3] == category) and (not round or r[4] == round)]
    if p127_on() and not category and not round and d.get("final_round") and len(rows) > 3000:  # REQ-12714: only MH's every-round answer
        rows = [r for r in rows if r[4] == d["final_round"]]  # (79 KB gz) is trimmed to the latest round; every other state answers as before
    if category and not rows and (not p127_on() or category not in d["categories"]):  # P127: unknown -> not_published; known but empty -> ok []
        return _not_published(s, f"'{category}' ke liye official file me koi allotment nahi hai.")
    if p127_on():  # iteration 111: only this course's seat types; an empty seat type answers ok + no rows (the strips stay, "Not published" per round)
        cs = {r[3] for r in d["rows"] if r[1] == course}
        d = {**d, "categories": [c for c in d["categories"] if c in cs]}
    used = {r[0] for r in rows}
    return {"status": "ok", "state": s["code"], "name": s["name"], "body": s["body"], "year": d["year"], "label": f"State quota 85 % · {s['body']} · {d['year']}",
            "rank_label": d["rank_label"], "rule": d["rule"], "rounds": d["rounds"], "source": d["source"], "domicile": d["domicile"],
            **({k: d[k] for k in ("final_round", "legend", "lookup", "close_label", "quota_groups", "info") if d.get(k)} if d.get("final_round") else {}),  # P126 (additive; a P111 one-round state like MH answers byte-for-byte as before)
            "quotas": d["quotas"], "categories": d["categories"], "cols": ["college", "course", "quota", "category", "round", "close", "open", "allotted"],
            "rows": rows, "colleges": {k: v for k, v in d["colleges"].items() if k in used},
            **({"printed_ranks": pr} if (pr := _printed(d, rows)) else {})}  # P128: a tie rank as printed (701A)


def _printed(d: dict, rows: list) -> dict:
    if not d.get("printed_ranks"):
        return {}
    keys = {"|".join(map(str, r[:5])) for r in rows}
    return {k: v for k, v in d["printed_ranks"].items() if k in keys}


@lru_cache(maxsize=4)
def lookup_data(code: str) -> dict | None:
    p = DIR / f"{code}_lookup.json.gz"
    return json.loads(gzip.open(p, "rt", encoding="utf-8").read()) if p.exists() else None


@router.get("/lookup")
async def lookup(state: str = Query(...), air: int = Query(..., ge=1, le=3_000_000)):
    """P126 (REQ-12606/12607): an EXACT official lookup, never a formula - the state rank printed on the official rank list row
    nearest at or below this NEET AIR (the list prints both numbers on every row). Only states whose list prints both have one."""
    s = _state(state)
    lk = lookup_data(state) if s and s["on"] else None
    if not lk:
        return _not_published(s, "Is state ki official rank list me AIR ke saath state rank nahi chhapa hai: apna state rank daalo.")
    import bisect
    i = bisect.bisect_right(lk["air"], air) - 1  # the printed row at or below this AIR
    if i < 0:  # better than every printed row: no row at or below it -> ask for the KEAM rank (iteration 107)
        return _not_published(s, "Official list me is AIR se upar koi row nahi: apna state rank daalo.")
    a, k = lk["air"][i], lk["state_rank"][i]
    return {"status": "ok", "state": state, "air": air, "row_air": a, "rank": k, "to": lk["to"], "source": lk["source"],
            "line": (f"Official Kerala list: AIR {a:,} → {lk['to'].split(' (')[0]} {k:,}" if p130_on() else f"Official KEAM list: AIR {a:,} → {lk['to'].split(' (')[0]} {k:,}")
            if state == "KL" else f"Official list: AIR {a:,} → {k:,}"}


@router.get("/catalog")
async def catalog_summary():
    """P130 REQ-13015..13019: coverage of the names-only medical college pages (every served state-row college has a page)."""
    if not cat.on():
        return {"status": "off"}
    c = cat.catalog()
    return {"status": "ok", "coverage": c["coverage"], "joins": c["stats"]}


@router.get("/catalog/{page_id}")
async def catalog_page(page_id: str):
    """P130 REQ-13015 / 13017: one names-only page - official name as printed, state, city / govt-private where printed, no logo or
    photo - and its state quota rows by round, quota and category with each round's own source line."""
    from fastapi import HTTPException
    pg = cat.page(page_id)
    if not pg:
        raise HTTPException(404, "not a names-only college page")
    return {**pg, **(await for_college(page_id))}


@router.get("/college/{college_id}")
async def for_college(college_id: str):
    """REQ-11204/11207: every ON state's rows for one of our medical colleges (college page + Compare)."""
    out = []
    for s in index()["states"]:
        d = state_data(s["code"]) if s["on"] else None
        if not d:
            continue
        keys = {k for k, v in d["colleges"].items() if v.get("id") == college_id} | {c for st, c in cat.codes_for(college_id) if st == s["code"]}  # P130 catalog
        rows = [r for r in d["rows"] if r[0] in keys]
        if rows:
            out.append({"state": s["code"], "name": s["name"], "label": f"State quota 85 % · {s['body']} · {d['year']}", "rank_label": d["rank_label"],
                        **({"final_round": d["final_round"]} if d.get("final_round") else {}),
                        "official_name": d["colleges"][next(iter(keys))]["official"], "rows": rows, "rounds": d["rounds"], "source": d["source"]})
    return {"college_id": college_id, "states": out}
