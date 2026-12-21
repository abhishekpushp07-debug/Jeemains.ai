"""Root (iteration 98): NEET-plus Biology, source 1 - topics the NMC NEET UG 2026 syllabus keeps but rationalised NCERT dropped,
grounded in the pre-2023 official NCERT PDFs (web.archive.org snapshots of ncert.nic.in, sha256 pinned). Interleaved with depth
(one topic each time depth finishes a chapter; depth keeps priority). Same gates as depth: coverage-driven single-fact briefs, plan
dedup against the chapter's live cards, verification against the SOURCE text, fact-level check, figure ladder. Bucket 'neet-plus'."""
import hashlib
import json
import os
import re
import sys
import time
from datetime import datetime, timezone

from .core import db

OLD = "/app/backend/.runlogs/ncert_old"
OUT = "/app/memory/product/phase62/neetplus.json"
STATE = "/app/memory/product/phase62/neetplus_state.json"
PER = 0.0146
# (chapter, pdf, sha256[:16], [old sections], subtopic suffix, name, NMC line)
TOPICS = [
    ("neet-bio-11-structural-organisation-in-animals", "kebo107", "9fb4112196dcedbf", ["7.1"], "s91", "Animal Tissues", "Unit 2: Animal tissues"),
    ("neet-bio-11-morphology-of-flowering-plants", "kebo105", "da4c2be28f281ffc",
     [("5.1.1", r"\nModifications of Root\n", r"\n5\.2\s+THE STEM"), ("5.2.1", r"\nModifications of Stem\n", r"\n5\.3\s+THE LEAF"),
      ("5.3.4", r"\n5\.3\.4 Modifications of Leaves\n", r"\n5\.4\s+[A-Z]")], "s91",
     "Modifications of Root, Stem and Leaf", "Unit 2: Morphology and modifications"),
    ("neet-bio-11-anatomy-of-flowering-plants", "kebo106", "baeb542d9b6f8097", ["6.1"], "s91", "The Tissues (Meristematic and Permanent)", "Unit 2: Tissues"),
    ("neet-bio-11-the-living-world", "kebo101", "e288b67036ec1c55", ["1.1"], "s91", "What is 'Living'?", "Unit 1: What is living?"),
    # topic 5 (root): the NMC-named families that an official NCERT source describes - Lab Manual Exercise 11 (Fabaceae / Leguminosae,
    # Solanaceae, Liliaceae) + the pre-2023 XI families section. Malvaceae, Cruciferae, Compositae, Gramineae: no NCERT source -> none.
    ("neet-bio-11-morphology-of-flowering-plants", "kelm309", "eb5c1413f5638788", [("Ex 11", r"(?:^|\n)Exercise 11\nAim", r"\n(?:Exercise 12\n)?Aim: To study anatomy")], "s92",
     "Plant Families: Fabaceae, Solanaceae, Liliaceae", "Unit 2: Malvaceae, Cruciferae, Leguminosae, Compositae, Graminae",
     {"also": ("kebo105", "da4c2be28f281ffc", [("5.11", r"\nDESCRIPTION OF SOME IMPORTANT FAMILIES\n", r"\nSUMMARY\n")]),
      "label": "NCERT Biology Lab Manual (XI), Exercise 11 · NCERT (pre-2023 edition) 5.11", "src": "NCERT Biology Lab Manual, Exp 11"}),
]

# root (20 Dec): source-conflict rule - the Lab Manual (kelm309, Ex 11) reverses the ovary-position examples; the textbook (kebo105 5.6:
# "superior, e.g., mustard, china rose and brinjal" / "inferior as in ... guava and cucumber, and the ray florets of sunflower") outranks it.
CONFLICTS = {"kelm309": [
    ("Epigynous: Position of ovary inferior to other floral parts.\ne.g., mustard, China rose.",
     "Epigynous: Position of ovary inferior to other floral parts.\ne.g., guava, cucumber, ray florets of sunflower (NCERT textbook 5.6)."),
    ("Hypogynous: Position of ovary superior to other floral parts\ne.g., sunflower.",
     "Hypogynous: Position of ovary superior to other floral parts\ne.g., mustard, China rose, brinjal (NCERT textbook 5.6)."),
]}


def old_text(pdf: str, sha: str, secs: list) -> str:
    raw = open(f"{OLD}/{pdf}.pdf", "rb").read()
    assert hashlib.sha256(raw).hexdigest()[:16] == sha, f"{pdf}: not the pinned pre-2023 PDF"
    t = open(f"{OLD}/{pdf}.txt").read()
    for bad, good in CONFLICTS.get(pdf, ()):  # root (20 Dec): the textbook outranks the Lab Manual
        t = t.replace(bad, good)
    out = []
    for sec in secs:
        if isinstance(sec, tuple):  # (number, start heading, end heading): a layout that prints the number apart from its heading
            a, b = re.search(sec[1], t), None
            b = re.compile(sec[2]).search(t, a.end()) if a else None
            if a:
                out.append(t[a.start(): b.start() if b else len(t)])
            continue
        depth = sec.count(".")
        heads = [m for m in re.finditer(rf"\n{re.escape(sec)}\s+([A-Z][^\n]{{2,70}})\n", t)]
        m = max(heads, key=lambda h: (h.group(1).upper() == h.group(1), -h.start())) if heads else None  # the bold (capitals) heading
        if not m:
            continue
        nxt = None
        for h in re.finditer(r"\n(\d{1,2}\.\d{1,2}(?:\.\d{1,2})?)\s+[A-Z][^\n]{2,70}\n", t[m.end():]):
            n = h.group(1)
            if n.count(".") <= depth and [int(x) for x in n.split(".")] > [int(x) for x in sec.split(".")]:
                nxt = m.end() + h.start()
                break
        body = t[m.start(): nxt or m.end() + 12000]
        body = body[: body.find("SUMMARY")] if "SUMMARY" in body else body
        out.append(re.sub(r"\n\s*Reprint[^\n]*\n|\n\d{1,3}\s*\n", "\n", body))
    return "\n".join(out)


def _depth_done() -> int:
    p = "/app/memory/product/phase62/depth_progress.json"
    return len(json.load(open(p))) if os.path.exists(p) else 0


def topic(ch, pdf, sha, secs, sid, name, nmc, opt=None) -> dict:
    from . import factplan as FP
    from . import figladder
    from . import gold as G
    from . import rollout as R
    from .approvals import check
    from .unique_gate import fact_check
    W = db()["witcards"]
    sub = f"{ch}-{sid}"
    nums = [x[0] if isinstance(x, tuple) else x for x in secs]
    label = f"NCERT (pre-2023 edition), {', '.join(nums)} {name}"
    src = f"NCERT Biology {'XI' if '-11-' in ch else 'XII'} (pre-2023 edition), {pdf}.pdf, section {', '.join(nums)} · NMC NEET UG 2026 {nmc}"
    text = old_text(pdf, sha, secs)
    if opt:  # topic 5: Lab Manual + the pre-2023 families section, its own label / source line
        text += "\n" + old_text(*opt["also"])
        label, src = opt["label"], f"{opt['src']} · NMC NEET UG 2026 {nmc}"
    live = lambda: W.count_documents({"chapter_id": ch, "hidden": {"$ne": True}})  # noqa: E731
    mine = lambda: W.count_documents({"chapter_id": ch, "hidden": {"$ne": True}, "subtopic_id": sub})  # noqa: E731
    R.run_chapter(ch, 1, PER, only_prep=True)
    k, sec = sid, f"{nums[0]} (pre-2023)"
    facts = FP.extract(ch, {sec: text}, {k: sec}, bucket="neet-plus", cache_key=f"{ch}#{sid}", run_name=f"neetplus-facts-{ch}-{sid}", summary=False, cap=0.08)
    FP.coverage(ch, facts, f"n{live()}", bucket="neet-plus", prefix="neetplus-cover")
    st = {"chapter": ch, "subtopic": sub, "source": src, "chars": len(text), "facts": len(facts), "coverage_before": FP.share(facts),
          "cards_before": mine(), "batches": [], "start": datetime.now(timezone.utc).isoformat()}
    usd = lambda: sum(x.get("usd") or 0 for x in db()["wc_spend"].find({"bucket": "neet-plus", "kind": {"$nin": ["reservation", "owner-reservation"]}}, {"usd": 1}))  # noqa: E731
    u0 = usd()
    for _ in range(3):
        briefs = FP.groups(facts, 60)
        n = sum(len(v) for v in briefs.values())
        if not n or FP.share(facts) >= 0.95:
            break
        check(f"neetplus-topup-{ch}", "neet-plus", round(n * PER, 4))
        since = datetime.now(timezone.utc).replace(tzinfo=None)
        ftype = {x["fact"]: x.get("type", "") for x in facts}
        G.PLAN_FACTS, G.PLAN_TYPES, G.DEPTH_DG = briefs, {b: ftype.get(b.split(" | ")[0], "") for b in briefs[k]}, figladder.diagrams(ch)
        n0 = live()
        try:
            R.topup(ch, {k: {"n": n, "section": sec, "name": name, "tag": label, "sub": sid, "notes": text}}, PER, bucket="neet-plus")
        finally:
            G.PLAN_FACTS, G.PLAN_TYPES, G.DEPTH_DG = {}, {}, {}
        new = {"chapter_id": ch, "created_at": {"$gte": since}, "hidden": {"$ne": True}}
        W.update_many(new, {"$set": {"beyond_ncert": True, "source_line": src, "ncert": label, "subtopic_id": sub, "pocket": "neet-plus",
                                     "source_kind": "ncert-lab-manual" if opt else "ncert-pre2023"}})
        tag = since.strftime("%m%d%H%M")
        fact_check(ch, since, cap=0.05, apply=True, bucket="neet-plus", name=f"neetplus-factcheck-{ch}-{tag}")
        from .npnum99 import gate as numgate_old  # root (iteration 99): every number checked against the pre-2023 / Lab Manual source
        print("NEETPLUS-NUMGATE", ch, json.dumps({k: (len(v) if isinstance(v, list) else v) for k, v in numgate_old(ch, sub, text, True).items()}), flush=True)
        FP.coverage(ch, facts, f"n{live()}", bucket="neet-plus", prefix="neetplus-cover")
        st["batches"].append({"briefs": n, "added": live() - n0, "coverage": FP.share(facts), "figures": dict(figladder.LAST_MIX)})
        print("NEETPLUS", ch, json.dumps(st["batches"][-1]), flush=True)
        if st["batches"][-1]["added"] < 3:
            break
    st.update({"coverage_after": FP.share(facts), "cards_after": mine(), "spent": round(usd() - u0, 4)})
    st["cost_per_card"] = round(st["spent"] / max(1, st["cards_after"] - st["cards_before"]), 4)
    return st


def main():
    from .approvals import check
    check("neetplus-source1", "neet-plus", 8.0)
    done = json.load(open(OUT)) if os.path.exists(OUT) else []
    seen = {d["subtopic"] for d in done}
    for t in TOPICS:
        if f"{t[0]}-{t[4]}" in seen:
            continue
        sub = f"{t[0]}-{t[4]}"
        busy = json.load(open(STATE)).get("subtopic") == sub if os.path.exists(STATE) else False  # resumed after a crash: no wait
        base = _depth_done()
        while not busy and _depth_done() <= base and not done and os.environ.get("NEETPLUS_NOW") != "1":
            print("NEETPLUS-WAITING for the next depth chapter", flush=True) if int(time.time()) % 300 < 60 else None
            time.sleep(60)  # the first topic waits for the current depth chapter to finish
        while not busy and done and _depth_done() < done[-1].get("depth_done_at", 0) + 1 and os.environ.get("NEETPLUS_NOW") != "1":
            print("NEETPLUS-WAITING for the next depth chapter", flush=True) if int(time.time()) % 300 < 60 else None
            time.sleep(60)  # interleaved: one NEET-plus topic per finished depth chapter
        json.dump({"subtopic": sub, "at": datetime.now(timezone.utc).isoformat()}, open(STATE, "w"))
        st = topic(*t)
        os.remove(STATE)
        st["depth_done_at"] = _depth_done()
        done.append(st)
        json.dump(done, open(OUT, "w"), indent=1)
        print("NEETPLUS-DONE", t[0], st["cards_before"], "->", st["cards_after"], "facts", st["facts"], "spent", st["spent"],
              "per card", st["cost_per_card"], flush=True)
    # root (iteration 103): source 1 to 95 %, then the plant families - one more pass for every topic still below 95 %, same order and
    # the same interleave (one NEET-plus topic per finished depth chapter)
    for t in TOPICS:
        sub = f"{t[0]}-{t[4]}"
        runs = [d for d in done if d["subtopic"] == sub]
        if not runs or (runs[-1].get("coverage_real", runs[-1].get("coverage_after")) or 0) >= 0.95 or any(d.get("pass") == 2 for d in runs):
            continue
        busy = json.load(open(STATE)).get("subtopic") == sub if os.path.exists(STATE) else False
        while not busy and _depth_done() < done[-1].get("depth_done_at", 0) + 1 and os.environ.get("NEETPLUS_NOW") != "1":
            print("NEETPLUS-WAITING for the next depth chapter", flush=True) if int(time.time()) % 300 < 60 else None  # iteration 103: a heartbeat line, not idle
            time.sleep(60)
        json.dump({"subtopic": sub, "at": datetime.now(timezone.utc).isoformat()}, open(STATE, "w"))
        st = topic(*t)
        os.remove(STATE)
        st.update({"depth_done_at": _depth_done(), "pass": 2})
        done.append(st)
        json.dump(done, open(OUT, "w"), indent=1)
        print("NEETPLUS-DONE2", t[0], t[4], st["coverage_before"], "->", st["coverage_after"], "cards", st["cards_after"], "spent", st["spent"], flush=True)
    print("NEETPLUS-SOURCE3-PENDING: NEET PYQ facts outside NCERT need a source design (root) - lane idle", flush=True)


if __name__ == "__main__":
    from .supervised import require
    require("neetplus")
    main()
    sys.exit(0)
