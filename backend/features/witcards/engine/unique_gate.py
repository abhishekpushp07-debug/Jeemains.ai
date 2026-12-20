"""Owner (19 Dec) uniqueness gate for depth cards, $0: TF-IDF cosine (pure Python) of each new card's title + gist + core against
every other live card of the chapter. A new card at or above THRESH restates an existing idea and is retired (hidden, alias_of the
older card, so any star / link to it still resolves). Older (pre-depth) cards are never touched."""
import json
import math
import re
import sys
from collections import Counter
from datetime import datetime

from .core import db

THRESH = 0.50  # strict: cards on the same NCERT point share most content words
STOP = set("""the a an of to in and or is are was were be by for with on at as from that this these those it its into than then
which who whom when where how what why also only more most less such each both all any can may will would should could has have had
not no but if so do does did one two three called known form forms used use""".split())


def _toks(c: dict) -> list:
    t = " ".join(str(c.get(k) or "") for k in ("title", "gist", "core"))
    return [w for w in re.findall(r"[a-z0-9]+", t.lower()) if w not in STOP and len(w) > 2]


def check(ch: str, since: datetime, apply: bool = False) -> dict:
    W = db()["witcards"]
    cards = list(W.find({"chapter_id": ch, "hidden": {"$ne": True}}, {"_id": 0, "id": 1, "title": 1, "gist": 1, "core": 1, "created_at": 1}))
    docs = {c["id"]: Counter(_toks(c)) for c in cards}
    df = Counter(w for v in docs.values() for w in v)
    n = len(docs)
    vec = {}
    for k, v in docs.items():
        x = {w: (1 + math.log(f)) * math.log((n + 1) / (df[w] + 1) + 1) for w, f in v.items()}
        norm = math.sqrt(sum(a * a for a in x.values())) or 1.0
        vec[k] = {w: a / norm for w, a in x.items()}
    new = [c for c in cards if c.get("created_at") and c["created_at"] >= since]
    old_first = sorted(cards, key=lambda c: c.get("created_at") or since)
    dup = []
    kept: list = [c["id"] for c in old_first if not (c.get("created_at") and c["created_at"] >= since)]
    for c in sorted(new, key=lambda c: c["created_at"]):
        v = vec[c["id"]]
        best = max(((sum(a * vec[o].get(w, 0.0) for w, a in v.items()), o) for o in kept), default=(0.0, None))
        if best[0] >= THRESH:
            dup.append((c["id"], best[1], round(best[0], 3)))
            if apply:
                W.update_one({"id": c["id"]}, {"$set": {"hidden": True, "alias_of": best[1], "hidden_reason": f"depth uniqueness gate: restates {best[1]} (cos {best[0]:.2f})"}})
        else:
            kept.append(c["id"])
    return {"new": len(new), "near_duplicates": len(dup), "rate": round(len(dup) / max(1, len(new)), 3), "pairs": dup}


# ---- Root (iteration 96): the dedup also has to catch restatements of OLDER live cards -------------------------------------
FACT_T = 0.35   # TF-IDF floor at which a shared key fact sends the pair to the yes/no model check
PLAN_T = 0.45   # planning gate: a planned idea this close to a live card is dropped before any drafting money is spent
UNIT = r"(?:cm|mm|m|µm|nm|kg|g|mg|ml|mL|l|L|days?|weeks?|months?|years?|hours?|hrs?|min|s|%|°C|K|n|N|J|W|V|A|mol|ng|mIU)"


def facts(c: dict) -> set:
    """Key facts: numbers (with a unit), Roman-numeral phases ('prophase I', 'meiosis II'), acronyms (LH, FSH, hCG) and the
    card's hyphenated / two-word technical terms that recur in the text."""
    t = " ".join(str(c.get(k) or "") for k in ("title", "gist", "core"))
    out = {re.sub(r"\s+", " ", m.group(0)).lower().replace("–", "-") for m in re.finditer(r"\d+(?:\.\d+)?(?:\s*[–-]\s*\d+(?:\.\d+)?)?\s*" + UNIT + r"\b", t)}
    out |= {m.group(0).lower() for m in re.finditer(r"\b[a-z]+(?:phase|osis)\s+(?:I{1,3}|IV)\b", t, re.I)}
    out |= {m.group(0) for m in re.finditer(r"\b(?:[A-Z]{2,5}|h[A-Z]{2,4})\b", t) if m.group(0) not in {"NCERT", "DNA", "RNA", "NEET", "JEE"}}
    out |= {m.group(0).lower() for m in re.finditer(r"\b[A-Z]{2,4} surge\b", t)}
    return out


ENTITY_T = 0.25  # iteration 97: same entity in the title + this much shared wording = 'same structure, different facet'


def entity(title: str) -> str:
    """The card's subject: the title before ':' / '-' / '(' , lower case, plural s dropped (Vas Deferens -> vas deferen)."""
    h = re.split(r"[:(–—-]", str(title or ""))[0].lower()
    h = re.sub(r"\b(the|a|an|role of|function of|structure of|human)\b", " ", h)
    return " ".join(w.rstrip("s") for w in re.findall(r"[a-z0-9]+", h))


def same_entity(a: str, b: str, b_gist: str = "") -> bool:
    """Same subject: the titles' entities match / contain each other, or the new title's entity is what the older card's gist is
    about (Vasa Efferentia vs 'The Intratesticular Duct Path', whose gist is about the vasa efferentia)."""
    x, y = entity(a), entity(b)
    if bool(x and y) and (x == y or (len(x) > 4 and len(y) > 4 and (x in y or y in x))):
        return True
    g = " ".join(w.rstrip("s") for w in re.findall(r"[a-z0-9]+", str(b_gist or "").lower()))
    return len(x) > 6 and f" {x} " in f" {g} "


def _vecs(texts: dict) -> dict:
    docs = {k: Counter(w for w in re.findall(r"[a-z0-9]+", v.lower()) if w not in STOP and len(w) > 2) for k, v in texts.items()}
    df, n, vec = Counter(w for v in docs.values() for w in v), len(docs), {}
    for k, v in docs.items():
        x = {w: (1 + math.log(f)) * math.log((n + 1) / (df[w] + 1) + 1) for w, f in v.items()}
        norm = math.sqrt(sum(a * a for a in x.values())) or 1.0
        vec[k] = {w: a / norm for w, a in x.items()}
    return vec


def _cos(a: dict, b: dict) -> float:
    return sum(x * b.get(w, 0.0) for w, x in a.items())


def plan_gate(ch: str, ideas: list) -> tuple:
    """$0, BEFORE drafting: each planned idea (title + one-line gist) against ALL live cards of the chapter (and the ideas kept so far).
    Returns (kept_ideas, dropped [(idea_title, live_id, cos)])."""
    live = list(db()["witcards"].find({"chapter_id": ch, "hidden": {"$ne": True}}, {"_id": 0, "id": 1, "title": 1, "gist": 1}))
    texts = {c["id"]: f"{c.get('title')} {c.get('gist')}" for c in live}
    texts.update({f"idea{i}": f"{x.get('title')} {x.get('gist')}" for i, x in enumerate(ideas)})
    vec, keep, drop, seen = _vecs(texts), [], [], [c["id"] for c in live]
    fx = {c["id"]: facts(c) for c in live}
    for i, x in enumerate(ideas):
        k = f"idea{i}"
        best = max(((_cos(vec[k], vec[o]), o) for o in seen), default=(0.0, None))
        shared = best[1] in fx and facts(x) & fx[best[1]]
        ttl = {c["id"]: c.get("title") for c in live}
        gst = {c["id"]: c.get("gist") for c in live}
        twin = next(((o, round(_cos(vec[k], vec[o]), 3)) for o in seen if o in ttl and same_entity(x.get("title"), ttl[o], gst.get(o, ""))
                     and _cos(vec[k], vec[o]) >= ENTITY_T), None)
        if twin and twin[1] < best[0]:
            twin = None
        if twin:
            drop.append((x.get("title"), twin[0], twin[1]))
        elif best[0] >= PLAN_T or (best[0] >= FACT_T and shared):
            drop.append((x.get("title"), best[1], round(best[0], 3)))
        else:
            keep.append(x)
            seen.append(k)
            fx[k] = facts(x)
    return keep, drop


def alias_to(live_id: str, old_id: str):
    """The retired id resolves to the live card (stars, Important, deep links keep working)."""
    W = db()["witcards"]
    d = W.find_one({"id": live_id}, {"aliases": 1})
    a = d.get("aliases") or []
    a = json.loads(a) if isinstance(a, str) else list(a)
    if old_id not in a:
        W.update_one({"id": live_id}, {"$set": {"aliases": a + [old_id]}})


def fact_check(ch: str, since: datetime, cap: float = 0.05, apply: bool = False, tag: str = "", bucket: str | None = None,
               name: str | None = None) -> dict:
    """After drafting: new cards vs every OLDER live card. Pairs sharing a key fact with TF-IDF >= FACT_T go to one cheap model
    call ('same idea?'); a yes retires the newer card as an alias of the older one."""
    from .core import Run
    from . import gold as G
    W = db()["witcards"]
    cards = list(W.find({"chapter_id": ch, "hidden": {"$ne": True}}, {"_id": 0, "id": 1, "title": 1, "gist": 1, "core": 1, "created_at": 1}))
    vec = _vecs({c["id"]: " ".join(str(c.get(k) or "") for k in ("title", "gist", "core")) for c in cards})
    fx = {c["id"]: facts(c) for c in cards}
    old = [c for c in cards if not (c.get("created_at") and c["created_at"] >= since)]
    new = [c for c in cards if c.get("created_at") and c["created_at"] >= since]
    by = {c["id"]: c for c in cards}
    cand = []
    for c in new:
        for o in old:
            sh = fx[c["id"]] & fx[o["id"]]
            s = _cos(vec[c["id"]], vec[o["id"]])
            ent = same_entity(c.get("title"), o.get("title"), o.get("gist")) and s >= ENTITY_T
            if (sh and s >= FACT_T) or s >= PLAN_T or ent:  # a shared key fact, very close wording, or the same structure's facet
                cand.append((c["id"], o["id"], round(s, 3), sorted(sh) or (["same entity"] if ent else ["wording"])))
    cand.sort(key=lambda x: -x[2])
    best = {}
    for c, o, s, sh in cand:  # the newer card's closest older card only
        best.setdefault(c, (c, o, s, sh))
    cand = list(best.values())
    same = []
    if cand:
        from .approvals import check
        bucket = bucket or ("biology-depth" if ch.startswith("neet-bio") else "repass")
        name = name or (f"factcheck-{ch}" + (f"-{tag}" if tag else ""))
        check(name, bucket, cap)
        run = Run(name, cap, bucket=bucket)
        txt = "\n".join(f"{i}) A: {by[c]['title']}: {by[c]['gist']}\n   B: {by[o]['title']}: {by[o]['gist']}" for i, (c, o, s, sh) in enumerate(cand))
        r = str(run.ai("text", "gemini", "gemini-3-flash-preview", "Reply with compact JSON only.",  # iteration 104: new cache key after a truncated reply
                           "Pairs of revision cards from one chapter. For each pair, answer y if card A teaches the SAME idea/fact as card B "
                           "(a restatement a student would see as a repeat), n if A adds a distinct fact.\n" + txt +
                           '\nReply {"s": "0:y 1:n ..."} for every index.', est=0.004 + 0.0004 * len(cand),
                           params={"max_tokens": 16000, "extra_body": {"thinking_config": {"thinking_level": "low"}}}))  # iteration 104: 6000 truncated (canary)
        got = dict(re.findall(r"(\d+):([yn])", r))
        for i, (c, o, s, sh) in enumerate(cand):
            if got.get(str(i)) == "y":
                same.append((c, o, s, sh))
                if apply:
                    W.update_one({"id": c}, {"$set": {"hidden": True, "alias_of": o, "hidden_reason": f"fact-level dedup: restates {o} ({', '.join(sh)}; cos {s:.2f})"}})
                    alias_to(o, c)
        print("FACTCHECK cost", round(run.spent(), 4), flush=True)
    return {"candidates": len(cand), "same": same, "cand": cand}


if __name__ == "__main__":
    r = check(sys.argv[1], datetime.fromisoformat(sys.argv[2]), "--apply" in sys.argv)
    print("UNIQUE", {k: v for k, v in r.items() if k != "pairs"}, r["pairs"][:10])
