"""W5b backend contract (root 21 Dec): multi-chapter Match sessions. $0, no model calls.
The deal uses the merged pool of the chosen chapters' published sets (packs stay per chapter; merge_content orders them).
Cross-chapter ambiguity (W4 pocket 18 pulled forward): the same $0 detector the factory and importer use - one anchor meaning
(lint.akey) and one fact meaning (lint.fkey) may live under one anchor only. Walking the merged pool in canonical order, a set
that shares an anchor key or a fact key with an already-kept set of ANOTHER chapter is left out, so two sets whose facts fit each
other's anchors are never seated together. The exclusions ride in the session config; the client applies the same list."""
import hashlib
import json
import re
import unicodedata

from features.match import lint
from features.match.engine import merge_content

MAX_CHAPTERS = 5


def _keys(x: dict) -> set:
    return {("a", lint.akey(x["anchor"]["text"]))} | {("f", lint.fkey(f["text"])) for f in x["fact_pool"]}


# phase 93 (REQ-9312): chapters of DIFFERENT subjects (Physics <-> Chemistry, e.g. the two thermodynamics chapters; Physics <-> Maths
# vectors) teach the same law under different symbols and sign conventions (ΔU = Q − W vs ΔU = q + w), so exact keys miss them. Across
# subjects a set is also left out when it shares a CONCEPT tag with, or its anchor reads like (token Jaccard >= 0.6), a kept set of
# another subject's chapter. Within one subject nothing changes.
CONCEPTS = {k: re.compile(v, re.I) for k, v in {
    "first_law": r"ΔU\s*=|first law", "second_law": r"second law|entropy|ΔS\b|ΔStotal", "isothermal": r"isotherm", "adiabatic": r"adiabat",
    "isochoric": r"isochor|constant volume", "isobaric": r"isobar|constant pressure", "heat_capacity": r"\bC[pv]\b|Cₚ|Cᵥ|heat capacit|specific heat|γ\s*=",
    "pv_work": r"[pP]\s?ΔV|[pP]\s?dV|work done (on|by) the (gas|system)|pressure-volume work", "ideal_gas": r"[pP][vV]\s*=\s*nRT|ideal gas", "carnot": r"carnot|heat engine|efficiency η",
    "kinetic_gas": r"kinetic theory|rms speed|\b3RT\b|\b3kT\b|mean free path", "photoelectric": r"photoelectri|work function|threshold frequency|stopping potential",
    "de_broglie": r"de broglie|λ\s*=\s*h\s*/", "bohr": r"\bbohr\b", "spectral_series": r"rydberg|balmer|lyman|paschen|brackett|pfund",
    "decay": r"half[- ]?life|t½|t1/2|decay constant|radioactiv", "dipole": r"dipole moment", "sig_figs": r"significant figure", "faraday": r"faraday",
    "conduction": r"resistivity|conductivity|conductance|ohm'?s law", "uncertainty": r"heisenberg|uncertainty principle",
    "dot_product": r"dot product|scalar product|a⃗\s?·\s?b⃗", "cross_product": r"cross product|vector product|a⃗\s?×\s?b⃗", "unit_vector": r"unit vector|î|ĵ|k̂"}.items()}


def _subject(ch: str) -> str:
    return ch.split("-")[1] if ch.count("-") >= 2 else ch


def _concepts(x: dict) -> set:
    t = " ".join([x["anchor"]["text"]] + [f["text"] for f in x["fact_pool"]]).replace("\u00ad", "")
    return {k for k, rx in CONCEPTS.items() if rx.search(t)}


def _atoks(x: dict) -> set:
    return {w for w in re.findall(r"\w+|[^\w\s]", unicodedata.normalize("NFKC", x["anchor"]["text"].replace("\u00ad", "")).casefold()) if w not in "()=,.:;"}


def exclusions(packs: list) -> list:
    """Set ids to leave out of a merged multi-chapter pool (deterministic; [] for one chapter)."""
    owner, out, kept = {}, [], []
    for p in sorted(packs, key=lambda p: p["chapter"]):
        for x in p["sets"]:
            ks = _keys(x)
            if any(owner.get(k, p["chapter"]) != p["chapter"] for k in ks):
                out.append(x["set_id"])
                continue
            cs, at = _concepts(x), _atoks(x)
            if any(_subject(c) != _subject(p["chapter"]) and (cs & ycs or len(at & yat) / max(1, len(at | yat)) >= 0.6) for c, ycs, yat in kept):
                out.append(x["set_id"])
                continue
            kept.append((p["chapter"], cs, at))
            for k in ks:
                owner.setdefault(k, p["chapter"])
    return sorted(out)


def combined_hash(chapters: list, excluded: list) -> str:
    """One content_hash for the merged pool: sorted (chapter, pack hash) pairs + the exclusions."""
    body = json.dumps({"chapters": sorted([c["chapter"], c["content_hash"]] for c in chapters), "excluded": sorted(excluded)}, separators=(",", ":"))
    return "sha256:" + hashlib.sha256(body.encode("utf-8")).hexdigest()


def merged(packs: list, excluded: list) -> list:
    return merge_content(packs, excluded)
