"""Recover the 198 verdicts of the mainfact100 run from the cache ($0): rebuild the candidate list exactly as it was at the run's
start and replay its batching; every batch prompt must hit the cache."""
import json, re, sys
from datetime import datetime
from features.witcards.engine.core import db, Run
from features.witcards.engine import unique_gate as U, mainfact99 as M, mainfact100 as X, dedupall99 as D

W = db()["witcards"]
T0 = datetime.fromisoformat("2026-12-19T14:56:28.703007+00:00").replace(tzinfo=None)
variant = sys.argv[1] if len(sys.argv) > 1 else "a"
LATE = ("iteration-100 strict main-fact", "iteration-100 NEET-plus grounding", "iteration-100 root-named: beyond", "iteration-100 main-fact rule")
if variant == "b":
    LATE = LATE + ("iteration-100 named",)


def was_live(c):
    if not c.get("hidden"):
        return True
    r = str(c.get("hidden_reason") or "")
    return any(t in r for t in LATE)


def created_ok(c):
    t = c.get("created_at")
    if isinstance(t, str):
        t = datetime.fromisoformat(t.replace("Z", "+00:00")).replace(tzinfo=None)
    return t is None or t < T0


snap = {}
for c in W.find({}, dict(X.F, hidden=1, hidden_reason=1, created_at=1, dedup_protect=1, text_history=1)):
    if was_live(c) and created_ok(c):
        if c["id"] == "wc-bio12-rh-v3-016":  # its core was rewritten after the run began
            old = [h for h in c.get("text_history", []) if "rh-016" in h.get("event", "") or "not NCERT" in h.get("event", "")]
            if old:
                c["core"] = old[-1]["old"]
        snap[c["id"]] = c

cand, seen = [], set()
by = {}
for c in snap.values():
    by.setdefault(c["chapter_id"], []).append(c)
for ch in sorted(by):
    cs = [c for c in by[ch] if "dedup_protect" not in c]
    vec = U._vecs({c["id"]: str(c.get("core") or "") for c in cs})
    vm = U._vecs({c["id"]: M._main(c) for c in cs})
    for i, a in enumerate(cs):
        for b in cs[i + 1:]:
            sc, sm = U._cos(vec[a["id"]], vec[b["id"]]), U._cos(vm[a["id"]], vm[b["id"]])
            if sc >= X.CORE_T or sm >= X.MAIN_T:
                cand.append((max(sc, sm), a, b)); seen.add(frozenset((a["id"], b["id"])))
extra = [("wc-phy11-lom-v3-026", "wc-phy11-lom-v3-027")]
for f in ("dedupcheck99.json", "dedupcheck99b.json"):
    for x in json.load(open(f"/app/memory/product/phase62/{f}"))["restored"]:
        extra.append((x["was_alias_of"], x["id"]))
for k, r in extra:
    a, b = snap.get(k), snap.get(r)
    if a and b and "dedup_protect" not in b and frozenset((a["id"], b["id"])) not in seen:
        cand.append((0.0, a, b)); seen.add(frozenset((a["id"], b["id"])))
print("candidates", len(cand))
cand.sort(key=lambda p: (p[1]["chapter_id"] != "neet-bio-12-reproductive-health", -p[0]))
same = [tuple(x[:2]) for x in json.load(open(X.OUT))["same"]]
gone, hits, judged = set(), 0, []
for j in range(0, len(cand), X.PER):
    part = [p for p in cand[j:j + X.PER] if p[1]["id"] not in gone and p[2]["id"] not in gone]
    if not part:
        continue
    txt = "\n".join(f"{q}) A: {M._main(a)} | {str(a.get('core', ''))[:160]}\n   B: {M._main(b)} | {str(b.get('core', ''))[:160]}" for q, (_, a, b) in enumerate(part))
    prompt = ("Each pair is two exam revision cards from the same chapter. Judge the MAIN fact - title and gist, with the core "
              "for context. Answer s (same) if B's main fact is the same as A's, even if B adds a minor detail, example or "
              "rewording. Answer d (distinct) only if B's main fact is a different fact, case, process, formula or technique.\n"
              + txt + '\nReply {"v": "0:s 1:d ..."}')
    key = Run._key("ai", "text", "gemini", "gemini-3.1-pro-preview", "Reply with JSON only.", prompt, [],
                   {"max_tokens": 4000, "extra_body": {"thinking_config": {"thinking_level": "low"}}})
    d = W.database["wc_harvest"].find_one({"_id": key})
    if not d:
        print("batch", j // X.PER, "MISS"); break
    hits += 1
    got = dict(re.findall(r"(\d+):([sd])", str(d["value"])))
    for q, (s, a, b) in enumerate(part):
        v = got.get(str(q))
        judged.append({"a": a["id"], "b": b["id"], "v": v})
        if v == "s":
            keep, drop = (a, b) if D._strength(a) >= D._strength(b) else (b, a)
            gone.add(drop["id"])
print("hits", hits, "judged", len(judged), "same", sum(1 for x in judged if x["v"] == "s"), "distinct", sum(1 for x in judged if x["v"] == "d"))
if "--save" in sys.argv:
    json.dump(judged, open("/app/memory/product/phase62/mainfact100.judged.json", "w"), indent=1)
    print("saved")
