"""Phase 130 REQ-13015..13019: names-only medical college pages for every college in the served state rows (catalog_p130.json,
built by phase130/catalog130.py: state-file link, exact name table, reviewed fuzzy matches; never an automatic merge).
Behind its own flag (release_p130c.json; preview window /tmp/wit_p130c_preview_on)."""
import json
from functools import lru_cache
from pathlib import Path

DIR = Path(__file__).resolve().parents[2] / "data" / "rank" / "neet_state"


def on() -> bool:
    p = DIR / "release_p130c.json"
    if p.exists() and json.loads(p.read_text()).get("on") is True:
        return True
    from features.colleges.mode import production
    return not production() and Path("/tmp/wit_p130c_preview_on").exists()


@lru_cache(maxsize=1)
def catalog() -> dict:
    return json.loads((DIR / "catalog_p130.json").read_text())


def pages_for(state: str) -> dict:
    """code -> page id for one state's served colleges (existing page or names-only 'sq-...')."""
    return {k.split("|", 1)[1]: v["page"] for k, v in catalog()["colleges"].items() if k.startswith(state + "|")} if on() else {}


def codes_for(page_id: str) -> list[tuple[str, str]]:
    """(state, code) pairs whose page is this id (an existing page may gain rows here only through the reviewed table)."""
    return [tuple(k.split("|", 1)) for k, v in catalog()["colleges"].items() if v["page"] == page_id] if on() else []


def page(page_id: str) -> dict | None:
    hit = [v for v in catalog()["colleges"].values() if v["page"] == page_id and v["kind"] == "names_only"] if on() else []
    if not hit:
        return None
    v = hit[0]
    return {"id": page_id, "name": v["name"], "state": v["state"], "city": v["city"], "type": v["type"], "type_from": v["type_from"],
            "mcc_name": v["mcc_name"], "kind": "names_only", "logo": None, "photo": None}
