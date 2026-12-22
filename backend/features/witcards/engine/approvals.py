"""Root (iteration 98): every paid pass checks its mode and scope against the owner's approval BEFORE its first model call.
A pass that is not listed, or whose bucket, cap or scope differs from the approval, raises ScopeError and spends nothing.
Add an entry here only when root approves a pass (quote the approval)."""
import fnmatch

HR = "neet-bio-12-human-reproduction"

APPROVALS = {
    # "Approved: a capped rewrite of the 340 flagged numbers outside HR, hard cap $0.90 from repass" (iteration 98)
    "numfix98": {"bucket": "repass", "cap": 0.90, "scope": {"facts_only": True, "chapters": "all-but-hr"}},
    # "GO for Biology depth ... runs from 'biology-depth' ($40)" (iteration 98): the per-chapter passes of the depth lane
    "numfix-depth-neet-bio-*": {"bucket": "biology-depth", "cap": 0.10, "scope": {"facts_only": False, "chapters": "one-bio"}},
    "pyq-depth-neet-bio-*": {"bucket": "biology-depth", "cap": 0.10, "scope": {}},
    "factcheck-neet-bio-*": {"bucket": "biology-depth", "cap": 0.05, "scope": {}},
    # root (iteration 98): JEE Main sections the syllabus missed (6.4, 11.3) - repass remainder, $1.20 in total (enforced in jeefill98)
    "jeefill98": {"bucket": "repass", "cap": 1.20, "scope": {}},
    "jeefill98b": {"bucket": "repass", "cap": 0.60, "scope": {}},  # root: under-covered Waves 14.6 + Atoms 12.6, $0.60 total
    "factsv2-jee-phy-*": {"bucket": "repass", "cap": 0.06, "scope": {}},
    "cover-jee-phy-*": {"bucket": "repass", "cap": 0.15, "scope": {}},
    "depth-topup-jee-phy-*": {"bucket": "repass", "cap": 1.20, "scope": {}},
    # root (iteration 98): NEET-plus pocket, $18 sub-bucket of biology-depth (depth keeps priority + its ~$12 projected need)
    # root (iteration 98, decision (a)): "Move $10 from neet-plus to biology-depth ... Log the move as an approval entry."
    # neet-plus 18 -> 8 (about $7.2 left); order: source 1 to 95% -> topic 5 families -> source 3 NEET PYQ facts -> source 2 Exemplar with the rest
    "neetplus-*": {"bucket": "neet-plus", "cap": 8.0, "scope": {}},
    "ground-neet-bio-*": {"bucket": "biology-depth", "cap": 0.03, "scope": {}},  # root: grounding yes/no, flagged pre-fix chapters only
    "factsv2-neet-bio-*": {"bucket": "biology-depth", "cap": 0.12, "scope": {}},  # v2: + tables, captions, boxes, summary
    "facts-neet-bio-*": {"bucket": "biology-depth", "cap": 0.10, "scope": {}},   # one-off fact extraction per chapter
    "cover-neet-bio-*": {"bucket": "biology-depth", "cap": 0.80, "scope": {}},   # yes/no on borderline facts, per batch
    "depth-topup-neet-bio-*": {"bucket": "biology-depth", "cap": 3.00, "scope": {}},
    # "link depth and breadth cards to live questions ... cheap yes/no check only on candidates" (iteration 96)
    "pyqlink": {"bucket": "repass", "cap": 0.30, "scope": {}},
    # root (iteration 99): "whole-chapter all-pairs dedup ... cheap yes/no on candidate pairs, capped at $0.03 per chapter ... on EVERY live chapter"
    "dedupall-neet-bio-*": {"bucket": "biology-depth", "cap": 0.03, "scope": {}},
    # root (iteration 99, third decision): "Practical Chemistry all-pairs dedup: approved at $0.03 from the chemistry bucket"
    "dedupall-jee-chem-12-principles-related-to-practical-chemistry": {"bucket": "chemistry", "cap": 0.03, "scope": {}},
    "dedupall-jee-*": {"bucket": "repass", "cap": 0.03, "scope": {}},
    # root (iteration 99): "(a) Approved: capped rewrite of the 47 corrupted examples from repass, cap $0.15 ... card's own numbers, re-gate"
    "repair99": {"bucket": "repass", "cap": 0.15, "scope": {}},
    # root (iteration 99): "(b) Approved, stronger: Claude Sonnet 5.5 or Gemini 3.1 Pro (whichever is cheaper), cap $0.25 from chemistry breadth"
    "dedupcheck99": {"bucket": "chemistry", "cap": 0.25, "scope": {}},
    # root (iteration 99, second decision): "(a) Yes. Re-run the 43 dropped examples ... $0.15 total, repass remainder first, then physics"
    "repair99b": {"bucket": "repass", "cap": 0.15, "scope": {}},
    "repair99c": {"bucket": "physics", "cap": 0.15, "scope": {}},
    # "(b) Yes. Finish the remaining 210 pairs with the same stronger model, capped at $0.25 from the chemistry bucket. Run RH first."
    "dedupcheck99b": {"bucket": "chemistry", "cap": 0.25, "scope": {}},
    # root (iteration 99, third decision): "middle rule ... re-judge the middle band ... strong model ... $0.20 from chemistry, with a canary"
    "mainfact99": {"bucket": "chemistry", "cap": 0.20, "scope": {}},
    # root (iteration 100): "Spot-check every lab-unit worked example for sign and unit errors with the existing example verifier, capped at $0.10"
    "labverify100-jee-phy-12-experimental-skills": {"bucket": "physics", "cap": 0.05, "scope": {}},
    "labverify100-jee-chem-12-principles-related-to-practical-chemistry": {"bucket": "chemistry", "cap": 0.05, "scope": {}},
    # "Run the strict main-fact pass on the new candidates plus the 11 unanswered pairs. Cap $0.15 from the chemistry bucket, with a canary."
    "mainfact100": {"bucket": "chemistry", "cap": 0.15, "scope": {}},
    "mainfact100b": {"bucket": "chemistry", "cap": 0.40, "scope": {}},
    # root (iteration 103): Ecosystem breadth now (~$1.5) from the leftover biology breadth bucket, then deepen it
    "neet-bio-12-ecosystem*": {"bucket": "biology", "cap": 1.6, "scope": {}},
    # root (iteration 103, decision 4): source-3 calibration on 10 questions first (strong model), reported before scaling
    "pyq3-calibrate": {"bucket": "neet-plus", "cap": 0.15, "scope": {}},
    # root (iteration 103): source 3 GO - judge + draft from neet-plus (cap = what neet-plus has left, ~$2.7)
    "pyq3-run": {"bucket": "neet-plus", "cap": 2.5, "scope": {}},
    # root (iteration 103, item 2): model-confirmed linker after source 3, ~$0.1
    "pyq3-modellink": {"bucket": "neet-plus", "cap": 0.10, "scope": {}},
    # root (iteration 103, item 3): maths short-chapter coverage check (facts + cheap coverage); check + any fill <= $1.00 total
    "mathcov*": {"bucket": "maths", "cap": 0.40, "scope": {}},
    # root (iteration 104, decision 1): "Maths fill: approved, up to $4.30 total" - Intro 3D, Differential Equations, Statistics, Sets to 90 %
    "depth-topup-jee-math-*": {"bucket": "maths-fill", "cap": 1.40, "scope": {}},
    "factcheck-jee-math-*": {"bucket": "maths-fill", "cap": 0.05, "scope": {}},
    "numfix-depth-jee-math-*": {"bucket": "maths-fill", "cap": 0.10, "scope": {"facts_only": False}},
    "mathfill-*": {"bucket": "maths-fill", "cap": 0.15, "scope": {}},
    # root (iteration 104, decision 2): finish the 19 unjudged model-confirmed links with the neet-plus remainder
    # root (iteration 104): measure facts + coverage + k on 6 JEE chapters (~$0.60) from maths-fill, ahead of Maths fill batch 2
    "jeecov-*": {"bucket": "maths-fill", "cap": 0.15, "scope": {}},
    # owner (iteration 104, owner-topup-100): JEE fill lanes, each from its own ring-fenced bucket
    "depth-topup-jee-chem-*@chem-fill": {"bucket": "chem-fill", "cap": 1.60, "scope": {}},
    "factcheck-jee-chem-*@chem-fill": {"bucket": "chem-fill", "cap": 0.05, "scope": {}},
    "numfix-depth-jee-chem-*@chem-fill": {"bucket": "chem-fill", "cap": 0.10, "scope": {"facts_only": False}},
    "chem-fill-facts-*": {"bucket": "chem-fill", "cap": 0.40, "scope": {}},
    "chem-fill-cover-*": {"bucket": "chem-fill", "cap": 0.80, "scope": {}},
    "depth-topup-jee-phy-*@phy-fill": {"bucket": "phy-fill", "cap": 1.60, "scope": {}},
    "factcheck-jee-phy-*@phy-fill": {"bucket": "phy-fill", "cap": 0.05, "scope": {}},
    "numfix-depth-jee-phy-*@phy-fill": {"bucket": "phy-fill", "cap": 0.10, "scope": {"facts_only": False}},
    "phy-fill-facts-*": {"bucket": "phy-fill", "cap": 0.40, "scope": {}},
    "phy-fill-cover-*": {"bucket": "phy-fill", "cap": 0.80, "scope": {}},
    "depth-topup-jee-math-*@math-fill2": {"bucket": "math-fill2", "cap": 1.60, "scope": {}},
    "factcheck-jee-math-*@math-fill2": {"bucket": "math-fill2", "cap": 0.05, "scope": {}},
    "numfix-depth-jee-math-*@math-fill2": {"bucket": "math-fill2", "cap": 0.10, "scope": {"facts_only": False}},
    "math-fill2-facts-*": {"bucket": "math-fill2", "cap": 0.40, "scope": {}},
    "math-fill2-cover-*": {"bucket": "math-fill2", "cap": 0.80, "scope": {}},
    "visual-repass-*": {"bucket": "visual-repass", "cap": 1.00, "scope": {}},
    # owner (iteration 104, owner-topup-200 item 3): the AI illustration PILOT - 30 cards, hard cap $2, then STOP for review
    # PARKED (iteration 106, AI micro-pilot 0/10): "ai-illus-pilot*": {"bucket": "ai-illus", "cap": 2.00, "scop ...
    # PARKED (iteration 106, AI micro-pilot 0/10): "ai-illus-calib": {"bucket": "ai-illus", "cap": 0.50, "scope ...
    # PARKED (iteration 106, AI micro-pilot 0/10): "ai-illus-micro": {"bucket": "ai-illus", "cap": 1.00, "scope ...
    # PARKED (iteration 106, AI micro-pilot 0/10): "ai-illus-pilot2*": {"bucket": "ai-illus", "cap": 4.00, "sco ...
    "math-fill2-sample-*": {"bucket": "math-fill2", "cap": 0.10, "scope": {}},
    "pyq3-modellink2": {"bucket": "neet-plus", "cap": 0.06, "scope": {}},
    # root (iteration 103): biology-depth +$6.50 from unspent breadth (biology $4.637 then maths $1.863) - see core.BUCKETS  # root: finish the 485 unjudged pairs, canary, ranked by score
    # "Run a grounding check (main fact stated in the source text) on all NEET-plus cards, capped at $0.03 per topic."
    "npground100-*": {"bucket": "neet-plus", "cap": 0.03, "scope": {}},
    # root (20 Dec): "Family plan: approved, all three parts, hard cap $0.40 from neet-plus" - 9 grounded NMC-family cards (fam80)
    "neetplus-fam80-*": {"bucket": "neet-plus", "cap": 0.40, "scope": {}},
    # root (Phase 90, 20 Dec): Match W1 content pilot - 2 JEE chapters, canary first, preview-only
    "match-pilot-*": {"bucket": "match-pilot", "cap": 1.50, "scope": {}},
    # root (20 Dec): Match pilot v2 (stricter writer/verifier + $0 lint, physics top-up) - own bucket under the parent match ($100)
    "match-pilot2-*": {"bucket": "match-pilot2", "cap": 1.50, "scope": {}},
    # owner decision C (root 20 Dec): advanced L60-100 sets + look-alike pairs above L35 - under the parent match ($100)
    "match-pilot3-*": {"bucket": "match-pilot3", "cap": 1.50, "scope": {}},
    "match-jee-phy-*": {"bucket": "match-jee-phy", "cap": 21.0, "scope": {}},  # root 21 Dec: Match W3 factory (canary = phy11a first 3)
    "match-jee-chem-*": {"bucket": "match-jee-chem", "cap": 44.03, "scope": {}},  # root 21 Dec: Match W4 factory v2, Chemistry ($40 + $4.03 carried)
    "match-jee-math-*": {"bucket": "match-jee-math", "cap": 25.0, "scope": {}},  # root 21 Dec: Match W4 factory v2, Maths
    # root 22 Dec (phase 99, Match W10 JEE content QA): $14 = audit <= $9 + coverage <= $5, both carried from the Maths remainder
    "match-jee-w10-audit-*": {"bucket": "match-jee-w10-audit", "cap": 0.0, "scope": {}},
    "match-jee-w10-cov-*": {"bucket": "match-jee-w10-cov", "cap": 0.0, "scope": {}},
}


class ScopeError(RuntimeError):
    pass


def _carry():
    """root 21 Dec: a booked Match subject carry moves cap between the two subject approvals (same ledger file as core.BUCKETS)."""
    import json
    import os
    f = "/app/backend/data/match_carries.json"
    for c in (json.load(open(f)) if os.path.exists(f) else []):
        APPROVALS[c["from"] + "-*"]["cap"] = round(APPROVALS[c["from"] + "-*"]["cap"] - c["amount"], 4)
        APPROVALS[c["to"] + "-*"]["cap"] = round(APPROVALS[c["to"] + "-*"]["cap"] + c["amount"], 4)


_carry()


def check(name: str, bucket: str, cap: float, **scope):
    hits = sorted(((k, v) for k, v in APPROVALS.items() if fnmatch.fnmatch(name, k.split("@")[0])), key=lambda kv: -len(kv[0].split("@")[0]))
    ok = [v for _, v in hits]  # "pattern@bucket": same pass, another bucket; the most specific pattern wins (pilot2* over pilot*)
    if not ok:
        raise ScopeError(f"paid pass {name!r} has no owner approval - nothing spent")
    a = next((v for v in ok if v["bucket"] == bucket), ok[0])
    if bucket != a["bucket"] or cap > a["cap"] + 1e-9:
        raise ScopeError(f"{name!r}: bucket/cap {bucket}/${cap} outside the approval {a['bucket']}/${a['cap']} - nothing spent")
    for k, v in a["scope"].items():
        if scope.get(k) != v:
            raise ScopeError(f"{name!r}: scope {k}={scope.get(k)!r} but the approval says {v!r} - nothing spent")
