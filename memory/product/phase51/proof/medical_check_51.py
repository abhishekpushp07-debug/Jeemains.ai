"""Phase 50 checks (Q-488, Q-491, Q-494). cd /app/backend && nice python3 /app/memory/product/phase50/proof/medical_check_50.py
Q-488  every presented medical tab (all live medical colleges): a headline, 1-3 big numbers, one visual; no raw source
       label ("[", "]", "Program(s)"); every sentence matches a template of data/colleges/templates/medical_copy.json
       (so no AI / hand text); every section that has tabs is presented. Photo tabs: the photo is the visual, its
       caption the headline (no big number by design).
Q-491  every closing-rank link on a medical page (Admission chips, "See all", hero chip, Your chance's quotas) opens
       /api/rank/neet/cutoff with that institute, quota and category, and the round's number there equals the page's.
Q-494  engineering: the HTTP answer (full + cover + each section) equals the stored document before Phase 50's
       presenter (college_doc), and present() hands every engineering document back untouched."""
import asyncio
import json
import os
import re
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, "/app/backend")
from dotenv import load_dotenv  # noqa: E402

load_dotenv("/app/backend/.env")
from motor.motor_asyncio import AsyncIOMotorClient  # noqa: E402

from features.colleges import medical_present as MP  # noqa: E402
from features.colleges import router as R  # noqa: E402
from features.rank import neet  # noqa: E402

API = "http://localhost:8001/api"
OUT = Path("/app/memory/product/phase50/proof/medical_check_50.json")


def get(path):
    return json.load(urllib.request.urlopen(API + path))


TEMPLATES = [re.compile("^" + re.sub(r"\\\{\w+\\\}", r".+?", re.escape(t)) + "$") for t in neet.copy()["sentences"].values()]
RAW = re.compile(neet.copy()["labels"]["raw_label"])
TPL = neet.copy()


def from_template(s: str) -> bool:
    return any(t.match(s) for t in TEMPLATES)


def strings(x):
    if isinstance(x, str):
        yield x
    elif isinstance(x, dict):
        for k, v in x.items():
            if k not in ("link", "see_all", "sources", "url", "source"):
                yield from strings(v)
    elif isinstance(x, list):
        for v in x:
            yield from strings(v)


meds = [r["id"] for r in get("/colleges/index?stream=medical")["colleges"] if r.get("has_content") and not r["id"].startswith("test-")]
q488 = {"colleges": len(meds), "tabs": 0, "photo_tabs": 0, "missing_headline": [], "missing_big": [], "missing_visual": [], "raw_labels": [], "not_template": [],
        "sections_not_presented": [], "sections_dropped_placeholder": []}
q491 = {"links": 0, "mismatch": [], "colleges_with_links": 0}
cut_cache: dict = {}


def cut(iid):
    if iid not in cut_cache:
        cut_cache[iid] = get(f"/rank/neet/cutoff?id={iid}")
    return cut_cache[iid]


def check_link(cid, link, shown, where):
    q491["links"] += 1
    t = cut(link["id"])
    q = next((x for x in t["quotas"] if x["quota"] == link["quota"]), None)
    row = next((r for r in (q or {}).get("rows", []) if r["category"] == link["category"]), None)
    rnd = link.get("round") or next((k for k in ["R1", "R2", "R3", "STRAY", "SPECIAL"] if row and k in row["cells"]), None)
    got = row["cells"][rnd]["close"] if row and rnd in row["cells"] else None
    if shown is not None and got != shown:
        q491["mismatch"].append({"college": cid, "where": where, "link": link, "page": shown, "rank": got})
    if row is None:
        q491["mismatch"].append({"college": cid, "where": where, "link": link, "page": shown, "rank": "row not found"})


async def stored_sections():
    db = AsyncIOMotorClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
    return {cid: [s["key"] for s in (await R.college_doc(db, cid))["stories"] if s.get("status") == "published"] for cid in meds}


stored = asyncio.run(stored_sections())
for cid in meds:
    doc = get(f"/colleges/{cid}")
    linked = False
    shown = {s["key"] for s in doc["stories"]}
    q488["sections_dropped_placeholder"] += [f"{cid}/{k}" for k in stored.get(cid, []) if k not in shown]
    for s in doc["stories"]:
        d = s.get("data") or {}
        if s.get("status") != "published" or d.get("format") != "college.v3":
            continue
        if "lead" not in d:
            q488["sections_not_presented"].append(f"{cid}/{s['key']}")
            continue
        if not d["lead"]:
            q488["sections_not_presented"].append(f"{cid}/{s['key']} (empty lead shown)")
        for i, t in enumerate(d["lead"]):
            tag = f"{cid}/{s['key']}/{i}"
            q488["tabs"] += 1
            if t["kind"] == "photo":
                q488["photo_tabs"] += 1
                if not (t.get("caption") or "").strip():
                    q488["missing_headline"].append(tag)
                if (t.get("pic") or {}).get("generated"):  # Phase 51 (Q-500): a representative image: badged, never in Campus
                    q488.setdefault("representative_tabs", 0)
                    q488["representative_tabs"] += 1
                    if s["key"] == "campus" or "representative" not in (t.get("caption") or ""):
                        q488["not_template"].append(tag + " (representative misused)")
                continue
            if t["kind"] == "points":  # Phase 51 (REQ-1185): a fixed card, word for word from the template file
                cards = {c["title"]: c["points"] for c in TPL["cards"].values()}
                q488.setdefault("fixed_cards", 0)
                q488["fixed_cards"] += 1
                if cards.get(t.get("title")) != t.get("points"):
                    q488["not_template"].append(tag + " (card not from the template)")
                continue
            if not t.get("headline"):
                q488["missing_headline"].append(tag)
            if not (1 <= len(t.get("big") or []) <= 3):
                q488["missing_big"].append(tag)
            if not (t.get("visual") or {}).get("kind"):
                q488["missing_visual"].append(tag)
            for x in strings({k: t.get(k) for k in ("headline", "lines", "big", "visual", "title")}):
                if RAW.search(x):
                    q488["raw_labels"].append({"tab": tag, "text": x})
            for x in [t.get("headline")] + list(t.get("lines") or []):
                if x and not from_template(x):
                    q488["not_template"].append({"tab": tag, "text": x})
            for c in (t.get("visual") or {}).get("items", []):
                if c.get("link"):
                    linked = True
                    check_link(cid, c["link"], c["link"].get("close"), f"{tag} chip {c['label']}")
                    if c.get("value") and int(c["value"].replace(",", "")) != c["link"]["close"]:
                        q491["mismatch"].append({"college": cid, "where": f"{tag} chip text", "page": c["value"], "rank": c["link"]["close"]})
            if t.get("see_all"):
                check_link(cid, t["see_all"], None, f"{tag} see all")
    for c in doc.get("medical", {}).get("hero", {}).get("chips", []):
        if c.get("link"):
            n = int(re.search(r"AIR ([\d,]+)", c["label"]).group(1).replace(",", ""))
            check_link(cid, {**c["link"], "round": c["label"].split("· ")[-1]}, n, "hero chip")
    q491["colleges_with_links"] += linked


async def engineering():
    db = AsyncIOMotorClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
    ids = [r["id"] for r in get("/colleges/index?stream=engineering")["colleges"] if r.get("has_content")]
    diff, untouched, sections = [], 0, 0
    for cid in ids:
        doc = await R.college_doc(db, cid)
        untouched += MP.present(doc) is doc
        want = json.loads(json.dumps(doc, default=str))
        if get(f"/colleges/{cid}") != want:
            diff.append(f"{cid} full")
        if get(f"/colleges/{cid}?cover=1") != json.loads(json.dumps(R.cover(doc), default=str)):
            diff.append(f"{cid} cover")
        for s in doc["stories"]:
            sections += 1
            if s.get("status") == "published" and MP.present_section(doc, s) is not s:
                diff.append(f"{cid}/{s['key']} section")
    return {"colleges": len(ids), "present_untouched": untouched, "sections": sections, "different": diff}


q494 = asyncio.run(engineering())
res = {"Q-488": {**q488, "failures": len(q488["missing_headline"]) + len(q488["missing_big"]) + len(q488["missing_visual"]) + len(q488["raw_labels"]) + len(q488["not_template"]) + len(q488["sections_not_presented"])},
       "Q-491": {**q491, "failures": len(q491["mismatch"])}, "Q-494": {**q494, "failures": len(q494["different"]) + (q494["colleges"] - q494["present_untouched"])}}
OUT.write_text(json.dumps(res, indent=1, ensure_ascii=False))
print(json.dumps({k: {kk: (vv if not isinstance(vv, list) else len(vv)) for kk, vv in v.items()} for k, v in res.items()}, indent=1))
