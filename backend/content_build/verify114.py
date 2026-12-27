"""Phase 114/115: Rapid Fire verification (JEE: launch-rf-jee $30, NEET: launch-rf-neet $30), calibrated before scaling.
    python -m content_build.verify114 calibrate <JEE|NEET> <flash|pro>   seeded-fault set (>= 60) -> catch rate + false flags
    python -m content_build.verify114 screen <JEE|NEET> <flash|pro> --worker i --of n --cap $   pending items, most-played chapters first
    python -m content_build.verify114 apply <JEE|NEET> <release>   ok -> verified=1; fault -> quarantine (wc.served false, kept);
                                                                    a chapter never drops below RF_MIN live; revert: content_build.quality revert <release>
    python -m content_build.verify114 stats <JEE|NEET>
Verdicts live in /tmp/p114 (+ Object Storage), never in the DB. No fix is written without a verified source quote, so a flagged
item is quarantined (REQ-11403). "NEET" and "NEET UG" are one exam (wc.exam)."""
import json
import os
import random
import re
import sys
from collections import Counter
from datetime import datetime, timezone

from content_build.quality import LOGS, RF_MIN, db, export, release_notes
from features.witcards.engine.core import Run

FLASH, PRO = ("gemini", "gemini-3-flash-preview"), ("gemini", "gemini-3.1-pro-preview")  # the same pair as the Match pilot tool (copied: module boundary)


def _json(t):
    m = re.search(r"[\[{].*[\]}]", t or "", re.S)
    try:
        return json.loads(m.group(0)) if m else None
    except Exception:  # noqa: BLE001
        return None


DIR = "/tmp/p114"
os.makedirs(DIR, exist_ok=True)
BUCKET = {"JEE": "launch-rf-jee", "NEET": "launch-rf-neet"}
MODEL = {"flash": FLASH, "pro": PRO}
EST = {"flash": 0.0012, "pro": 0.006}  # per item, for the reservation
F = ("id", "subject", "chapter", "topic", "prompt", "options", "answer", "explain", "formula")
PROMPT = """You are a strict {exam} exam question checker. For EACH multiple-choice item decide if it is fully correct.
An item is NOT ok if any of these hold: the marked answer (0-based index `answer`) is wrong; two or more options are correct;
a number, unit, sign, formula, taxon, process step or term in the marked answer or the explanation is wrong; the explanation
contradicts the marked answer; the question is ambiguous or unanswerable; LaTeX/notation is broken so it can't be read{extra}.
Be exact: recompute numbers. Judge only by standard {syllabus} facts.
Return JSON: {{"items": [{{"id": "...", "ok": true|false, "fault": "wrong_key|two_right|wrong_value|explain_mismatch|ambiguous|notation|other|", "why": "<= 20 words"}}]}} with one entry per item, same ids."""
EXTRA = {"JEE": "", "NEET": "; for Biology also: a wrong taxon/example, a wrong order of a process step, or a statement that contradicts NCERT"}


def _q(exam: str) -> dict:
    return {"wc.served": True, "wc.exam": exam, "verified": {"$ne": 1}}


def _plays(d, exam: str) -> Counter:
    c = Counter()
    for s in d["rf_sessions"].find({"exam": exam}, {"_id": 0, "picks": 1}):
        for p in s.get("picks") or []:
            if isinstance(p, dict) and p.get("chapter"):
                c[p["chapter"]] += 1
    return c


def queue(d, exam: str) -> list:
    pl = _plays(d, exam)
    docs = list(d["content_cards"].find(_q(exam), {"_id": 0, "id": 1, "wc.chapter_id": 1}))
    return [x["id"] for x in sorted(docs, key=lambda x: (-pl[x["wc"]["chapter_id"]], x["wc"]["chapter_id"], x["id"]))]


def _rows(name: str) -> dict:
    out = {}
    for fn in sorted(os.listdir(DIR)):
        if fn.startswith(name + ".") and fn.endswith(".jsonl"):
            for ln in open(os.path.join(DIR, fn)):
                r = json.loads(ln)
                out[r["id"]] = r
    return out


def pic_b64(c: dict) -> str:
    """the figure as the student sees it: the stored picture with its letter marks drawn on (as the app overlays them)"""
    import base64
    import io
    import urllib.request
    from PIL import Image, ImageDraw, ImageFont
    p = c["picture"]
    im = Image.open(io.BytesIO(urllib.request.urlopen(f"http://127.0.0.1:8001/api/rf/pictures/{p['id']}?v={p.get('v', '')}", timeout=30).read())).convert("RGB")
    im.thumbnail((768, 768))
    dr = ImageDraw.Draw(im)
    r = max(10, im.width // 40)
    font = ImageFont.load_default(size=int(r * 1.3))
    for m in p.get("marks") or []:
        x, y = m["fx"] * im.width, m["fy"] * im.height
        dr.ellipse((x - r, y - r, x + r, y + r), fill=(20, 20, 20), outline=(255, 255, 255), width=2)
        dr.text((x, y), m["letter"], fill=(255, 255, 255), font=font, anchor="mm")
    buf = io.BytesIO(); im.save(buf, "JPEG", quality=85)
    return base64.b64encode(buf.getvalue()).decode()


def check(run: Run, exam: str, key: str, items: list) -> dict:
    body = [{k: x.get(k) for k in F if k != "subject"} for x in items]
    imgs = []
    for b, x in zip(body, items):
        if x.get("picture"):
            imgs.append(pic_b64(x)); b["image"] = len(imgs)  # 1-based: the n-th attached image
    see = "\nSome items have an attached figure: item.image = n means the n-th attached image (letters in black circles are the marks). Judge those items WITH their figure." if imgs else ""
    raw = run.ai("text", *MODEL[key], "Reply with JSON only.",
                 PROMPT.format(exam=exam, syllabus="NCERT / NEET UG" if exam == "NEET" else "NCERT / JEE Main", extra=EXTRA[exam]) + see + "\n\nITEMS:\n" + json.dumps(body, ensure_ascii=False),
                 images=imgs or None, est=round(EST[key] * len(items) * (2 if imgs else 1), 4))
    got = {str(v.get("id")): v for v in (_json(raw) or {}).get("items", []) if isinstance(v, dict)}
    return got


def run_batches(exam: str, key: str, items: list, cap: float, name: str, tag: str, batch: int = 20) -> dict:
    run = Run(f"{BUCKET[exam]}:{tag}", cap, BUCKET[exam])
    f = open(os.path.join(DIR, name + ".jsonl"), "a")
    n = 0
    for i in range(0, len(items), batch):
        part = items[i:i + batch]
        try:
            got = check(run, exam, key, part)
        except Exception as e:  # the spend cap stops this worker; a timeout / provider error skips the batch (a later sweep retries it)
            print("stopped:" if "cap" in str(e).lower() or "approval" in str(e).lower() else "skipped:", str(e)[:160], flush=True)
            if "cap" in str(e).lower() or "approval" in str(e).lower():
                break
            continue
        for x in part:
            v = got.get(x["id"])
            if v is None or not isinstance(v.get("ok"), bool):
                continue
            f.write(json.dumps({"id": x["id"], "ok": v["ok"], "fault": v.get("fault") or "", "why": v.get("why") or "", "model": MODEL[key][1], "vision": bool(x.get("picture")),
                                "chapter_id": x["wc"]["chapter_id"], "at": datetime.now(timezone.utc).isoformat()}, ensure_ascii=False) + "\n")
            n += 1
        f.flush()
    return {"verdicts": n, "spent": round(Run.spent_bucket(BUCKET[exam]), 4)}


def seed(items: list, rnd: random.Random) -> list:
    """known-good verified items + the same kind of items with one seeded fault each (the fault is the ground truth)"""
    good, bad = items[: len(items) // 2], items[len(items) // 2:]
    out = [dict(x, _truth="ok") for x in good]
    kinds = ["wrong_key", "two_right", "wrong_value", "explain_mismatch"]
    for i, x in enumerate(bad):
        y = json.loads(json.dumps(x)); k = kinds[i % 4]
        opts, a = y["options"], y["answer"]
        if k == "wrong_key":
            y["answer"] = (a + 1 + rnd.randrange(len(opts) - 1)) % len(opts)
        elif k == "two_right":
            j = (a + 1) % len(opts); opts[j] = opts[a] + " "  # a second option that says the same as the key
        elif k == "wrong_value":
            m = re.search(r"\d+(\.\d+)?", opts[a])
            if m:
                v = m.group(0); nv = str(int(float(v) * 2 + 1)) if "." not in v else str(round(float(v) * 1.7, 2))
                opts[a] = opts[a][:m.start()] + nv + opts[a][m.end():]
                y["explain"] = (y.get("explain") or "").replace(v, nv, 1) if v in (y.get("explain") or "") else y.get("explain")
            else:  # no number: swap the key's text with a wrong option, keep the index (the key now points at a wrong statement)
                j = (a + 1) % len(opts); opts[a], opts[j] = opts[j], opts[a]; k = "wrong_key"
        elif k == "explain_mismatch":
            y["explain"] = bad[(i + 1) % len(bad)].get("explain") or "Because the other option is correct."
        y["_truth"] = k
        out.append(y)
    return out


def calibrate(exam: str, key: str, n: int = 80, pictures: bool = False) -> dict:  # pictures: 64 figure items (8 per call)
    d = db()
    pl = _plays(d, exam)
    only_bio = {"subject": "Biology"} if exam == "NEET" else {}  # P115: the calibration set is Biology (wrong taxon / process step / NCERT statement)
    pool = [x for x in d["content_cards"].find({"wc.served": True, "wc.exam": exam, "verified": 1, "hidden": {"$ne": True}, **only_bio}, {"_id": 0, **{k: 1 for k in F}, "wc.chapter_id": 1, "picture": 1})
            if isinstance(x.get("options"), list) and len(x["options"]) >= 3 and isinstance(x.get("answer"), int)]
    rnd = random.Random(114)
    top = [c for c, _ in pl.most_common(40)]
    pool.sort(key=lambda x: (x["wc"]["chapter_id"] not in top, rnd.random()))
    items = seed(pool[:n], rnd)
    rnd.shuffle(items)
    truth = {x["id"]: x["_truth"] for x in items}
    name = f"cal_{exam}_{key}" + ("_pic" if pictures else "")
    have = _rows(name)
    left = [x for x in items if x["id"] not in have]
    if left:
        print(run_batches(exam, key, left, cap=1.5, name=name, tag=f"cal_{key}" + ("_pic" if pictures else ""), batch=8 if pictures else 20))
    got = _rows(name)
    seeded = [i for i, t in truth.items() if t != "ok" and i in got]
    goodi = [i for i, t in truth.items() if t == "ok" and i in got]
    caught = [i for i in seeded if got[i]["ok"] is False]
    res = {"exam": exam, "checker": MODEL[key][1], "items": len(got), "seeded": len(seeded), "caught": len(caught), "catch_rate": round(len(caught) / max(1, len(seeded)), 3),
           "by_kind": {k: f"{sum(1 for i in caught if truth[i] == k)}/{sum(1 for i in seeded if truth[i] == k)}" for k in ("wrong_key", "two_right", "wrong_value", "explain_mismatch")},
           "good_flagged": sum(1 for i in goodi if got[i]["ok"] is False), "good": len(goodi), "spent_bucket": round(Run.spent_bucket(BUCKET[exam]), 4)}
    json.dump(res, open(f"{DIR}/{name}.result.json", "w"), indent=1)
    return res


def screen(exam: str, key: str, wk: int, nw: int, cap: float, tag: str, pictures: bool = False) -> dict:
    d = db()
    have = {i for i, r in _rows(f"v_{exam}").items() if r.get("vision") or not pictures}
    pic = {x["id"] for x in d["content_cards"].find({**_q(exam), "picture.id": {"$exists": True}}, {"_id": 0, "id": 1})}
    ids = [i for i in queue(d, exam) if i not in have and ((i in pic) == pictures)]
    if os.environ.get("P114_SLICES"):  # a sweep over the slices of stopped workers: "0,4/8"
        sl, of = os.environ["P114_SLICES"].split("/")
        mine = set()
        for k in map(int, sl.split(",")):
            mine |= set(ids[k::int(of)])
        ids = [i for i in ids if i in mine]
    ids = ids[wk::nw]
    docs = {x["id"]: x for x in d["content_cards"].find({"id": {"$in": ids}}, {"_id": 0, **{k: 1 for k in F}, "wc.chapter_id": 1, "picture": 1})}
    print("to check", len(ids), flush=True)
    return run_batches(exam, key, [docs[i] for i in ids if i in docs], cap, f"v_{exam}.{'p' if pictures else ''}{wk}", f"{tag}{wk}", batch=8 if pictures else 20)


def apply(exam: str, release: str) -> dict:
    d = db()
    got = _rows(f"v_{exam}")
    at = datetime.now(timezone.utc).isoformat()
    docs = {x["id"]: x for x in d["content_cards"].find({"id": {"$in": list(got)}, "wc.served": True}, {"_id": 0, "id": 1, "verified": 1, "review_status": 1, "wc": 1, "picture": 1})}
    live = Counter()
    for x in d["content_cards"].find({"wc.served": True, "wc.exam": exam}, {"_id": 0, "wc.links": 1}):
        for c in x["wc"]["links"]:
            live[c] += 1
    log = {"release": release, "at": at, "fixes": [], "quarantine": [], "held": []}
    for i, v in got.items():
        x = docs.get(i)
        if not x or x.get("verified") == 1:
            continue
        chs = [c for c in x["wc"]["links"] if c in live]
        if x.get("picture") and not v.get("vision"):  # a text-only verdict never counts for a figure question: it stays pending
            log["held"].append({"col": "content_cards", "id": i, "why": ["picture question: the checker can't see the figure"], "chapters": chs})
            continue
        if v["ok"]:
            d["content_cards"].update_one({"id": i}, {"$set": {"verified": 1, "review_status": f"{release}_checked", "wc.synced.at": at},
                                                      "$push": {"wc.history": {"at": at, "event": f"{release} verified", "by": v["model"]}}})
            log["fixes"].append({"col": "content_cards", "id": i, "field": "verified", "before": x.get("verified"), "after": 1})
            continue
        why = [f"{v['fault'] or 'fault'}: {v['why']}"]
        if any(live[c] - 1 < RF_MIN for c in chs):
            log["held"].append({"col": "content_cards", "id": i, "why": why, "chapters": chs})
            continue
        d["content_cards"].update_one({"id": i}, {"$set": {"wc.served": False, "wc.removed": {"at": at, "reason": f"{release} quarantine: " + why[0]}, "wc.synced.at": at},
                                                  "$push": {"wc.history": {"at": at, "event": f"{release} quarantine", "why": why}}})
        for c in chs:
            live[c] -= 1
        log["quarantine"].append({"col": "content_cards", "id": i, "why": why, "before": {"wc": {"served": True, "removed": x["wc"].get("removed")}}, "chapters": chs})
    LOGS.mkdir(parents=True, exist_ok=True)
    (LOGS / f"{release}.json").write_text(json.dumps(log, ensure_ascii=False, default=str))
    diff = export(release)
    notes = release_notes(release, log, diff)
    return {"verified": len(log["fixes"]), "quarantined": len(log["quarantine"]), "held": len(log["held"]), "notes": str(notes),
            "diff": {n: {k: len(v) for k, v in x.items()} for n, x in diff.items()}}


def stats(exam: str) -> dict:
    d = db()
    q = queue(d, exam)
    got = _rows(f"v_{exam}")
    pl = _plays(d, exam)
    chs = sorted({c for c in pl}, key=lambda c: -pl[c])
    half = set(chs[: max(1, len(chs) // 2)])
    pend_top = [i for i in q if i not in got and d["content_cards"].find_one({"id": i, "wc.chapter_id": {"$in": list(half)}}, {"_id": 1})]
    return {"pending_left": len([i for i in q if i not in got]), "verdicts": len(got), "fail": sum(1 for r in got.values() if not r["ok"]),
            "top_half_chapters": len(half), "top_half_pending_without_verdict": len(pend_top), "spent": round(Run.spent_bucket(BUCKET[exam]), 4)}


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "calibrate":
        print(json.dumps(calibrate(a[1], a[2], pictures="--pictures" in a)))
    elif a[0] == "screen":
        print(screen(a[1], a[2], int(a[a.index("--worker") + 1]), int(a[a.index("--of") + 1]), float(a[a.index("--cap") + 1]), a[a.index("--tag") + 1] if "--tag" in a else "s", pictures="--pictures" in a))
    elif a[0] == "apply":
        print(json.dumps(apply(a[1], a[2])))
    elif a[0] == "probe":  # Pro re-checks a random sample of Flash passes: the miss rate of the screen
        d = db(); got = _rows(f"v_{a[1]}"); rnd = random.Random(1140)
        ok = sorted(i for i, r in got.items() if r["ok"] and not r.get("vision"))
        ids = rnd.sample(ok, min(int(a[2]), len(ok)))
        docs = {x["id"]: x for x in d["content_cards"].find({"id": {"$in": ids}}, {"_id": 0, **{k: 1 for k in F}, "wc.chapter_id": 1, "picture": 1})}
        have = set(_rows(f"probe_{a[1]}"))
        print(run_batches(a[1], "pro", [docs[i] for i in ids if i in docs and i not in have], 1.2, f"probe_{a[1]}", "probe"))
        pr = _rows(f"probe_{a[1]}")
        print(json.dumps({"probed": len(pr), "pro_flags": sum(not r["ok"] for r in pr.values()), "flags": [[r["fault"], r["why"]] for r in pr.values() if not r["ok"]][:12]}))
    elif a[0] == "stats":
        print(json.dumps(stats(a[1])))
