"""Phase 124 bucket 1 `neet-rf-gap` (ledger bucket launch-neet-rf-gap, $21.63): new Rapid Fire questions for the NEET Physics/Chemistry
chapters with < 20 live NEET RF questions of their own, built ONLY from that chapter's verified NEET Wit Cards (REQ-12401/12402).

    python -m content_build.rfgap124 targets                     the chapters, lowest count first
    python -m content_build.rfgap124 gen [--cap $]               candidates (1 per source card, quote required), lowest chapters first
    python -m content_build.rfgap124 calibrate <flash|pro>       seeded-fault set over the first candidates -> catch rate (need >= 0.90)
    python -m content_build.rfgap124 check <flash|pro> [--cap $] every mechanically clean candidate with its source card
    python -m content_build.rfgap124 stage                       pass -> content_cards wc.served False + wc.staged (the flag, OFF);
                                                                 fail -> content_cards wc.served False + wc.removed "p124 quarantine" (kept)
    python -m content_build.rfgap124 flip <release>              staged -> served + verified, release log, bundle export (markers kept)
    python -m content_build.rfgap124 revert <release>            served -> unserved again (never deleted), bundle export
    python -m content_build.rfgap124 stats
Every AI call goes through Run.ai -> features.llm.provider.complete (with_usage), so the ledger books the real tokens on either provider.
Work files: /app/memory/product/phase124/work/ (candidates, verdicts; no student data)."""
import json
import os
import random
import re
import sys
import unicodedata
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from content_build.quality import LOGS, check_rf, check_witcard, db, export, norm, syllabus
from features.witcards.engine.core import Run

BUCKET = "launch-neet-rf-gap"
WORK = Path("/app/memory/product/phase124/work")
WORK.mkdir(parents=True, exist_ok=True)
FLASH, PRO = ("gemini", "gemini-3-flash-preview"), ("gemini", "gemini-3.1-pro-preview")
MODEL = {"flash": FLASH, "pro": PRO}
EST = {"flash": 0.0015, "pro": 0.007}  # per item, for the reservation
TARGET, MIN_LIVE = 30, 20  # stop at 30 verified per chapter (REQ-12401); the meter counts >= 20
SRC = "p124-witcards"
CARD_F = ("title", "gist", "core", "insight", "trap", "shortcut", "example", "formula")

GEN = """You write NEET UG Rapid Fire questions for the chapter "{chapter}" ({subject}).
Use ONLY the facts written in each source card below. Add no outside fact, no number, name or claim the card does not state or directly imply
(a simple calculation with the card's own formula and numbers is allowed). One question per card.
Each question: a short stem (<= 25 words), exactly 4 options of similar length, exactly ONE correct option, the 0-based index `answer`,
a short explanation (<= 30 words) drawn from the card, and `quote`: the exact words copied from the card (5-25 words) that prove the key.
Distractors must be clearly wrong by the card (e.g. a reversed relation, a wrong factor, a wrong term), never "all/none of the above".
Write symbols in plain Unicode (ω, λ, ², √, →), no LaTeX, no $ signs.
Return JSON: {{"items": [{{"card_id": "...", "prompt": "...", "options": ["...", "...", "...", "..."], "answer": 0, "explain": "...", "quote": "..."}}]}}

CARDS:
{cards}"""

CHECK = """You are a strict NEET UG question checker. Each item is a multiple-choice question written from ONE source card (given with it).
An item is NOT ok if any of these hold: the marked answer (0-based index `answer`) is wrong; two or more options are correct; a number,
unit, sign, formula or term in the key or the explanation is wrong (recompute numbers); the explanation contradicts the key or is not
supported by the card; the question needs a fact that is NOT in its source card (outside fact); the question is ambiguous or
unanswerable; the notation is broken. Judge by the card first, then standard NCERT facts.
Work each item in two steps: (1) answer it yourself from the card, without looking at the key; (2) go through EVERY option one by one:
if any option other than the key is ALSO correct, or says the same thing as the key in other words or another form (e.g. 2.5 vs 2.50,
a paraphrase, an equivalent expression), the item is NOT ok with fault "two_right".
Return JSON: {{"items": [{{"id": "...", "ok": true|false, "fault": "wrong_key|two_right|wrong_value|explain_mismatch|outside_fact|ambiguous|notation|other|", "why": "<= 20 words"}}]}} with one entry per item, same ids.

ITEMS:
{items}"""


def _json(t):
    m = re.search(r"[\[{].*[\]}]", t or "", re.S)
    try:
        return json.loads(m.group(0)) if m else None
    except Exception:  # noqa: BLE001
        return None


def _rows(name: str) -> dict:
    out = {}
    for p in sorted(WORK.glob(f"{name}.jsonl")) + sorted(WORK.glob(f"{name}.*.jsonl")):  # one file per worker
        for ln in p.open():
            r = json.loads(ln)
            out[r["id"]] = r
    return out


def _append(name: str, rows: list):
    with (WORK / f"{name}.jsonl").open("a") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def own_live(d) -> tuple[Counter, Counter, set]:
    live, ver, prompts = Counter(), Counter(), set()
    for c in d["content_cards"].find({"wc.served": True, "wc.exam": "NEET"}, {"_id": 0, "wc.links": 1, "verified": 1, "prompt": 1}):
        prompts.add(norm(c.get("prompt")))
        for l in c["wc"].get("links") or []:
            live[l] += 1
            ver[l] += c.get("verified") == 1
    return live, ver, prompts


def targets(d=None) -> list:
    """NEET Physics/Chemistry chapters under 20 live NEET RF of their own (the P115 meter), lowest first. Fixed once in targets.json."""
    p = WORK / "targets.json"
    if p.exists():
        return json.loads(p.read_text())
    d = d or db()
    live, ver, _ = own_live(d)
    t = [{"id": cid, "subject": s, "name": n, "live": live[cid], "verified": ver[cid]} for cid, s, n in syllabus("NEET")
         if s in ("Physics", "Chemistry") and live[cid] < MIN_LIVE]
    t.sort(key=lambda x: (x["live"], x["id"]))
    p.write_text(json.dumps(t, indent=1))
    return t


def cards(d, cid: str) -> list:
    """that chapter's verified NEET Wit Cards: linked, NEET in exams, not hidden, not an alias copy, validator-clean"""
    out = [c for c in d["witcards"].find({"links": cid, "exams": "NEET", "hidden": {"$ne": True}, "alias_of": {"$in": [None, ""]}},
                                         {"_id": 0, "id": 1, **{k: 1 for k in CARD_F}, "formula_svg": 1})
           if not check_witcard(c)]
    random.Random(cid).shuffle(out)
    return out


def card_text(c: dict) -> str:
    return "\n".join(f"{k}: {c[k]}" for k in CARD_F if c.get(k))


def squash(s: str) -> str:
    return re.sub(r"[^0-9a-zα-ω]+", "", unicodedata.normalize("NFKC", str(s or "")).casefold())


def mech(q: dict, card: dict | None, seen: set) -> list:
    """$0 checks: shape (the P110 RF validator), the quote really is in the card, no duplicate stem, no LaTeX, the key not given away."""
    bad = check_rf(q)
    if card is None:
        return bad + ["source: card not in this chapter's verified set"]
    if len(squash(q.get("quote"))) < 12 or squash(q.get("quote")) not in squash(card_text(card)):
        bad.append("source: quote not found in the card")
    if norm(q.get("prompt")) in seen:
        bad.append("duplicate: stem already served")
    if any("$" in str(x) or "\\" in str(x) for x in [q.get("prompt"), q.get("explain"), *(q.get("options") or [])]):
        bad.append("notation: LaTeX in plain-text fields")
    if re.search(r"\b(all|none) of the above\b", " ".join(map(str, q.get("options") or [])), re.I):
        bad.append("options: all/none of the above")
    return bad


# ---------------------------------------------------------------- generation
def gen(cap: float, wk: int = 0, nw: int = 1):
    d = db()
    have = _rows("cand")
    done_cards = {r["card_id"] for r in have.values()}
    live, ver, seen = own_live(d)
    run = Run(f"{BUCKET}:gen{wk}", cap, BUCKET)
    for t in targets(d)[wk::nw]:
        cid = t["id"]
        ok_so_far = sum(1 for r in have.values() if r["chapter_id"] == cid and not r["mech"])
        want = int((TARGET - t["verified"]) * 1.35) + 2
        pool = [c for c in cards(d, cid) if c["id"] not in done_cards]
        print(cid, "verified", t["verified"], "have clean", ok_so_far, "want", want, "cards left", len(pool), flush=True)
        while ok_so_far < want and pool:
            part, pool = pool[:10], pool[10:]
            run.tag = cid
            try:
                raw = run.ai("text", *FLASH, "Reply with JSON only.",
                             GEN.format(chapter=t["name"], subject=t["subject"], cards="\n\n".join(f"[card_id: {c['id']}]\n{card_text(c)}" for c in part)),
                             est=round(EST["flash"] * 2.5 * len(part), 4))
            except Exception as e:  # noqa: BLE001  the cap stops; a provider error skips this batch
                print("stopped:" if "cap" in str(e).lower() else "skipped:", str(e)[:160], flush=True)
                if "cap" in str(e).lower():
                    return
                continue
            by = {c["id"]: c for c in part}
            rows = []
            for i, q in enumerate((_json(raw) or {}).get("items") or []):
                if not isinstance(q, dict):
                    continue
                card = by.get(str(q.get("card_id")))
                q = {"prompt": str(q.get("prompt") or "").strip(), "options": [str(o).strip() for o in (q.get("options") or [])],
                     "answer": q.get("answer") if isinstance(q.get("answer"), int) else -1, "explain": str(q.get("explain") or "").strip(),
                     "quote": str(q.get("quote") or "").strip()}
                m = mech(q, card, seen)
                qid = f"neet-p124-{cid.removeprefix('neet-')}-{(card or {}).get('id', 'x')}-{i}"
                rows.append({"id": qid, "chapter_id": cid, "chapter": t["name"], "subject": t["subject"], "card_id": (card or {}).get("id"), **q,
                             "mech": m, "at": datetime.now(timezone.utc).isoformat()})
                if not m:
                    seen.add(norm(q["prompt"]))
                    ok_so_far += 1
            done_cards |= set(by)
            _append(f"cand.{wk}", rows)
            have.update({r["id"]: r for r in rows})
    print("spent", round(Run.spent_bucket(BUCKET), 4))


# ---------------------------------------------------------------- the checker
def check_batch(run: Run, key: str, items: list, cardmap: dict) -> dict:
    body = [{"id": x["id"], "prompt": x["prompt"], "options": x["options"], "answer": x["answer"], "explain": x["explain"],
             "source_card": card_text(cardmap[x["card_id"]]) if x.get("card_id") in cardmap else ""} for x in items]
    raw = run.ai("text", *MODEL[key], "Reply with JSON only.", CHECK.format(items=json.dumps(body, ensure_ascii=False)),
                 est=round(EST[key] * len(items), 4))
    return {str(v.get("id")): v for v in (_json(raw) or {}).get("items", []) if isinstance(v, dict)}


def run_check(key: str, items: list, cardmap: dict, name: str, cap: float, tag: str, batch: int = 15) -> int:
    run = Run(f"{BUCKET}:{tag}", cap, BUCKET)
    n = 0
    for i in range(0, len(items), batch):
        part = items[i:i + batch]
        run.tag = tag
        try:
            got = check_batch(run, key, part, cardmap)
        except Exception as e:  # noqa: BLE001
            print("stopped:" if "cap" in str(e).lower() else "skipped:", str(e)[:160], flush=True)
            if "cap" in str(e).lower():
                break
            continue
        rows = [{"id": x["id"], "ok": got[x["id"]]["ok"], "fault": got[x["id"]].get("fault") or "", "why": got[x["id"]].get("why") or "",
                 "model": MODEL[key][1], "at": datetime.now(timezone.utc).isoformat()}
                for x in part if x["id"] in got and isinstance(got[x["id"]].get("ok"), bool)]
        _append(name, rows)
        n += len(rows)
    return n


def cardmap_for(d, ids) -> dict:
    return {c["id"]: c for c in d["witcards"].find({"id": {"$in": list(ids)}}, {"_id": 0, "id": 1, **{k: 1 for k in CARD_F}})}


def seed(items: list, cardmap: dict, rnd: random.Random) -> list:
    """the first clean candidates as they are + copies with one seeded fault each (the fault is the ground truth)"""
    good, bad = items[: len(items) // 2], items[len(items) // 2:]
    out = [dict(x, _truth="ok") for x in good]
    kinds = ["wrong_key", "two_right", "wrong_value", "explain_mismatch", "outside_fact"]
    other = [c for c in cardmap]
    for i, x in enumerate(bad):
        y = json.loads(json.dumps(x)); k = kinds[i % 5]
        y["id"] = x["id"] + "-seed"
        opts, a = y["options"], y["answer"]
        if k == "wrong_value":
            m = re.search(r"\d+(\.\d+)?", opts[a])
            if m:
                v = m.group(0); nv = str(int(float(v) * 2 + 1)) if "." not in v else str(round(float(v) * 1.7, 2))
                opts[a] = opts[a][:m.start()] + nv + opts[a][m.end():]
                y["explain"] = y["explain"].replace(v, nv, 1)
            else:
                k = "wrong_key"
        if k == "wrong_key":
            y["answer"] = (a + 1 + rnd.randrange(len(opts) - 1)) % len(opts)
        elif k == "two_right":  # a distractor replaced by the key said again in another form: two options are now right
            j = (a + 1) % len(opts)
            m = re.search(r"\d+(\.\d+)?", opts[a])
            if m and rnd.random() < 0.5:
                v = m.group(0); nv = v + "0" if "." in v else v + ".0"
                opts[j] = opts[a][:m.start()] + nv + opts[a][m.end():]
            else:
                t = opts[a].rstrip(".")
                opts[j] = "It is " + (t[0].lower() + t[1:] if t[:2] != t[:2].upper() else t)
        elif k == "explain_mismatch":
            y["explain"] = bad[(i + 1) % len(bad)]["explain"]
        elif k == "outside_fact":  # the same question shown with an unrelated card of another chapter: it is not answerable from its source
            y["card_id"] = next(c for c in other[(i * 7) % len(other):] + other if cardmap[c].get("_ch") != x["chapter_id"])
        y["_truth"] = k
        out.append(y)
    return out


def calibrate(key: str, n: int = 100, rs: int = 124, name: str = "") -> dict:
    d = db()
    cand = [r for r in _rows("cand").values() if not r["mech"]]
    cand.sort(key=lambda r: r["id"])
    rnd = random.Random(rs)
    rnd.shuffle(cand)
    pick = cand[:n]
    cm = cardmap_for(d, {r["card_id"] for r in cand})
    for r in cand:
        cm[r["card_id"]]["_ch"] = r["chapter_id"]
    items = seed(pick, cm, rnd)
    truth = {x["id"]: x["_truth"] for x in items}
    json.dump({x["id"]: {k: x[k] for k in ("card_id", "answer", "options", "explain", "_truth")} for x in items}, open(WORK / f"{name or 'cal_' + key}.set.json", "w"), ensure_ascii=False)
    name = name or f"cal_{key}"
    have = _rows(name)
    left = [x for x in items if x["id"] not in have]
    rnd.shuffle(left)
    if left:
        run_check(key, left, cm, name, cap=1.5, tag=f"cal_{key}")
    got = _rows(name)
    seeded = [i for i, t in truth.items() if t != "ok" and i in got]
    goodi = [i for i, t in truth.items() if t == "ok" and i in got]
    caught = [i for i in seeded if got[i]["ok"] is False]
    res = {"checker": MODEL[key][1], "items": len(got), "seeded": len(seeded), "caught": len(caught), "catch_rate": round(len(caught) / max(1, len(seeded)), 3),
           "by_kind": {k: f"{sum(1 for i in caught if truth[i] == k)}/{sum(1 for i in seeded if truth[i] == k)}" for k in ("wrong_key", "two_right", "wrong_value", "explain_mismatch", "outside_fact")},
           "good_flagged": sum(1 for i in goodi if got[i]["ok"] is False), "good": len(goodi), "spent_bucket": round(Run.spent_bucket(BUCKET), 4)}
    (WORK / f"{name}.result.json").write_text(json.dumps(res, indent=1))
    return res


def check(key: str, cap: float, wk: int = 0, nw: int = 1) -> dict:
    d = db()
    cand = [r for r in _rows("cand").values() if not r["mech"]]
    have = _rows("verdict")
    left = [r for r in cand if r["id"] not in have]
    order = {t["id"]: i for i, t in enumerate(targets(d))}
    left.sort(key=lambda r: (order.get(r["chapter_id"], 99), r["id"]))
    left = left[wk::nw]
    cm = cardmap_for(d, {r["card_id"] for r in left})
    print("to check", len(left), flush=True)
    n = run_check(key, left, cm, f"verdict.{wk}", cap, f"check_{key}{wk}")
    return {"verdicts": n, "spent": round(Run.spent_bucket(BUCKET), 4)}


# ---------------------------------------------------------------- staging, the release flag, revert
def _doc(r: dict, at: str) -> dict:
    return {"id": r["id"], "exam": "NEET", "syllabus": "NEET UG", "subject": r["subject"], "chapter": r["chapter"], "topic": r["chapter"],
            "prompt": r["prompt"], "options": r["options"], "answer": r["answer"], "explain": r["explain"], "formula": "",
            "source_card_id": r["card_id"], "source_quote": r["quote"], "source_label": "From a verified Wit Card",
            "provenance": f"Witcircle P124: written only from verified NEET Wit Card {r['card_id']}; checked with the calibrated source checker.",  # Witcircle's own, not the reference copy
            "review_status": "p124_checked", "verified": 0,
            "wc": {"exam": "NEET", "exams": ["NEET"], "chapter_id": r["chapter_id"], "links": [r["chapter_id"]], "served": False, "duplicate_of": None,
                   "source": SRC, "also_in": [], "brand_fields": [], "staged": "p124-neet-rf-gap", "synced": {"at": at},
                   "history": [{"at": at, "event": "p124 staged (flag off)"}]}}


def stage() -> dict:
    """passed candidates -> staged (wc.served False: the release flag is OFF); failed -> kept as quarantined (never deleted)."""
    d = db()
    cand, ver = _rows("cand"), _rows("verdict")
    pro = {**_rows("probe_pro"), **_rows("pro2")}  # the second, Pro pass: an item is staged only when Flash AND Pro pass it
    order = {t["id"]: i for i, t in enumerate(targets(d))}
    tv = {t["id"]: t["verified"] for t in targets(d)}
    at = datetime.now(timezone.utc).isoformat()
    took, n_ok, n_q = Counter(), 0, 0
    for r in sorted(cand.values(), key=lambda r: (order.get(r["chapter_id"], 99), r["id"])):
        v, p = ver.get(r["id"]), pro.get(r["id"])
        if r["mech"]:
            why = r["mech"]
        elif v is None:
            continue  # no verdict yet: not staged
        elif not v["ok"]:
            why = [f"{v['fault'] or 'fault'}: {v['why']}"]
        elif p is None:
            continue  # passed Flash but not Pro-checked (beyond the chapter's need): stays a candidate, not written
        elif not p["ok"]:
            why = [f"pro {p['fault'] or 'fault'}: {p['why']}"]
        elif tv.get(r["chapter_id"], 0) + took[r["chapter_id"]] >= TARGET:
            continue  # REQ-12401: stop at 30 verified per chapter
        else:
            why = None
        if r.get("card_id") is None or len(r.get("options") or []) != 4 or not isinstance(r.get("answer"), int):
            continue  # unusable shells (no source card / wrong shape) are not written at all; they stay in cand.jsonl
        doc = _doc(r, at)
        if why:
            doc["wc"]["removed"] = {"at": at, "reason": "p124 quarantine: " + "; ".join(why)[:300]}
            doc["wc"].pop("staged")
            doc["wc"]["history"].append({"at": at, "event": "p124 quarantine", "why": why})
            n_q += 1
        else:
            took[r["chapter_id"]] += 1
            n_ok += 1
        d["content_cards"].update_one({"id": r["id"]}, {"$setOnInsert": doc}, upsert=True)
    return {"staged": n_ok, "quarantined": n_q, "per_chapter": dict(took)}


def flip(release: str) -> dict:
    d = db()
    at = datetime.now(timezone.utc).isoformat()
    ids = [x["id"] for x in d["content_cards"].find({"wc.staged": "p124-neet-rf-gap", "wc.served": False}, {"_id": 0, "id": 1})]
    for i in ids:
        d["content_cards"].update_one({"id": i}, {"$set": {"wc.served": True, "verified": 1, "wc.synced.at": at}, "$unset": {"wc.removed": ""},
                                                  "$push": {"wc.history": {"at": at, "event": f"{release} on"}}})
    log = {"release": release, "at": at, "on": ids, "fixes": [], "quarantine": [], "held": []}
    LOGS.mkdir(parents=True, exist_ok=True)
    (LOGS / f"{release}.json").write_text(json.dumps(log, indent=1))
    diff = export(release)
    notes = LOGS / f"{release}.md"
    tg = Counter(x["wc"]["chapter_id"] for x in d["content_cards"].find({"id": {"$in": ids}}, {"_id": 0, "wc.chapter_id": 1}))
    notes.write_text("\n".join([f"# Content release {release}", "", f"Built {at[:19]}Z. Revert: `cd /app/backend && python3 -m content_build.rfgap124 revert {release}`", "",
                                f"- New NEET Rapid Fire questions now served: **{len(ids)}**, each written only from one verified NEET Wit Card (`source_card_id`).",
                                f"- Bundle diff: " + "; ".join(f"{n}: {len(x['added'])} added, {len(x['changed'])} changed, {len(x['removed'])} removed" for n, x in diff.items()), "",
                                "| Chapter | New questions |", "|---|---|"] + [f"| `{c}` | {n} |" for c, n in sorted(tg.items())]) + "\n")
    (LOGS / f"{release}.diff.json").write_text(json.dumps(diff, indent=1))
    return {"on": len(ids), "diff": {n: {k: len(v) for k, v in x.items()} for n, x in diff.items()}}


def revert(release: str) -> dict:
    d = db()
    log = json.loads((LOGS / f"{release}.json").read_text())
    at = datetime.now(timezone.utc).isoformat()
    n = 0
    for i in log["on"]:
        n += d["content_cards"].update_one({"id": i, "wc.served": True}, {"$set": {"wc.served": False, "wc.synced.at": at, "wc.removed": {"at": at, "reason": f"{release} revert (flag off)"}},
                                                                          "$push": {"wc.history": {"at": at, "event": f"{release} revert"}}}).modified_count
    diff = export(release + "-revert", "revert")
    return {"reverted": n, "diff": {k: {a: len(b) for a, b in v.items()} for k, v in diff.items()}}


def stats() -> dict:
    d = db()
    cand, ver = _rows("cand"), _rows("verdict")
    live, verified, _ = own_live(d)
    t = targets(d)
    return {"targets": len(t), "candidates": len(cand), "mech_clean": sum(1 for r in cand.values() if not r["mech"]),
            "mech_faults": Counter(m.split(":")[0] for r in cand.values() for m in r["mech"]),
            "verdicts": len(ver), "pass": sum(1 for v in ver.values() if v["ok"]), "faults": Counter(v["fault"] for v in ver.values() if not v["ok"]),
            "chapters_ge20_verified_live": sum(1 for x in t if verified[x["id"]] >= MIN_LIVE),
            "staged": d["content_cards"].count_documents({"wc.staged": "p124-neet-rf-gap", "wc.served": False}),
            "on": d["content_cards"].count_documents({"wc.staged": "p124-neet-rf-gap", "wc.served": True}),
            "quarantined": d["content_cards"].count_documents({"wc.source": SRC, "wc.removed.reason": {"$regex": "^p124 quarantine"}}),
            "spent": round(Run.spent_bucket(BUCKET), 4)}


if __name__ == "__main__":
    a = sys.argv[1:]
    cap = float(a[a.index("--cap") + 1]) if "--cap" in a else 3.0
    if a[0] == "targets":
        for x in targets():
            print(x)
    elif a[0] == "gen":
        gen(cap, int(a[a.index("--worker") + 1]) if "--worker" in a else 0, int(a[a.index("--of") + 1]) if "--of" in a else 1)
    elif a[0] == "calibrate":
        print(json.dumps(calibrate(a[1], rs=int(a[2]) if len(a) > 2 else 124, name=a[3] if len(a) > 3 else "")))
    elif a[0] == "check":
        print(json.dumps(check(a[1], cap, int(a[a.index("--worker") + 1]) if "--worker" in a else 0, int(a[a.index("--of") + 1]) if "--of" in a else 1)))
    elif a[0] == "stage":
        print(json.dumps(stage()))
    elif a[0] == "flip":
        print(json.dumps(flip(a[1])))
    elif a[0] == "revert":
        print(json.dumps(revert(a[1])))
    elif a[0] == "stats":
        print(json.dumps(stats(), default=str))
