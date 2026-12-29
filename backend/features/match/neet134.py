"""Phase 134: NEET Match content (portal OFF). Sets cut by the JEE factory's $0 code rules (factory2.screen + struct_draft, the same
gates, canon, tile fit and ambiguity detector; no writer, no AI drafting) from verified, non-quarantined NEET Wit Cards only, under
NEET's own chapter ids (never a relabelled JEE set). Checked by a calibrated cheap checker; Pro re-judges every Flash flag plus a 10 %
probe of Flash passes. Ledger bucket launch-neet-match ($12). One revertible release `p134-neet-match`.

    python -m features.match.neet134 draft                 $0: drafts for every NEET chapter -> work/drafts.json
    python -m features.match.neet134 calibrate             seeded faults (>= 90 %, two-fit >= 8/10) before any set is judged
    python -m features.match.neet134 check [--worker i --of n]   Flash, then: python -m features.match.neet134 pro
    python -m features.match.neet134 stage                 pass -> published under NEET ids (portal OFF); fail -> status quarantined (kept)
    python -m features.match.neet134 revert | reapply | stats"""
import json
import random
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from bson import json_util

from content_build.quality import check_witcard, db
from content_build.rfgap124 import _json, card_text as ctext
from features.match import factory as v1
from features.match import factory2 as f2
from features.match import importer, lint
from features.match.store import CHAPTERS, SETS, refresh_chapter, syllabus_chapters
from features.witcards.engine.core import Run

BUCKET, REL = "launch-neet-match", "p134-neet-match"
WORK = Path("/app/memory/product/phase134/work")
WORK.mkdir(parents=True, exist_ok=True)
MODEL = {"flash": ("gemini", "gemini-3-flash-preview"), "pro": ("gemini", "gemini-3.1-pro-preview")}
EST = {"flash": 0.002, "pro": 0.01}
CHECK = """You check NEET UG "Match" sets. Each set has one ANCHOR and fact tiles that a student must match to that anchor, written from
ONE source card (given). In a round, tiles of several sets are mixed, so every fact must belong to ITS anchor only. For EVERY fact say
not ok when: it is false or not supported by its source card (fault "unsupported"); a number, unit, sign, term or name is wrong
("wrong_value"); it does not belong to this anchor ("wrong_pair"); it would ALSO fit one of the OTHER anchors listed for the chapter
("two_fit"); it is unreadable or broken notation ("notation"). Judge by the card first, then NCERT.
Return JSON: {"sets": [{"set_id": "...", "facts": [{"fact_id": "...", "ok": true|false, "fault": "", "why": "<= 15 words"}]}]}

OTHER ANCHORS IN THIS CHAPTER: %s

SETS:
%s"""


def chapters() -> dict:
    return {k: v["subject"] for k, v in syllabus_chapters().items() if v["exam"] == "NEET"}


def cards(d, ch: str) -> list:
    return [c for c in d["witcards"].find({"links": ch, "exams": "NEET", "hidden": {"$ne": True}, "alias_of": {"$in": [None, ""]}}, {"_id": 0})
            if not check_witcard(c)]


LEAD = re.compile(r"^(?:and|but|so|thus|hence|which|that|because|while|whereas|it|they|this|these|also|i\.e\.|e\.g\.)\s+", re.I)
BADSTART = re.compile(r"^(?:confus|mistak|do not|don't|never|avoid|remember|note|about|the rest|the other|the same|its|their|his|her|one|some|many|most|only|both|either|neither|here|there|then|else|students?|results?|compare|this|that|which|so|thus|hence|also)\b", re.I)
TERM = re.compile(r":\s|\s[—–-]\s|\s\(")


def short_term(t: str) -> str:
    """the card's term / structure / organism: the title head, if it fits a tile"""
    head = TERM.split(t or "")[0].strip()
    for p in (head, re.split(r"\s(?:and|vs\.?|versus|of|in|for)\s", head)[0].strip()):
        if 3 <= len(p) <= 40 and f2.tilefit.fits(p) and not lint.anchor_flags(p):
            return p
    return ""


def neet_cut(c: dict, subject: str) -> dict | None:
    """$0 code rule for NEET (term <-> definition / structure <-> function / cause <-> effect): anchor = the card's term; facts =
    short clauses copied verbatim from the card's own fields (gist, shortcut, core, insight, trap) that fit a tile, do not name the
    anchor, carry a content word and pass the factory's fact lint. >= 2 facts or nothing."""
    a = short_term(c.get("title") or "")
    if not a:
        return None
    t = {k: str(c.get(k) or "") for k in ("gist", "shortcut", "core", "insight")}  # never the trap field (it states a misconception)
    src = " ".join(t.values())
    ak, facts, seen = lint.akey(a), [], set()
    lv = 30 if "-12-" in (c.get("chapter_id") or "") else 20
    for field in ("gist", "shortcut", "core", "insight"):
        for sent in re.split(r"(?<=[.!?])\s+", t[field]):
            for cl in re.split(r";\s+|\s+[—–]\s+|,\s+(?:while|whereas|but|so|which)\s+|:\s+", sent.rstrip(".")):
                cl = LEAD.sub("", cl.strip()).rstrip(".,")
                if not cl or cl not in src or not (2 <= len(cl.split()) <= 10) or not f2.tilefit.fits(cl):
                    continue
                k = lint.akey(cl)
                if k in seen or ak in k or any(w in k.split() for w in ak.split() if len(w) > 4) or lint.fact_flags(cl):
                    continue
                if not re.search(r"[A-Za-z]{4,}", cl) or BADSTART.match(cl) or (len(cl.split()) < 3 and not re.search(r"[=→⇌∝<>≈]", cl)):
                    continue
                seen.add(k)
                facts.append({"text": cl, "peek": sent[:120], "type": "other", "source_quote": cl, "source_card_id": c["id"],
                              "level": lv + 5, "level_reason": f"a short statement on the card ({field})"})
            if len(facts) >= 4:
                break
        if len(facts) >= 4:
            break
    if len(facts) < 2:
        return None
    return {"cluster": [c], "set": {"anchor": {"text": a, "why": t["gist"].split(". ")[0][:140]}, "level": lv, "kind": "concept",
                                     "level_reason": "from the card's own fields (P134 NEET code rule)", "fact_pool": facts}}


def _stats():
    return defaultdict(Counter, {"reject": Counter(), "notation": Counter(), "trap_sources": Counter()})


def draft() -> dict:
    """$0 only: screen -> struct_draft -> the factory gates (lint, canon, tile fit) -> to_v1 (ambiguity across anchors), NEET ids."""
    d, out, rep = db(), {}, {}
    for ch, subject in sorted(chapters().items()):
        st = _stats()
        el, skipped = f2.screen(cards(d, ch), subject)
        dr = [x for x in (f2.struct_draft(c, subject) or neet_cut(c, subject) for c in el) if x]
        for x in dr:
            x["set"]["fact_pool"] = [f for f in x["set"]["fact_pool"] if not lint.fact_flags(f["text"])]
        dr = [x for x in dr if len(x["set"]["fact_pool"]) >= 2]
        canon = lint.chapter_canon([x["set"]["anchor"]["text"] for x in dr] + [f["text"] for x in dr for f in x["set"]["fact_pool"]])
        for x in dr:
            for tile in [x["set"]["anchor"]] + x["set"]["fact_pool"]:
                tile["text"] = lint.notation(lint.subject_fix(canon(tile["text"]), subject))[0]
            x["set"]["fact_pool"] = [f for f in x["set"]["fact_pool"] if f2.tilefit.fits(f["text"]) and not lint.fact_flags(f["text"])]
        dr = [x for x in dr if len(x["set"]["fact_pool"]) >= 2 and f2.tilefit.fits(x["set"]["anchor"]["text"]) and not lint.anchor_flags(x["set"]["anchor"]["text"])]
        seen, sets = {}, []
        for x in dr:
            for f in x["set"]["fact_pool"]:
                f["verify"] = {"ok": False, "by": "pending"}
            y = v1.to_v1(ch, x, st, seen, subject=subject)
            if not y:
                continue
            cid = x["cluster"][0]["id"]
            sid = "mf-neet-" + cid  # NEET's own set (the JEE factory's set for the same card is mf-<card>)
            y.update(set_id=sid, exams=["NEET"], factory="p134")
            for i, f in enumerate(y["fact_pool"]):
                f["fact_id"] = f"{sid}.f{i + 1}"
            y["learned_line"] = v1.learned_line(y)
            sets.append(y)
        out[ch] = sets
        rep[ch] = {"subject": subject, "cards": len(el) + len(skipped), "eligible": len(el), "drafted": len(dr), "sets": len(sets), "rejects": dict(st["reject"])}
    (WORK / "drafts.json").write_text(json.dumps(out, ensure_ascii=False))
    (WORK / "draft_report.json").write_text(json.dumps(rep, indent=1))
    return {"chapters": len(rep), "with_sets": sum(1 for r in rep.values() if r["sets"]), "sets": sum(r["sets"] for r in rep.values()),
            "facts": sum(len(x["fact_pool"]) for v in out.values() for x in v)}


def _drafts() -> dict:
    return json.loads((WORK / "drafts.json").read_text())


def _rows(name: str) -> dict:
    out = {}
    for p in sorted(WORK.glob(f"{name}.jsonl")) + sorted(WORK.glob(f"{name}.*.jsonl")):
        for ln in p.open():
            r = json.loads(ln)
            out[r["fact_id"]] = r
    return out


def _append(name: str, rows: list):
    with (WORK / f"{name}.jsonl").open("a") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def judge(run: Run, key: str, sets: list, others: list, cm: dict) -> list:
    body = [{"set_id": x["set_id"], "anchor": x["anchor"]["text"], "facts": [{"fact_id": f["fact_id"], "text": f["text"]} for f in x["fact_pool"]],
             "source_card": ctext(cm[x["source_card_ids"][0]]) if x["source_card_ids"] and x["source_card_ids"][0] in cm else ""}
            for x in sets]
    raw = run.ai("text", *MODEL[key], "Reply with JSON only.", CHECK % (json.dumps(others[:60], ensure_ascii=False), json.dumps(body, ensure_ascii=False)),
                 est=round(EST[key] * len(sets), 4))
    rows = []
    for s in (_json(raw) or {}).get("sets") or []:
        for f in s.get("facts") or [] if isinstance(s, dict) else []:
            if isinstance(f, dict) and isinstance(f.get("ok"), bool):
                rows.append({"fact_id": str(f.get("fact_id")), "ok": f["ok"], "fault": f.get("fault") or "", "why": f.get("why") or "", "model": MODEL[key][1]})
    return rows


def _cm(d, sets) -> dict:
    ids = {i for x in sets for i in x["source_card_ids"]}
    return {c["id"]: c for c in d["witcards"].find({"id": {"$in": list(ids)}}, {"_id": 0})}


def run_sets(key: str, by_ch: dict, name: str, cap: float, tag: str, batch: int = 6) -> int:
    d, run, n = db(), Run(f"{BUCKET}:{tag}", cap, BUCKET), 0
    have = set(_rows(name.split(".")[0]))  # every worker's rows of this pass
    for ch, sets in by_ch.items():
        sets = [x for x in sets if any(f["fact_id"] not in have for f in x["fact_pool"])]
        others = sorted({x["anchor"]["text"] for x in _drafts().get(ch, [])})
        cm = _cm(d, sets)
        for i in range(0, len(sets), batch):
            try:
                rows = judge(run, key, sets[i:i + batch], others, cm)
            except Exception as e:  # noqa: BLE001
                print("stopped:" if "cap" in str(e).lower() else "skipped:", str(e)[:140], flush=True)
                if "cap" in str(e).lower():
                    return n
                continue
            _append(name, rows)
            n += len(rows)
    return n


NEG = {"is": "is not", "are": "are not", "increases": "decreases", "decreases": "increases", "higher": "lower", "lower": "higher", "more": "less",
       "less": "more", "forms": "never forms", "has": "lacks", "have": "lack", "always": "never", "only": "never", "positive": "negative",
       "negative": "positive", "maximum": "minimum", "minimum": "maximum", "inside": "outside", "outside": "inside"}


def _mutate(kind: str, t: str) -> str | None:
    if kind == "wrong_value":
        m = re.search(r"\d+(\.\d+)?", t)
        if not m:
            return None
        v = m.group(0)
        return t[:m.start()] + (str(int(float(v) * 3 + 1)) if "." not in v else str(round(float(v) * 1.7, 2))) + t[m.end():]
    n = re.sub(r"\b(" + "|".join(NEG) + r")\b", lambda mm: NEG[mm.group(1)], t, count=1)
    return n if n != t else None


def calibrate(per: int = 10, rs: int = 134) -> dict:
    """40 known sets as drafted + seeded faults, 10 per kind (wrong_pair, two_fit, wrong_value, unsupported); truth = the seed"""
    dr = _drafts()
    rnd = random.Random(rs)
    chs = sorted(c for c, v in dr.items() if len(v) >= 6)
    rnd.shuffle(chs)
    by_ch, truth = {}, {}
    for k, ch in enumerate(chs[:60]):  # 60 chapters: 20 untouched + 10 of each seeded kind
        xs = [json.loads(json.dumps(x)) for x in dr[ch]]
        rnd.shuffle(xs)
        a, b = xs[0], xs[1]
        kind = ["ok", "wrong_pair", "two_fit", "wrong_value", "unsupported", "ok"][k % 6]
        f = a["fact_pool"][0]
        if kind == "wrong_pair":  # a fact of another set of the chapter, put under this anchor
            f["text"] = b["fact_pool"][0]["text"]
        elif kind == "two_fit":  # this anchor's fact, also put under the most similar other anchor's set (both anchors listed)
            j = max(xs[1:], key=lambda y: len(set(lint.akey(y["anchor"]["text"]).split()) & set(lint.akey(a["anchor"]["text"]).split())))
            j["fact_pool"].append(dict(f, fact_id=j["set_id"] + ".seed"))
            truth[j["set_id"] + ".seed"] = "two_fit"
            by_ch.setdefault(ch, []).append(j)
        elif kind in ("wrong_value", "unsupported"):  # a fact that the mutation really changes (else it is no fault at all)
            pick = next(((y, g, t) for y in xs for g in y["fact_pool"] for t in [_mutate(kind, g["text"])] if t), None)
            if not pick:
                continue
            a, f, f["text"] = pick[0], pick[1], pick[2]
        f["fact_id"] = a["set_id"] + ".c0"
        truth[f["fact_id"]] = kind if kind not in ("two_fit",) else "ok"
        by_ch.setdefault(ch, []).append(a)
    seeded = Counter(v for v in truth.values() if v != "ok")
    print("seeds", dict(seeded), "ok", sum(v == "ok" for v in truth.values()), flush=True)
    run_sets("flash", by_ch, "cal2", 1.0, "cal2")
    got = _rows("cal2")
    res = {"by_kind": {k: f"{sum(1 for i, t in truth.items() if t == k and i in got and not got[i]['ok'])}/{sum(1 for i, t in truth.items() if t == k and i in got)}" for k in seeded},
           "good_flagged": f"{sum(1 for i, t in truth.items() if t == 'ok' and i in got and not got[i]['ok'])}/{sum(1 for i, t in truth.items() if t == 'ok' and i in got)}"}
    s = [i for i, t in truth.items() if t != "ok" and i in got]
    res["catch_rate"] = round(sum(1 for i in s if not got[i]["ok"]) / max(1, len(s)), 3)
    (WORK / "cal.result.json").write_text(json.dumps(res, indent=1))
    return res


def check(wk: int = 0, nw: int = 1) -> int:
    dr = _drafts()
    chs = sorted(dr)[wk::nw]
    return run_sets("flash", {c: dr[c] for c in chs}, f"flash.{wk}", 2.2, f"flash{wk}")


def pro(wk: int = 0, nw: int = 1) -> int:
    """Pro re-judges every set with a Flash flag + a 10 % random probe of all-pass sets"""
    dr, fl = _drafts(), _rows("flash")
    rnd = random.Random(1340)
    pick = {}
    for ch, xs in dr.items():
        for x in xs:
            bad = [f for f in x["fact_pool"] if not (fl.get(f["fact_id"]) or {"ok": False})["ok"]]
            if bad:  # Pro sees only the flagged facts of the set (they are what it decides)
                pick.setdefault(ch, []).append(dict(x, fact_pool=bad))
            elif rnd.random() < 0.10:  # the probe: a whole all-pass set
                pick.setdefault(ch, []).append(x)
    pick = {c: pick[c] for c in sorted(pick)[wk::nw]}
    print("pro sets", sum(len(v) for v in pick.values()), flush=True)
    return run_sets("pro", pick, f"pro.{wk}", round(5.2 / nw, 2), f"pro{wk}", batch=10)  # the bucket ($12) also guards


def verdict(f: dict, fl: dict, pr: dict) -> tuple[bool, str]:
    a, b = fl.get(f["fact_id"]), pr.get(f["fact_id"])
    if b is not None:  # Pro has the last word when it judged the fact
        return b["ok"], "" if b["ok"] else f"pro {b['fault']}: {b['why']}"
    if a is None:
        return False, "unchecked"
    return a["ok"], "" if a["ok"] else f"flash {a['fault']}: {a['why']}"


SIDE = "match_neet_p134_log"


def stage() -> dict:
    """facts that pass -> verify ok; a set with >= 2 passing facts goes through the JEE importer's gates as published (portal OFF);
    the rest is stored as status 'quarantined' with its reasons (kept, never deleted)."""
    d, dr, fl, pr = db(), _drafts(), _rows("flash"), _rows("pro")
    at = datetime.now(timezone.utc).isoformat()
    good, bad, qf, side = [], [], 0, []
    for ch, xs in dr.items():
        for x in xs:
            keep = []
            for f in x["fact_pool"]:
                ok, why = verdict(f, fl, pr)
                if ok:
                    f["verify"] = {"ok": True, "by": (pr.get(f["fact_id"]) or fl[f["fact_id"]])["model"], "at": at}
                    keep.append(f)
                else:
                    qf += 1
                    x.setdefault("quarantined_facts", []).append({"fact_id": f["fact_id"], "text": f["text"], "why": why})
            x["fact_pool"] = keep
            for i, f in enumerate(keep):
                f["fact_id"] = f"{x['set_id']}.f{i + 1}"
            side.append({"set_id": x["set_id"], "chapter_id": ch, "release": REL, "factory": x.pop("factory", None),
                         "quarantined_facts": x.pop("quarantined_facts", []),
                         "traps": {f["fact_id"]: f.pop("_trap", None) for f in x["fact_pool"]}})
            for f in x["fact_pool"]:
                f.pop("_trap", None)
            (good if len(keep) >= 2 else bad).append(x)
    for y in side:  # provenance + quarantined facts kept beside the schema-strict set docs
        d[SIDE].replace_one({"set_id": y["set_id"]}, y, upsert=True)
    rep = importer.import_batch(good, "mf", db=d, batch_id=REL, reason=REL) if good else {"imported": 0, "rejected": []}
    rej = {r["set_id"]: r["reasons"] for r in rep.get("rejected") or []}
    for x in bad + [x for x in good if x["set_id"] in rej]:
        x.update(status="quarantined", quarantine={"at": at, "release": REL, "why": rej.get(x["set_id"]) or ["under 2 checked facts"]})
        d[SETS].replace_one({"set_id": x["set_id"]}, x, upsert=True)
    log = {"release": REL, "at": at, "published": [x["set_id"] for x in good if x["set_id"] not in rej],
           "quarantined": [x["set_id"] for x in bad] + list(rej), "facts_quarantined": qf}
    (WORK / "release.json").write_text(json.dumps(log, indent=1))
    return {"published": len(log["published"]), "quarantined_sets": len(log["quarantined"]), "facts_quarantined": qf}


INVIS = re.compile("[\u00ad\u200b\u200c\u200d\u2060\ufeff]")
_STOP = set("which their there these those about other within between during after before under where while being using based".split())


def _tok(t: str) -> set:
    return {w for w in re.findall(r"[a-z]{5,}", t.lower()) if w not in _STOP}


def guard() -> dict:
    """$0 post-pass after the Pro probe (which found Flash misses: soft-hyphen artefacts, facts that also fit another anchor):
    strip invisible characters from tile text, and quarantine any live fact whose content words name another anchor of the
    same chapter (two-fit risk in a round). A set left with < 2 facts is quarantined. Kept in the side log, never deleted."""
    d = db()
    log = json.loads((WORK / "release.json").read_text())
    at = datetime.now(timezone.utc).isoformat()
    by: dict = {}
    for x in d[SETS].find({"set_id": {"$in": log["published"]}, "status": "published"}, {"_id": 0}):
        by.setdefault(x["chapter_id"], []).append(x)
    out = {"invisible_fixed": 0, "two_fit_facts": 0, "sets_quarantined": 0}
    for ch, xs in by.items():
        for x in xs:
            for o in [x["anchor"]] + x["fact_pool"]:
                for k in ("text", "peek"):
                    if isinstance(o.get(k), str) and INVIS.search(o[k]):
                        o[k] = INVIS.sub("", o[k])
                        out["invisible_fixed"] += 1
        for x in xs:
            others = [_tok(y["anchor"]["text"]) for y in xs if y is not x]
            keep, drop = [], []
            for f in x["fact_pool"]:
                (drop if any(o & _tok(f["text"]) for o in others) else keep).append(f)
            if drop:
                out["two_fit_facts"] += len(drop)
                d[SIDE].update_one({"set_id": x["set_id"]}, {"$push": {"quarantined_facts": {"$each": [
                    {"fact_id": f["fact_id"], "text": f["text"], "why": "guard two_fit: names another anchor of the chapter"} for f in drop]}}})
            for i, f in enumerate(keep):
                f["fact_id"] = f"{x['set_id']}.f{i + 1}"
            x["fact_pool"] = keep
            if len(keep) < 2:
                x.update(status="quarantined", quarantine={"at": at, "release": REL, "why": ["guard: under 2 facts after two-fit guard"]})
                log["published"].remove(x["set_id"])
                log["quarantined"].append(x["set_id"])
                out["sets_quarantined"] += 1
            d[SETS].replace_one({"set_id": x["set_id"]}, x)
        refresh_chapter(d, ch)
    log["guard"] = dict(out, at=at)
    (WORK / "release.json").write_text(json.dumps(log, indent=1))
    return out


SNAP = WORK / "chapters_published.json"


def _flip(to: str, frm: str) -> int:
    """revert / reapply. The published-state chapter docs are snapshotted on revert; on reapply a chapter whose rebuilt hash equals
    its snapshot gets the snapshot doc back (same updated_at), so revert -> reapply leaves the release files ALL EQUAL."""
    d = db()
    log = json.loads((WORK / "release.json").read_text())
    if to == "retired":
        SNAP.write_text(json_util.dumps(list(d[CHAPTERS].find({"chapter_id": {"$regex": "^neet-"}}, {"_id": 0}))))
    n = d[SETS].update_many({"set_id": {"$in": log["published"]}, "status": frm}, {"$set": {"status": to, "retire_reason": None if to == "published" else f"{REL} revert"}}).modified_count
    snap = {c["chapter_id"]: c for c in json_util.loads(SNAP.read_text())} if to == "published" and SNAP.exists() else {}
    for ch in {x["chapter_id"] for x in d[SETS].find({"set_id": {"$in": log["published"]}}, {"chapter_id": 1})}:
        refresh_chapter(d, ch)
        old = snap.get(ch)
        if old and (d[CHAPTERS].find_one({"chapter_id": ch}, {"content_hash": 1}) or {}).get("content_hash") == old.get("content_hash"):
            d[CHAPTERS].replace_one({"chapter_id": ch}, old)
    return n


def stats() -> dict:
    d, chs = db(), chapters()
    live = Counter(x["chapter_id"] for x in d[SETS].find({"chapter_id": {"$in": list(chs)}, "status": "published"}, {"chapter_id": 1}))
    by = Counter(chs[c] for c in chs if live[c] >= 6)
    return {"chapters": len(chs), "with_6_sets": sum(by.values()), "coverage_pct": round(100 * sum(by.values()) / len(chs), 1), "by_subject": dict(by),
            "sets_live": sum(live.values()), "quarantined": d[SETS].count_documents({"chapter_id": {"$in": list(chs)}, "status": "quarantined"}),
            "spent": round(Run.spent_bucket(BUCKET), 4)}


if __name__ == "__main__":
    a = sys.argv[1:]
    w = (int(a[a.index("--worker") + 1]), int(a[a.index("--of") + 1])) if "--worker" in a else (0, 1)
    f = {"draft": draft, "calibrate": calibrate, "check": lambda: check(*w), "pro": lambda: pro(*w), "stage": stage, "guard": guard, "stats": stats,
         "revert": lambda: _flip("retired", "published"), "reapply": lambda: _flip("published", "retired")}[a[0]]
    print(json.dumps(f(), default=str))
