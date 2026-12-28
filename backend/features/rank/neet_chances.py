"""Phase 131 (REQ-13101..13116): "Meri chances" - one list of MCC AIQ rows + the chosen state's rows (official first, andaza beside,
never in the same cell), each with its rounds R1 -> final, the state's Sources and Domicile cards. Bands are computed on the phone from
the student's own ranks, only between the same rank type (one rule, REQ-13104). Behind the P131 flag (release_p131.json; preview
window /tmp/wit_p131_preview_on, never honoured in production)."""
import json
from functools import lru_cache
from pathlib import Path

from fastapi import APIRouter, HTTPException, Request

from features.rank import neet_catalog as cat
from features.rank import neet_state as ns
from features.rank import neet_state_engine as eng

router = APIRouter(prefix="/rank/neet/chances", tags=["neet-chances"])
MCC = Path(__file__).resolve().parents[2] / "data" / "colleges" / "neet" / "mcc_2025.json"
AIQ_QUOTAS = ("All India", "Open Seat Quota", "Deemed/Paid Seats Quota")  # open to every NEET candidate (ESI / NRI / minority / DU / IP need a status)
RULE = {"official": "Safe: aapka rank closing se 10 % behtar · Possible: ±10 % · Reach: 10–30 % peeche",
        "andaza": "Andaza range: Safe = low se behtar · Possible = low–high ke beech · Reach = high se 30 % tak peeche (label: andaza)",
        "note": "Sirf ek hi rank type ke beech: AIR se AIR, KEAM rank se KEAM, TN merit rank se TN merit. Koi conversion nahi."}


def on() -> bool:
    p = ns.DIR / "release_p131.json"
    if p.exists() and json.loads(p.read_text()).get("on") is True:
        return True
    from features.colleges.mode import production
    return not production() and Path("/tmp/wit_p131_preview_on").exists()


@lru_cache(maxsize=1)
def _mcc() -> dict:
    d = json.loads(MCC.read_text())
    d["_inst"] = {i["id"]: i for i in d["institutes"]}
    d["_page"] = {v: k for k, v in d["colleges"].items()}
    return d


def _city(name: str) -> str | None:
    t = name.rsplit(",", 1)[-1].strip(" .") if "," in name else ""
    return t if t and len(t) < 30 and not any(ch.isdigit() for ch in t) else None


def _mcc_items(course: str, category: str) -> list:
    d = _mcc()
    keys = [r["key"] for r in d["rounds"]]
    labels = {r["key"]: r["label"] for r in d["rounds"]}
    cells = {}
    for r in d["rows"]:
        if r[1] == course and r[3] == category and r[2] in AIQ_QUOTAS:
            cells.setdefault((r[0], r[2]), {})[r[4]] = r[5]
    out = []
    for (iid, q), rv in cells.items():
        fin = max(rv, key=keys.index)
        name = d["_inst"].get(iid, {}).get("name", iid)
        out.append({"tag": "AIQ", "kind": "official", "name": name, "page": d["_page"].get(iid), "city": _city(name),
                    "type": "Private (deemed)" if q.startswith("Deemed") else "Govt", "course": course, "quota": q, "cat": category, "rt": "AIR",
                    "close": rv[fin], "final": labels[fin], "rounds": [[k, labels[k], rv.get(k)] for k in keys],
                    "source": next(x["source"] for x in d["rounds"] if x["key"] == fin)})
    return out


def _state_items(state: str, course: str, cats: list[str]) -> list:
    d = ns.state_data(state)
    if not d:
        return []
    keys = [r["key"] for r in d["rounds"]]
    labels = {r["key"]: r["label"] for r in d["rounds"]}
    src = {r["key"]: r.get("source") or d["source"]["url"] for r in d["rounds"]}
    groups = {q: g["key"] for g in d.get("quota_groups", []) for q in g.get("quotas", [])}
    pages = {k.split("|", 1)[1]: v for k, v in cat.catalog()["colleges"].items() if k.startswith(state + "|")}
    rt0 = eng.RANK_TYPE.get(state, "AIR")
    cells = {}
    for r in d["rows"]:
        if r[1] == course and (not cats or r[3] in cats):
            cells.setdefault((r[0], r[2], r[3]), {})[r[4]] = r[5]
    out = []
    for (code, q, c), rv in cells.items():
        fin = max(rv, key=keys.index)
        pg = pages.get(code, {})
        g = groups.get(q)
        out.append({"tag": "State", "kind": "official", "name": d["colleges"].get(code, {}).get("official", code), "page": pg.get("page"), "city": pg.get("city"),
                    "type": pg.get("type"), "course": course, "quota": q, "cat": c, "rt": eng.GROUP_RANK_TYPE.get(g, rt0) if g else rt0,
                    "close": rv[fin], "final": labels[fin], "rounds": [[k, labels[k], rv.get(k)] for k in keys], "source": src[fin]})
    return out


def _andaza_items(state: str, course: str, cats: list[str]) -> list:
    out = []
    for c in ns._andaza(state):
        if c["course"] != course or (cats and not set(cats) & set(c["cats"])):
            continue
        out.append({"tag": "State", "kind": "andaza", "name": c["college"], "page": None, "city": c["college"].rsplit(", ", 1)[-1] if ", " in c["college"] else None,
                    "type": None, "course": course, "quota": c["quota"], "cat": " / ".join(c["cats"]), "rt": c["rank_type"], "low": c["low"], "high": c["high"],
                    "single": bool(c.get("single")), "final": c["round"], "chip": c["chip"], "tap": c["tap"], "tier": c["tier"], "sites": c["sites"],
                    **({"air_low": c["air_low"], "air_high": c["air_high"], "air_label": c["air_label"]} if c.get("air_low") else {})})
    return out


def _cards(state: str) -> dict:
    s = ns._state(state)
    d = ns.state_data(state) if s and s["on"] else None
    docs = [{"title": r.get("title") or f"{s['body']} · {r['label']}", "url": r.get("source") or d["source"]["url"], "dated": r.get("dated", ""), "body": s["body"]}
            for r in d["rounds"]] if d else []
    sites = sorted({x for c in ns._andaza(state) for x in c["sites"]})
    dom = (d or {}).get("domicile") or {}
    return {"sources": {"official": docs, "andaza_sites": sites, "link": s["link"] if s else None},
            "domicile": {"text": dom.get("text") or "", "source": dom.get("source") or (s["link"] if s else None), "note": dom.get("note") or ""}}


@router.get("")
async def chances(request: Request, state: str, course: str = "MBBS", category: str = "Open"):
    """category = the student's profile category (Open / OBC / SC / ST / EWS, +"-PwD"). MCC uses it as printed; the state uses its reviewed
    table (no equivalent -> every printed category, each row labelled)."""
    if not on():
        raise HTTPException(404, "not available")
    if course not in ("MBBS", "BDS"):
        raise HTTPException(400, "course must be MBBS or BDS")
    s = ns._state(state)
    if not s:
        raise HTTPException(404, "unknown state")
    cats = eng.PROFILE.get(state, {}).get(category, [])
    items = _mcc_items(course, category) + _state_items(state, course, cats) + _andaza_items(state, course, cats)
    kind = "official" if ns.state_data(state) and s["on"] else "andaza" if ns._andaza(state) else "none"
    out = {"status": "ok", "state": state, "name": s["name"], "body": s["body"], "link": s["link"], "course": course, "category": category,
           "state_categories": cats, "source_kind": kind, "rank_type": eng.RANK_TYPE.get(state, "AIR"), "rank_ask": eng.RANK_ASK.get(eng.RANK_TYPE.get(state, "AIR")),
           "rule": RULE, "items": items, "empty_note": eng.NO_DATA if kind == "none" else "Not published", **_cards(state)}
    return ns._etag(request, out)
