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


# Phase 136 (root, iteration_147): NEET Match is NCERT-only. A card marked "Beyond NCERT" (the PYQ cards) never feeds a set.
BEYOND = re.compile(r"beyond\s+ncert", re.I)


PRE = re.compile(r"pre-20\d\d", re.I)  # root (31 Dec): NEET follows the rationalised NCERT (2023-24 on)
LAB = re.compile(r"lab\s+manual", re.I)
PRACTICAL = ("experimental-skills", "principles-related-to-practical-chemistry")  # NEET's practical units


def ncert_only(c: dict, ch: str | None = None) -> bool:
    """a card a NEET set may come from: NCERT, the rationalised edition (an old-edition card needs a manual check, so the
    writer never takes one), and a lab-manual card only for the NEET practical units."""
    n = str(c.get("ncert") or "")
    ch = ch or next((x for x in (c.get("links") or []) if str(x).startswith("neet-")), "")
    return not BEYOND.search(n) and not PRE.search(n) and not (LAB.search(n) and not any(p in ch for p in PRACTICAL))


def cards(d, ch: str) -> list:
    return [c for c in d["witcards"].find({"links": ch, "exams": "NEET", "hidden": {"$ne": True}, "alias_of": {"$in": [None, ""]}}, {"_id": 0})
            if not check_witcard(c) and not c.get("not_in_neet")]  # P139 (REQ-13907): NEET-plus cards inside the NMC 2026 syllabus are
    # allowed (the retired P136 rule was ncert_only); the tile check at import keeps N/B tiles only and tags B sets Beyond NCERT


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


# --- P134 fix (root, iteration_139: 9/40 faulty): $0 tile/anchor guards + a chapter-wide Pro two-fit pass -------------------
LEAD = re.compile(r"^(is|are|was|were|be|been|has|have|had|can|could|may|might|must|should|will|would|does|do|did|fails?|explains?|where|"
                  r"which|who|whom|whose|what|when|while|whereas|that|this|these|those|it|its|they|them|their|there|here|the first|the second|"
                  r"the same|the other|the rest|like|and|or|but|so|because|since|as|than|then|also|only|both|either|neither|not|no|unlike|"
                  r"shows?|gives?|makes?|results?|remains?|becomes?|depends?|occurs?|means?|refers?|helps?|allows?|causes?|leads?|"
                  r"involves?|uses?|acts?|works?|takes?|requires?|contains?|consists?|includes?|produces?|converts?|increases?|decreases?|"
                  r"stays?|keeps?|lies|lie|goes|go|comes?|gets?|turns?|moves?|happens?|applies|apply|holds?|stands?|plays?|differs?|"
                  r"varies|vary|depending|due|based|used|called|known|found|seen|given|made|formed|taken|via|from|into|onto|in|on|at|by|"
                  r"for|of|to|with|without|about|after|before|during|under|over|between|among|against|per|first|second|third|finally|next|now|"
                  r"conversely|however|thus|hence|therefore|instead|similarly|likewise|meanwhile|otherwise|together|yet|still|even|just|"
                  r"always|never|often|usually|typically|generally|mostly|one|two|three|four|some|many|most|all|each|every|another|other|"
                  r"such|same|more|less|much|very|too|simply|basically|essentially|i\.e|e\.g|ok|yes)\b", re.I)
ANALOGY = re.compile(r"\b(is|are)?\s*like\b|\bresembl\w*|\banalog\w*|\bjust as\b|\bthink of\b", re.I)
GENERIC = set("""criteria synthesis separation distribution classification structure function functions types type properties property process
processes mechanism definition definitions examples example applications application uses use importance significance characteristics
features advantages disadvantages limitations factors causes effects steps stages phases methods method measurement comparison difference
differences summary overview introduction conclusion formation production preparation reactions reaction regulation control transport
conservation exceptions exception trends trend rules rule laws law theory model concept basics key note tips case analysis variation
variations composition origin evolution development growth nature role location occurrence isolation purification extraction identification
detection estimation calculation derivation graph graphs units unit dimensions equation equations formula formulae principle principles
interpretation nomenclature naming isomerism stability energy relation relationship relationships diagram cycle components parts
organisation organization mode modes pathway pathways interaction interactions response responses behaviour behavior sources source
products product requirements conditions condition limits range scale order level levels categories category groups group forms form
modification modifications adaptation adaptations""".split())
CW_STOP = set("the a an of to in on at by for and or with from as is are was were be been it its this that these those which who than then "
              "into onto per via not no only also both each such can may".split())


def _content_words(t: str) -> list:
    return [w for w in re.findall(r"[A-Za-z][A-Za-z'-]{2,}", t) if w.lower() not in CW_STOP]


def tile_fault(t: str, lead: re.Pattern | None = None) -> str:
    """P134 guard2 tile rules. lead: the lead-word rule to use (P134b passes root's writer-prompt list, which allows a capitalised
    verb-led tile such as "Produces 2 ATP net per glucose")."""
    t0 = t.strip().lstrip("'\"“‘(")
    first = (t0.split() or [""])[0]
    if (lead or LEAD).match(t0):
        return "starts with a verb/connective/pronoun"
    if first[:1].islower() and not re.search(r"[A-Z0-9=+→⁺⁻₀-₉^/·()]", first):
        return "no subject noun (lowercase lead word)"
    m = ANALOGY.search(t0)
    if m and len(_content_words(t0[:m.start()])) < 2:
        return "analogy fragment without what is compared"
    formula = bool(re.search(r"[=∝→⇌]", t0))
    if len(_content_words(t0)) < (1 if formula else 3):
        return "too few content words"
    return ""


def anchor_fault(a: str, chapter_title: str) -> str:
    ws = re.findall(r"[A-Za-z]+", a)
    if len(ws) == 1 and ws[0].lower() in GENERIC:
        return "generic single-word anchor"
    if ws and all(w.lower() in GENERIC or w.lower() in CW_STOP for w in ws):
        return "generic anchor"
    return ""


def _quarantine(d, x: dict, why: str, at: str, log: dict):
    x.update(status="quarantined", quarantine={"at": at, "release": REL, "why": [why]})
    d[SETS].replace_one({"set_id": x["set_id"]}, x)
    if x["set_id"] in log["published"]:
        log["published"].remove(x["set_id"])
        log["quarantined"].append(x["set_id"])


def _drop_facts(d, x: dict, drop: list, why_of) -> None:
    d[SIDE].update_one({"set_id": x["set_id"]}, {"$push": {"quarantined_facts": {"$each": [
        {"fact_id": f["fact_id"], "text": f["text"], "why": why_of(f)} for f in drop]}}})
    ids = {f["fact_id"] for f in drop}
    keep = [f for f in x["fact_pool"] if f["fact_id"] not in ids]
    for i, f in enumerate(keep):
        f["fact_id"] = f"{x['set_id']}.f{i + 1}"
    x["fact_pool"] = keep


def _live(d, log) -> dict:
    by: dict = {}
    for x in d[SETS].find({"set_id": {"$in": log["published"]}, "status": "published"}, {"_id": 0}):
        by.setdefault(x["chapter_id"], []).append(x)
    return by


def guard2() -> dict:
    """$0 guards on ALL live NEET facts/anchors (root's list). Failures are quarantined (side log), sets < 2 facts quarantined."""
    d = db()
    log = json.loads((WORK / "release.json").read_text())
    at, out, titles = datetime.now(timezone.utc).isoformat(), Counter(), {k: v.get("title", "") for k, v in syllabus_chapters().items()}
    for ch, xs in _live(d, log).items():
        for x in xs:
            af = anchor_fault(x["anchor"]["text"], titles.get(ch, ""))
            if af:
                _quarantine(d, x, f"guard2 anchor: {af}", at, log)
                out["sets_vague_anchor"] += 1
                continue
            bad = {f["fact_id"]: tile_fault(f["text"]) for f in x["fact_pool"]}
            drop = [f for f in x["fact_pool"] if bad[f["fact_id"]]]
            for f in drop:
                out["fact: " + bad[f["fact_id"]]] += 1
            if drop:
                _drop_facts(d, x, drop, lambda f: "guard2 tile: " + bad[f["fact_id"]])
            if len(x["fact_pool"]) < 2:
                _quarantine(d, x, "guard2: under 2 facts", at, log)
                out["sets_under_2"] += 1
            else:
                d[SETS].replace_one({"set_id": x["set_id"]}, x)
        refresh_chapter(d, ch)
    log["guard2"] = dict(out, at=at)
    (WORK / "release.json").write_text(json.dumps(log, indent=1))
    return dict(out)


BUCKET2 = "launch-neet-match-2"
CHECK2 = """You are the final reviewer of NEET UG "Match" sets. In a round, the tiles of SEVERAL sets of the same chapter are mixed and the
student must drag each fact tile onto the ONE anchor it belongs to. Be strict: a NEET student must never meet an unfair or wrong tile.
For EVERY fact return ok=false with a fault when ANY of these holds:
- "two_fit": a well-prepared student could reasonably match it to ANY other anchor in the ALL ANCHORS list (name that anchor in why);
- "fragment": it does not read as a complete, self-contained statement (missing subject, dangling clause, needs the card to make sense);
- "wrong": false, imprecise or weakly phrased science versus NCERT, or not supported by its source card;
- "wrong_pair": it does not belong to its own anchor;
- "notation": broken symbols/units.
Also judge each ANCHOR: anchor_ok=false when it is vague/generic (e.g. "Criteria", "Synthesis") or would not identify one clear idea.
Return JSON: {"sets": [{"set_id": "...", "anchor_ok": true|false, "facts": [{"fact_id": "...", "ok": true|false, "fault": "", "why": "<= 15 words"}]}]}

ALL ANCHORS IN THIS CHAPTER (every set that can share a round): %s

SETS:
%s"""


def judge2(run: Run, sets: list, anchors: list, cm: dict) -> list:
    body = [{"set_id": x["set_id"], "anchor": x["anchor"]["text"], "facts": [{"fact_id": f["fact_id"], "text": f["text"]} for f in x["fact_pool"]],
             "source_card": ctext(cm[x["source_card_ids"][0]]) if x["source_card_ids"] and x["source_card_ids"][0] in cm else ""}
            for x in sets]
    raw = run.ai("text", *MODEL["pro"], "Reply with JSON only.", CHECK2 % (json.dumps(anchors, ensure_ascii=False), json.dumps(body, ensure_ascii=False)),
                 est=round(0.012 * len(sets), 4))
    rows, want = [], {x["set_id"]: {f["fact_id"] for f in x["fact_pool"]} for x in sets}
    for s in (_json(raw) or {}).get("sets") or []:
        if not isinstance(s, dict) or s.get("set_id") not in want or not isinstance(s.get("anchor_ok"), bool):
            continue
        fs = {str(f.get("fact_id")): f for f in s.get("facts") or [] if isinstance(f, dict) and isinstance(f.get("ok"), bool)}
        if set(fs) != want[s["set_id"]]:
            continue  # partial answer: the set stays unchecked
        rows.append({"set_id": s["set_id"], "anchor_ok": s["anchor_ok"], "model": MODEL["pro"][1],
                     "facts": [{"fact_id": k, "ok": v["ok"], "fault": v.get("fault") or "", "why": v.get("why") or ""} for k, v in fs.items()]})
    return rows


def pro2(wk: int = 0, nw: int = 1, cap: float = 1.45, batch: int = 6) -> int:
    """chapter-wide Pro two-fit pass over every live NEET set (root: +$6 bucket neet-match-2). Rows: work/pro2.<wk>.jsonl per set."""
    d, run, n = db(), Run(f"{BUCKET2}:pro2-{wk}", cap, BUCKET2), 0
    log = json.loads((WORK / "release.json").read_text())
    have = {r["set_id"] for f in WORK.glob("pro2*.jsonl") for r in map(json.loads, f.read_text().splitlines()) if r}
    for i, (ch, xs) in enumerate(sorted(_live(d, log).items())):
        if i % nw != wk:
            continue
        anchors = sorted(x["anchor"]["text"] for x in xs)
        todo = [x for x in xs if x["set_id"] not in have]
        cm = _cm(d, todo)
        for j in range(0, len(todo), batch):
            try:
                rows = judge2(run, todo[j:j + batch], anchors, cm)
            except Exception as e:  # noqa: BLE001
                print("stopped:" if "cap" in str(e).lower() else "skipped:", str(e)[:140], flush=True)
                if "cap" in str(e).lower():
                    return n
                continue
            with open(WORK / f"pro2.{wk}.jsonl", "a") as fh:
                fh.writelines(json.dumps(r) + "\n" for r in rows)
            n += len(rows)
    return n


def apply2() -> dict:
    """apply the chapter-wide Pro verdicts: failed facts quarantined, vague anchors / sets < 2 facts quarantined, and any live set
    without a complete Pro verdict quarantined (root: never serve unchecked)."""
    d = db()
    log = json.loads((WORK / "release.json").read_text())
    pr = {r["set_id"]: r for f in sorted(WORK.glob("pro2*.jsonl")) for r in map(json.loads, f.read_text().splitlines()) if r}
    for f3 in sorted(WORK.glob("pro3*.jsonl")):  # the calibrated fragment re-check overrides pro2's fragment verdicts
        for r3 in map(json.loads, f3.read_text().splitlines()):
            if r3 and r3["set_id"] in pr:
                v3 = {f["fact_id"]: f for f in r3["facts"]}
                pr[r3["set_id"]]["facts"] = [v3.get(f["fact_id"], f) if f["fault"] == "fragment" else f for f in pr[r3["set_id"]]["facts"]]
    at, out = datetime.now(timezone.utc).isoformat(), Counter()
    for ch, xs in _live(d, log).items():
        for x in xs:
            r = pr.get(x["set_id"])
            ids = {f["fact_id"] for f in x["fact_pool"]}
            if not r or {f["fact_id"] for f in r["facts"]} != ids:
                _quarantine(d, x, "pro2: unchecked (no complete chapter-wide verdict)", at, log)
                out["sets_unchecked"] += 1
                continue
            if not r["anchor_ok"]:
                _quarantine(d, x, "pro2 anchor: vague/generic", at, log)
                out["sets_vague_anchor"] += 1
                continue
            v = {f["fact_id"]: f for f in r["facts"]}
            drop = [f for f in x["fact_pool"] if not v[f["fact_id"]]["ok"]]
            for f in drop:
                out["fact: " + (v[f["fact_id"]]["fault"] or "fail")] += 1
            for f in x["fact_pool"]:
                f["verify"] = dict(f.get("verify") or {}, pro2={"ok": v[f["fact_id"]]["ok"], "model": r["model"], "at": at})
            if drop:
                _drop_facts(d, x, drop, lambda f: f"pro2 {v[f['fact_id']]['fault']}: {v[f['fact_id']]['why']}")
            if len(x["fact_pool"]) < 2:
                _quarantine(d, x, "pro2: under 2 facts", at, log)
                out["sets_under_2"] += 1
            else:
                d[SETS].replace_one({"set_id": x["set_id"]}, x)
                out["sets_kept"] += 1
        refresh_chapter(d, ch)
    log["pro2"] = dict(out, at=at)
    (WORK / "release.json").write_text(json.dumps(log, indent=1))
    return dict(out)


FRAG2 = """You re-check "fragment" flags on NEET UG Match tiles. Match tiles are deliberately SHORT. These forms are COMPLETE and fine:
"Term = meaning", "X → Y", "A: B", a formula or equation with its symbols, a short clause with its own subject ("Mitochondria make ATP").
Mark fault "fragment" ONLY when the tile has no subject of its own (it starts mid-sentence: "is like a light bulb", "has the same carbon
count", "where it is and how it is governed", "are 'different' families"), dangles unfinished, or cannot be understood without its card.
Also mark "two_fit" if a well-prepared student could match it to ANY other anchor in ALL ANCHORS, "wrong" if false/imprecise vs NCERT
or its card, "wrong_pair" if it does not belong to its anchor. Otherwise ok=true.
Return JSON: {"sets": [{"set_id": "...", "facts": [{"fact_id": "...", "ok": true|false, "fault": "", "why": "<= 15 words"}]}]}

ALL ANCHORS IN THIS CHAPTER: %s

SETS:
%s"""
CAL3 = {"good": ["Autosomes = 22 pairs", "1 Newton = 10⁵ dynes", "mRNA = Message (Code)", "Half barb = 1 electron", "Vessels = Perforated plates",
                 "Electron gainer = negative ion", "R = V / I", "Glycolysis occurs in the cytoplasm"],
        "bad": ["is like a light bulb", "has the same carbon count", "where it is and how it is governed", "are 'different' families"]}


def judge3(run: Run, sets: list, anchors: list, cm: dict) -> list:
    body = [{"set_id": x["set_id"], "anchor": x["anchor"]["text"], "facts": [{"fact_id": f["fact_id"], "text": f["text"]} for f in x["fact_pool"]],
             "source_card": ctext(cm[x["source_card_ids"][0]]) if x["source_card_ids"] and x["source_card_ids"][0] in cm else ""}
            for x in sets]
    raw = run.ai("text", *MODEL["pro"], "Reply with JSON only.", FRAG2 % (json.dumps(anchors, ensure_ascii=False), json.dumps(body, ensure_ascii=False)),
                 est=round(0.012 * len(sets), 4))
    want = {x["set_id"]: {f["fact_id"] for f in x["fact_pool"]} for x in sets}
    out = {}
    for s in (_json(raw) or {}).get("sets") or []:
        if isinstance(s, dict) and s.get("set_id") in want:
            fs = {str(f.get("fact_id")): f for f in s.get("facts") or [] if isinstance(f, dict) and isinstance(f.get("ok"), bool)}
            if set(fs) == want[s["set_id"]]:
                out[s["set_id"]] = fs
    return out


def calibrate3() -> dict:
    """the re-check prompt must flag root's 4 fragments and pass 8 well-formed short tiles before it judges anything."""
    run = Run(f"{BUCKET2}:cal3", 0.2, BUCKET2)
    fp = [{"fact_id": f"g{i}", "text": t} for i, t in enumerate(CAL3["good"])] + [{"fact_id": f"b{i}", "text": t} for i, t in enumerate(CAL3["bad"])]
    x = {"set_id": "cal3", "anchor": {"text": "Mixed NEET terms (calibration)"}, "fact_pool": fp, "source_card_ids": []}
    r = judge3(run, [x], ["Mixed NEET terms (calibration)"], {}).get("cal3") or {}
    res = {"good_passed": sum(1 for i in range(8) if r.get(f"g{i}", {}).get("ok") or r.get(f"g{i}", {}).get("fault") in ("two_fit", "wrong_pair")),
           "bad_flagged": sum(1 for i in range(4) if r.get(f"b{i}", {}).get("ok") is False), "rows": r}
    (WORK / "cal3.json").write_text(json.dumps(res, indent=1, default=str))
    return {k: v for k, v in res.items() if k != "rows"}


def pro3(wk: int = 0, nw: int = 1, cap: float = 0.7, batch: int = 6) -> int:
    """re-judge only the sets with a pro2 "fragment" flag (the pro2 prompt also failed well-formed short tiles such as equations)."""
    d, run, n = db(), Run(f"{BUCKET2}:pro3-{wk}", cap, BUCKET2), 0
    log = json.loads((WORK / "release.json").read_text())
    pr = {r["set_id"]: r for f in sorted(WORK.glob("pro2*.jsonl")) for r in map(json.loads, f.read_text().splitlines()) if r}
    have = {r["set_id"] for f in WORK.glob("pro3*.jsonl") for r in map(json.loads, f.read_text().splitlines()) if r}
    for i, (ch, xs) in enumerate(sorted(_live(d, log).items())):
        if i % nw != wk:
            continue
        anchors = sorted(x["anchor"]["text"] for x in xs)
        todo = []
        for x in xs:
            r = pr.get(x["set_id"])
            if not r or not r["anchor_ok"] or x["set_id"] in have:
                continue
            frag = [f["fact_id"] for f in r["facts"] if not f["ok"] and f["fault"] == "fragment"]
            if frag and sum(1 for f in r["facts"] if f["ok"] or f["fault"] == "fragment") >= 2:
                todo.append(dict(x, fact_pool=[f for f in x["fact_pool"] if f["fact_id"] in frag]))
        cm = _cm(d, todo)
        for j in range(0, len(todo), batch):
            try:
                got = judge3(run, todo[j:j + batch], anchors, cm)
            except Exception as e:  # noqa: BLE001
                print("stopped:" if "cap" in str(e).lower() else "skipped:", str(e)[:140], flush=True)
                if "cap" in str(e).lower():
                    return n
                continue
            with open(WORK / f"pro3.{wk}.jsonl", "a") as fh:
                fh.writelines(json.dumps({"set_id": k, "model": MODEL["pro"][1], "facts": [
                    {"fact_id": a, "ok": b["ok"], "fault": b.get("fault") or "", "why": b.get("why") or ""} for a, b in v.items()]}) + "\n" for k, v in got.items())
            n += len(got)
    return n


FINAL = """You are a strict NEET UG content reviewer sampling live "Match" sets. In a round, tiles of several sets of this chapter are
mixed and each tile must be dragged onto its ONE anchor. Fail a FACT when: it also fits another anchor in ALL ANCHORS ("two_fit"); it is
a subject-less or context-dependent fragment a student cannot understand alone ("fragment"); it is vague, weak or imprecise science
("weak"); it is false versus NCERT or its card ("wrong"); it does not belong to its anchor ("wrong_pair"). Fail the ANCHOR when it is
vague or generic. Short "Term = meaning" tiles and formulas are fine when they are precise and specific to their anchor.
Return JSON: {"sets": [{"set_id": "...", "anchor_ok": true|false, "facts": [{"fact_id": "...", "ok": true|false, "fault": "", "why": "<= 12 words"}]}]}

ALL ANCHORS IN THIS CHAPTER: %s

SETS:
%s"""


def final4(wk: int = 0, nw: int = 1, cap: float = 0.5, batch: int = 8) -> int:
    """last reviewer-style pass over the sets still live after apply2; apply with apply4 (unchecked -> quarantined)."""
    global CHECK2
    d, run, n = db(), Run(f"{BUCKET2}:final4-{wk}", cap, BUCKET2), 0
    log = json.loads((WORK / "release.json").read_text())
    have = {r["set_id"] for f in WORK.glob("final4*.jsonl") for r in map(json.loads, f.read_text().splitlines()) if r}
    keep, CHECK2 = CHECK2, FINAL
    try:
        for i, (ch, xs) in enumerate(sorted(_live(d, log).items())):
            if i % nw != wk:
                continue
            anchors = sorted(x["anchor"]["text"] for x in xs)
            todo = [x for x in xs if x["set_id"] not in have]
            cm = _cm(d, todo)
            for j in range(0, len(todo), batch):
                try:
                    rows = judge2(run, todo[j:j + batch], anchors, cm)
                except Exception as e:  # noqa: BLE001
                    print("stopped:" if "cap" in str(e).lower() else "skipped:", str(e)[:140], flush=True)
                    if "cap" in str(e).lower():
                        return n
                    continue
                with open(WORK / f"final4.{wk}.jsonl", "a") as fh:
                    fh.writelines(json.dumps(r) + "\n" for r in rows)
                n += len(rows)
    finally:
        CHECK2 = keep
    return n


def apply4() -> dict:
    d = db()
    log = json.loads((WORK / "release.json").read_text())
    pr = {r["set_id"]: r for f in sorted(WORK.glob("final4*.jsonl")) for r in map(json.loads, f.read_text().splitlines()) if r}
    at, out = datetime.now(timezone.utc).isoformat(), Counter()
    for ch, xs in _live(d, log).items():
        for x in xs:
            r = pr.get(x["set_id"])
            if not r or {f["fact_id"] for f in r["facts"]} != {f["fact_id"] for f in x["fact_pool"]}:
                _quarantine(d, x, "final4: unchecked", at, log)
                out["sets_unchecked"] += 1
                continue
            if not r["anchor_ok"]:
                _quarantine(d, x, "final4 anchor: vague/generic", at, log)
                out["sets_vague_anchor"] += 1
                continue
            v = {f["fact_id"]: f for f in r["facts"]}
            drop = [f for f in x["fact_pool"] if not v[f["fact_id"]]["ok"]]
            for f in drop:
                out["fact: " + (v[f["fact_id"]]["fault"] or "fail")] += 1
            for f in x["fact_pool"]:
                f["verify"] = dict(f.get("verify") or {}, final4={"ok": v[f["fact_id"]]["ok"], "model": r["model"], "at": at})
            if drop:
                _drop_facts(d, x, drop, lambda f: f"final4 {v[f['fact_id']]['fault']}: {v[f['fact_id']]['why']}")
            if len(x["fact_pool"]) < 2:
                _quarantine(d, x, "final4: under 2 facts", at, log)
                out["sets_under_2"] += 1
            else:
                d[SETS].replace_one({"set_id": x["set_id"]}, x)
                out["sets_kept"] += 1
        refresh_chapter(d, ch)
    log["final4"] = dict(out, at=at)
    (WORK / "release.json").write_text(json.dumps(log, indent=1))
    return dict(out)


def coverage(out: Path | None = None, phase: str = "134") -> str:
    """phase134/coverage.md: live NEET sets per level band per chapter; "Coming soon" below the round minimum (cap_for(1) x 3 = 9,
    the W12 playable minimum; P134's coverage target counts chapters with >= 6)."""
    from features.match.ceiling import MIN_SETS_PER_CAP
    from features.match.engine.core import cap_for
    d, need = db(), cap_for(1) * MIN_SETS_PER_CAP
    rows, soon, six = [], 0, 0
    for ch, subj in sorted(chapters().items(), key=lambda kv: (kv[1], kv[0])):
        lv = [x["level"] for x in d[SETS].find({"chapter_id": ch, "status": "published"}, {"level": 1})]
        c = d[CHAPTERS].find_one({"chapter_id": ch}, {"content_ceiling": 1}) or {}
        b = [sum(1 for v in lv if lo <= v <= hi) for lo, hi in ((1, 30), (31, 70), (71, 100))]
        soon += len(lv) < need
        six += len(lv) >= 6
        rows.append(f"| {subj} | {ch} | {len(lv)} | {b[0]} | {b[1]} | {b[2]} | {c.get('content_ceiling') or '-'} | "
                    f"{'Coming soon' if len(lv) < need else 'playable'} |")
    head = (f"# Phase {phase} NEET Match coverage (generated by `python -m features.match.neet{phase} coverage`)\n\n"
            f"Round minimum = cap_for(1) x MIN_SETS_PER_CAP = {need} live sets (below it the chapter is marked Coming soon). "
            f"Chapters with >= 6 live sets: {six}/{len(rows)} ({round(100 * six / len(rows), 1)} %). "
            f"Chapters at/above the round minimum: {len(rows) - soon}/{len(rows)}. Portal OFF: students see none of this yet.\n\n"
            "| Subject | Chapter | Live sets | L1-30 | L31-70 | L71-100 | Content ceiling | Status |\n|---|---|---|---|---|---|---|---|\n")
    (out or WORK.parent / "coverage.md").write_text(head + "\n".join(rows) + "\n")
    return f"{six}/{len(rows)} >=6, {len(rows) - soon} playable"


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
            "spent": round(Run.spent_bucket(BUCKET), 4), "spent_2": round(Run.spent_bucket(BUCKET2), 4)}


if __name__ == "__main__":
    a = sys.argv[1:]
    w = (int(a[a.index("--worker") + 1]), int(a[a.index("--of") + 1])) if "--worker" in a else (0, 1)
    f = {"draft": draft, "calibrate": calibrate, "check": lambda: check(*w), "pro": lambda: pro(*w), "stage": stage, "guard": guard, "guard2": guard2, "apply2": apply2,
         "pro2": lambda: pro2(*w), "coverage": coverage, "calibrate3": calibrate3, "final4": lambda: final4(*w), "apply4": apply4, "pro3": lambda: pro3(*w), "stats": stats,
         "revert": lambda: _flip("retired", "published"), "reapply": lambda: _flip("published", "retired")}[a[0]]
    print(json.dumps(f(), default=str))
