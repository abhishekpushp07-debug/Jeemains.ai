"""Phase 91 (REQ-9106 / REQ-9107): TS <-> Python parity harness for the Match engine.
    python -m features.match.parity goldens            every TS golden vector (v0-v4 + rules v1) through the Python port
    python -m features.match.parity games FILE [P N]   a TS --parity-gen JSONL (optionally shard P of N) -> mismatches
Content: the TS engine's frozen test copies (frontend/src/match/engine/test/*.json)."""
import hashlib
import json
import sys

from features.match.engine import canon, merge_content, replay, summary
from features.match.engine.core import move, new_game

T = "/app/frontend/src/match/engine/test"
_sets = lambda f: json.load(open(f"{T}/{f}"))["sets"]  # noqa: E731
CONTENT = {"phy": _sets("repro_phy.json"), "chem": _sets("repro_chem.json"), "fixture": _sets("fixture.json")}
_M = json.load(open(f"{T}/repro_multi.json"))  # W5b: multi-chapter merged content, built exactly like the client's mergeContent
for _k, _c in _M["configs"].items():
    CONTENT[_k] = merge_content([{"chapter": ch, "sets": _M["chapters"][ch]} for ch in _c["chapter_ids"]], _c["excluded_set_ids"])
sha = lambda s: hashlib.sha256(s.encode("utf-8")).hexdigest()  # noqa: E731


def digest(s, events, content):
    return {"state_sha": sha(canon(s)), "events_sha": sha(canon(events)), "summary_sha": sha(canon(summary(s, content)))}


def legacy(file: str):
    """v0-v4 vectors: {level, seed, moves[], n, content?, tuning, state = JSON.stringify({session, log})} - compared as parsed JSON."""
    bad = []
    for i, c in enumerate(json.load(open(f"{T}/{file}"))):
        content = CONTENT["chem" if c.get("content") == "chem" else "fixture"]
        s, ev = new_game(content, c["level"], c["seed"], rows=c["n"], cols=c["n"], tuning=c.get("tuning", 0))
        log = [ev]
        for d in c["moves"]:
            s, e = move(s, d, content)
            log.append(e)
        if json.loads(c["state"]) != json.loads(json.dumps({"session": s, "log": log})):
            bad.append(i)
    return bad


def goldens():
    out, fails = {}, 0
    for f in ("golden.json", "golden_v1.json", "golden_v2.json", "golden_v3.json", "golden_v4.json"):
        n = len(json.load(open(f"{T}/{f}")))
        bad = legacy(f)
        out[f] = f"{n - len(bad)}/{n}"
        fails += len(bad)
    bad = []
    for f in ("golden_rules_v1.json", "golden_rules_v1_0_1.json", "golden_multi_1_0_1.json"):  # rules 1.0.0, rules 1.0.1, W5b multi-chapter
        g = json.load(open(f"{T}/{f}"))
        b = [v["cat"] for v in g if digest(*replay(v["log"], CONTENT[v["content"]]), CONTENT[v["content"]]) != {k: v[k] for k in ("state_sha", "events_sha", "summary_sha")}]
        out[f] = f"{len(g) - len(b)}/{len(g)} ({len({v['cat'] for v in g})} categories)"
        fails += len(b)
        bad += b
    return out, fails, bad


def games(file: str, part: int = 0, parts: int = 1):
    n, bad = 0, []
    for k, ln in enumerate(open(file)):
        if k % parts != part:
            continue
        v = json.loads(ln)
        s, ev = replay(v["log"], CONTENT[v["content"]])
        n += 1
        if digest(s, ev, CONTENT[v["content"]]) != {x: v[x] for x in ("state_sha", "events_sha", "summary_sha")}:
            bad.append((v["content"], v["i"]))
    return n, bad


if __name__ == "__main__":
    if sys.argv[1] == "goldens":
        out, fails, bad = goldens()
        print(json.dumps(out), "FAILS", fails, bad[:10])
        sys.exit(1 if fails else 0)
    p = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (0, 1)
    n, bad = games(sys.argv[2], *p)
    print(json.dumps({"games": n, "mismatches": len(bad), "first": bad[:10]}))
    sys.exit(1 if bad else 0)


# ---------------------------------------------------------------------------------------------------------------- rules 2.0.0 (phase 94c)
def _v2_contents() -> dict:
    return CONTENT  # phy, chem and the multi configs - the same keys as rules_v2.ts contents()


def v2_check(vectors: list) -> dict:
    from features.match.engine.v2 import replay_round
    C = _v2_contents()
    bad = []
    for v in vectors:
        r, ev, _ = replay_round(v["log"], C[v["content"]])
        if sha(canon(r)) != v["round_sha"] or sha(canon(ev)) != v["events_sha"]:
            bad.append(v.get("cat") or v["log"]["config"]["seed"])
    return {"vectors": len(vectors), "match": len(vectors) - len(bad), "mismatch": bad[:10]}
