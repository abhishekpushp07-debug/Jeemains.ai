"""Root (18 Dec) final $0 content audit over every live chapter, with the existing code gates: raw LaTeX / editor leaks (texfix +
editor-token check), empty figures, duplicate figures within a chapter, exam tags and the importer's card check, aliases resolving to one
live card, and a takedown fallback on every web / Commons / owned figure. `--fix` repairs what it can at $0 and re-audits.
Usage: python -m features.witcards.engine.content_audit [--fix]"""
import json
import re
import sys
from collections import Counter, defaultdict

from .. import importer
from . import fallbacks, texfix, kit
from .core import db

EDITOR = re.compile(r"```|\*\*|\{\{\s*[a-z_]+\s*\}\}|<br|</?(?:p|div|span|b|i|em|strong|sup|sub|li|ul)>|\[citation|TODO|FIXME|lorem ipsum|\\\(|\\\[|\$\$", re.I)
FIELDS = ("title", "gist", "core", "shortcut", "insight", "trap", "example")  # "formula" is KaTeX source by design
TEXTFAM = {"cardface", "flow", "compare", "tree", "cycle", "timeline", "steps", "table", "textbox", "venn"}


MIN = {"timeline": ("events", 3), "flow": ("steps", 2), "cycle": ("steps", 3), "tree": ("children", 2), "compare": ("cols", 2),
       "numline": ("intervals", 1)}
MAXN = {"flow": ("steps", 5), "cycle": ("steps", 6), "tree": ("children", 4), "compare": ("cols", 3)}
TOK = re.compile(r"(?<![\w.])-?\d+(?:\.\d+)?(?![\w.])")


def _nums(x, out):
    if isinstance(x, bool) or x is None:
        return out
    if isinstance(x, (int, float)):
        out.add(float(x))
    elif isinstance(x, (list, tuple)):
        for y in x:
            _nums(y, out)
    elif isinstance(x, dict):
        for k, v in x.items():
            if k not in ("caption", "highlight", "title", "label", "labels", "text", "family", "kind", "dir", "name", "names"):
                _nums(v, out)
    return out


def _texts(spec) -> list:
    out = []
    for k in ("steps", "children", "events", "rows", "cols"):
        for v in spec.get(k) or []:
            if isinstance(v, str):
                out.append(v)
            elif isinstance(v, dict):
                out += [str(x) for x in v.values() if isinstance(x, str)]
            elif isinstance(v, (list, tuple)):
                out += [str(x) for x in v if isinstance(x, str)]
    for k in ("root", "title", "line"):
        if isinstance(spec.get(k), str) and spec[k].strip():
            out.append(spec[k])
    return out


def figure_problems(d: dict) -> list:
    """Root (iteration 93) $0 gates on a kit figure's stored spec: minimum elements per family, nothing silently dropped, boxes free of
    'Check:' / editor tokens / unbalanced brackets / cut titles, text that fits its box (real font metrics), a real line for point-to-line,
    and (Maths / Biology kit families) every number in the spec appears in the card's example or core."""
    from . import kit
    from .gold import _balanced
    f = d.get("figure") or {}
    sp = f.get("spec")
    if f.get("kind") != "kit" or not isinstance(sp, dict):
        return []
    fam, p = sp.get("family"), []
    if fam == "flow" and len([x for x in sp.get("steps") or [] if str(x).strip()]) == 2:
        h = re.sub(r"[^a-z0-9]+", " ", str(sp["steps"][0]).lower()).strip()
        tl = re.sub(r"[^a-z0-9]+", " ", str(d.get("title") or "").lower()).strip()
        if h and (h in tl or tl in h):  # root (iteration 96): 'title → one core sentence' is not a sequence
            p.append("title-flow: a 2-box flow whose first box is the title")
    if fam in ("flow", "cycle"):  # root (iteration 95): every step after the header box is a whole clause (finite verb or = / →)
        from .gold import fragment
        for st in (sp.get("steps") or [])[1:]:
            if isinstance(st, str) and (fragment(st) or re.match(r"(only |also |still )?(fails|applies|holds|works|gives|means|requires|depends|needs)\b", st.strip())):
                p.append(f"verbless step: {st[:50]!r}")  # iteration 96: a subjectless 'fails if ...' / 'only applies for ...' is cut too
    if fam == "cardface" and not str(sp.get("title") or sp.get("term") or "").strip():
        p.append("min-elements: cardface has no title")
    if fam == "cardface" and not sp.get("term"):  # root (iteration 97): the only card face is the key-fact panel
        p.append("old-cardface: not the key-fact panel")
    if fam == "cardface" and sp.get("line"):  # root (iteration 97)
        p.append("old-cardface: title box + sentence box (use the key-fact panel)")
    if fam == "cardface" and sp.get("term") and str(sp["term"]).lower() in str(sp.get("chip") or "").lower():
        p.append("old-cardface: the chip repeats the key term")
    if fam == "cardface" and sp.get("term") and (sp.get("chip") or not sp.get("gist")) and not _chip_ok(str(sp.get("chip") or "")):
        p.append("old-cardface: key-fact panel without a typed chip or the whole gist")
    if fam in MIN:
        k, lo = MIN[fam]
        have = [x for x in (sp.get(k) or []) if (str(x).strip() if not isinstance(x, dict) else any(str(v).strip() for v in x.values()))]
        if len(have) < lo:  # an empty box does not count as an element
            p.append(f"min-elements: {fam} has {len(have)} non-empty {k} (< {lo})")
    if fam in MAXN and len(sp.get(MAXN[fam][0]) or []) > MAXN[fam][1]:
        p.append(f"dropped: {fam} has more {MAXN[fam][0]} than it draws")
    ttl = re.sub(r"\s+", " ", str(d.get("title") or "")).strip().lower()
    for t in _texts(sp):
        tl = t.strip().lower()
        if tl.startswith("check"):
            p.append(f"editor: box starts with 'Check': {t[:40]!r}")
        if FRAG.match(t.strip()):
            p.append(f"cut phrase in box: starts with a bare verb (no subject): {t[:40]!r}")
        if LATEXRES.search(t):
            p.append(f"garbled label: raw LaTeX residue in {t[:40]!r}")
        if re.search(r"[₊₋][ₐₑₒₓₔₕₖₗₘₙₚₛₜ]", t):  # 'x₁₊ₓ₂' (a sub-script that swallowed the next term), not CₙH₂ₙ₊₂ or ν₊
            p.append(f"garbled label: subscript operator in {t[:40]!r}")
        from .gold import _dangling
        if _dangling(t) and len(t.split()) > 2:
            p.append(f"cut phrase in box: {t[:40]!r}")
        if EDITOR.search(t):
            p.append(f"editor token in box: {t[:40]!r}")
        if not _balanced(t):
            p.append(f"unbalanced bracket in box: {t[:40]!r}")
        rest = ttl[len(tl):].lstrip()
        if len(tl) >= 8 and tl != ttl and ttl.startswith(tl) and ttl[len(tl):len(tl) + 1] == " " and rest[:1].isalnum():
            p.append(f"cut title in box: {t[:40]!r}")
    if fam == "timeline":
        from .kit import _wrap
        for e in sp.get("events") or []:
            if isinstance(e, dict) and len(_wrap(str(e.get("label", "")), 14)) > 3:
                p.append(f"dropped: timeline label cut after 3 lines: {str(e.get('label'))[:40]!r}")
    if fam == "line2d" and sp.get("point"):
        x0, y0 = (float(v) for v in sp["point"][:2])
        for ln in sp.get("lines") or []:
            if isinstance(ln, (list, tuple)) and len(ln) >= 2 and abs(float(ln[0]) * x0 + float(ln[1]) - y0) < 1e-9:
                p.append("line2d: the point lies on its line (point-to-line distance 0 is not a figure)")
    try:
        L = kit.layout(sp)
        p += [f"overflow: {o[:60]}" for o in getattr(L, "overflow", [])]
    except Exception as e:  # noqa: BLE001
        p.append(f"render: {e!r}"[:80])
    if fam not in TEXTFAM and str(d.get("chapter_id", "")).startswith(("jee-math-", "neet-bio-")):  # Physics has its own value gate
        txt = " ".join(str(d.get(k) or "") for k in ("example", "core", "formula", "title", "gist"))
        have = {round(float(x), 3) for x in TOK.findall(txt)}
        have |= {round(float(a) / float(b), 3) for a, b in re.findall(r"(\d+(?:\.\d+)?)\s*/\s*(\d+(?:\.\d+)?)", txt) if float(b)}  # 5/10 is 0.5
        have |= {round(v / 100, 3) for v in list(have)} | {round(v * 100, 3) for v in list(have) if v < 1}  # 20 % is 0.2
        miss = sorted(v for v in _nums(sp, set()) if v not in (0.0, 1.0) and round(v, 3) not in have and round(-v, 3) not in have)
        if miss:
            p.append(f"value-match: spec numbers {miss[:5]} not in the card's example / core")
    return p


def _aliases(d):
    a = d.get("aliases") or []
    return json.loads(a) if isinstance(a, str) else a


G0DUR = re.compile(r"G[0₀]\b[^.]{0,25}?\d+(\.\d+)?\s*(h|hr|hrs|hour|hours)\b", re.I)


LATEXRES = re.compile(r"[\\^_{}]|\bint(?=d[a-zθ](?![a-z])|[a-z]\()|dxint|\bfrac\b")  # ∫_a^b, e^x, intdx, dxint (never "Constraint", "interval")


FRAG = re.compile(r"^(is|are|was|were|has|have|had|can|will|would|may|must|represents|means|gives|shows|becomes|remains|states|depends|occurs|refers)\b")


def audit() -> dict:
    W = db()["witcards"]
    idx = importer.chapter_index()
    live = list(W.find({"hidden": {"$ne": True}}, {"_id": 0}))
    ids = {d["id"] for d in live}
    issues = defaultdict(list)
    by_ch = defaultdict(list)
    alias_owner = defaultdict(set)
    for d in live:
        by_ch[d["chapter_id"]].append(d)
        for f in FIELDS:
            v = d.get(f)
            if isinstance(v, str) and EDITOR.search(v):
                issues["editor_leak"].append((d["id"], f, EDITOR.search(v).group(0)))
        for p in texfix.leaks(d):
            issues["latex_leak"].append((d["id"], p[:80]))
        ce = importer.check_card(d, idx)
        errs = [e for e in ce if e.startswith("exams") or "unknown chapter" in e]
        if errs:
            issues["exam_tag"].append((d["id"], errs))
        if not d.get("figure") and not (d.get("format") == "witcard.v1" and d.get("diagram")):  # root (iteration 93): zero null figures
            issues["null_figure"].append((d["id"], "no figure and no v1 diagram"))
        if any("too long" in e or " over " in e for e in ce):
            issues["field_length"].append((d["id"], [e for e in ce if "too long" in e or " over " in e]))
        for f in ("example", "core"):  # root (iteration 93): G0 is quiescent; it never has a duration
            if G0DUR.search(d.get(f) or "") or G0DUR.search(json.dumps((d.get("figure") or {}).get("spec") or {}, ensure_ascii=False)):
                issues["g0_duration"].append((d["id"], f))
                break
        fig = d.get("figure")
        if fig is not None:
            if not isinstance(fig, dict) or not (fig.get("key") or fig.get("image_url") or fig.get("url")):
                issues["empty_figure"].append((d["id"], str(fig)[:60]))
            elif fig.get("kind") in ("free", "owned") and not d.get("figure_prev"):
                issues["no_fallback"].append(d["id"])
        for a in _aliases(d):
            alias_owner[a].add(d["id"])
        for prob in figure_problems(d):
            issues["fig:" + prob.split(":")[0]].append((d["id"], prob[:110]))
    for d in W.find({"hidden": True}, {"_id": 0, "id": 1}):  # a retired card's id must resolve to one live card (stars, Important)
        if d["id"] not in alias_owner:
            issues["hidden_id_unresolved"].append(d["id"])
    for a, owners in alias_owner.items():
        if len(owners) > 1:
            issues["alias_ambiguous"].append((a, sorted(owners)))
        if a in ids:
            issues["alias_shadows_live_id"].append((a, sorted(owners)))
    for ch, cards in by_ch.items():
        seen = {}
        for d in cards:
            f = d.get("figure") or {}
            if f.get("family") in TEXTFAM:
                continue
            k = f.get("source_url") or f.get("key")
            if k and k in seen:
                issues["duplicate_figure"].append((ch, seen[k], d["id"], k[-40:]))
            elif k:
                seen[k] = d["id"]
    return {"live_cards": len(live), "live_chapters": len(by_ch), "issues": {k: v for k, v in issues.items()},
            "counts": dict(Counter({k: len(v) for k, v in issues.items()}))}


def fix_duplicates(W, rep: dict, n: Counter) -> None:
    """a chapter-duplicate figure -> its previous figure, else a text box; nothing is written when that IS the current figure."""
    for ch, _first, cid, _k in rep["issues"].get("duplicate_figure", []):
        d = W.find_one({"id": cid}, {"_id": 0})
        prev = d.get("figure_prev") or {}
        fb = prev if prev.get("key") and (prev.get("source_url") or prev.get("key")) != _k else fallbacks.text_box(d)
        if fb and fb == d.get("figure"):
            n["duplicate unchanged (skipped)"] += 1  # Phase 136 (root): idempotent - no write, no history row when nothing changes
            continue
        if fb:
            W.update_one({"id": cid}, {"$set": {"figure": fb, "figure_prev": d.get("figure")},
                                       "$push": {"figure_history": {"event": "audit: duplicate figure in chapter replaced"}}})
            n["duplicate replaced"] += 1


def fix(rep: dict) -> Counter:
    W, n = db()["witcards"], Counter()
    idx = importer.chapter_index()
    for cid, *_ in rep["issues"].get("null_figure", []):  # root (iteration 93): title + gist box, else the title alone
        d = W.find_one({"id": cid}, {"_id": 0})
        new = rebuild(dict(d, figure={"kind": "kit", "spec": {}}))
        if new:
            W.update_one({"id": cid}, {"$set": {"figure": new}, "$push": {"figure_history": {"event": "iteration-93 decision 2: null figure filled (" + new["family"] + ")"}}})
            n["null figure filled: " + new["family"]] += 1
    for cid, *_ in rep["issues"].get("latex_leak", []):
        d = W.find_one({"id": cid}, {"_id": 0})
        c = texfix.clean_card(dict(d))
        W.update_one({"id": cid}, {"$set": {f: c[f] for f in FIELDS if f in c and c[f] != d.get(f)}})
        n["latex cleaned"] += 1
    for cid, f, tok in rep["issues"].get("editor_leak", []):
        d = W.find_one({"id": cid}, {"_id": 0, f: 1})
        v = re.sub(r"\*\*|```|</?[a-z]+>|\{\{|\}\}", "", d[f]).replace("<br", " ")
        W.update_one({"id": cid}, {"$set": {f: v}})
        n["editor token removed"] += 1
    for cid, _errs in rep["issues"].get("exam_tag", []):
        d = W.find_one({"id": cid}, {"_id": 0, "exams": 1, "chapter_id": 1})
        ch = idx.get(d["chapter_id"])
        if ch:
            W.update_one({"id": cid}, {"$set": {"exams": sorted(set(e for e in d.get("exams") or [] if e in ("JEE", "NEET")) | {ch["exam"]})}})
            n["exam tag fixed"] += 1
    for cid, _ in rep["issues"].get("empty_figure", []):
        d = W.find_one({"id": cid}, {"_id": 0})
        fb = d.get("figure_prev") if (d.get("figure_prev") or {}).get("key") else fallbacks.text_box(d)
        W.update_one({"id": cid}, {"$set": {"figure": fb}} if fb else {"$unset": {"figure": ""}})
        n["empty figure replaced"] += 1
    fix_duplicates(W, rep, n)
    ww = lambda t: {w for w in re.findall(r"[a-z0-9]+", (t or "").lower()) if len(w) > 3}  # noqa: E731
    for hid in rep["issues"].get("hidden_id_unresolved", []):  # alias the retired card to its closest live card in the same chapter
        h = W.find_one({"id": hid}, {"_id": 0, "title": 1, "core": 1, "chapter_id": 1})
        hw = ww(f"{h.get('title')} {h.get('core')}")
        best = max(W.find({"chapter_id": h["chapter_id"], "hidden": {"$ne": True}}, {"_id": 0, "id": 1, "title": 1, "core": 1}),
                   key=lambda d: len(hw & ww(f"{d.get('title')} {d.get('core')}")) / max(1, len(hw | ww(f"{d.get('title')} {d.get('core')}"))),
                   default=None)
        if best:
            W.update_one({"id": best["id"]}, {"$addToSet": {"aliases": hid}})
            n["retired id aliased"] += 1
            print("  alias", hid, "→", best["id"], best["title"][:50], flush=True)
    for d in W.find({"hidden": {"$ne": True}, "figure.family": {"$in": ["kidney", "nephron"]}, "figure.spec": {"$exists": True}}, {"_id": 0}):
        fig = fallbacks.store_spec(d["figure"]["spec"], d["figure"].get("credit") or "Drawn by Wit Cards from the card's figure spec")
        if fig and fig["key"] != d["figure"].get("key"):  # root (iteration 93): kidney labels re-checked against NCERT, calyces drawn
            W.update_one({"id": d["id"]}, {"$set": {"figure": fig}})
            n["kidney/nephron re-rendered"] += 1
    figbad = sorted({cid for k, v in rep["issues"].items() if k.startswith("fig:") for cid, _ in v})
    for cid in figbad:
        d = W.find_one({"id": cid}, {"_id": 0})
        new = trim_steps(d) or rebuild(d)
        if new and d.get("figure_locked") and new.get("family") != (d["figure_locked"].get("figure") or {}).get("family"):
            continue  # root (iteration 100): a named fix owns this figure - fix it within its family or leave it
        if new:
            W.update_one({"id": cid}, {"$set": {"figure": new, "figure_prev": d.get("figure_prev") or (d["figure"] if d["figure"].get("kind") != "kit" else None)},
                                       "$push": {"figure_history": {"event": "iteration-93 gate: figure rebuilt at $0", "old_family": d["figure"].get("family")}}})
            n["figure rebuilt: " + new.get("family", "?")] += 1
        else:  # root (iteration 93, decision 2): never a null figure - the failing one stays and the audit keeps reporting it
            n["no honest replacement (kept, still reported)"] += 1
    if rep["issues"].get("no_fallback"):
        n.update(fallbacks.build())
    return n


PAIR = re.compile(r"\(\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)\s*\)")
YEAR = re.compile(r"\b(1[5-9]\d\d|20\d\d)\b")


def trim_steps(d: dict) -> dict | None:
    """Root (iteration 94): when the only fault is a cut step, drop just those steps (the rest of the figure stays) if the
    family's minimum still holds; the result must pass every gate."""
    sp = (d.get("figure") or {}).get("spec") or {}
    fam = sp.get("family")
    probs = figure_problems(d)
    if fam not in TEXTFAM or not probs or not all(p.startswith("cut phrase") for p in probs):
        return None
    from .gold import _dangling
    key = {"flow": "steps", "cycle": "steps", "tree": "children"}.get(fam)
    if not key:
        return None
    keep = [x for x in sp.get(key) or [] if not (isinstance(x, str) and (_dangling(x) or FRAG.match(x.strip())))]
    if len(keep) == len(sp.get(key) or []) or len(keep) < MIN.get(fam, (key, 2))[1]:
        return None
    new = fallbacks.store_spec({**sp, key: keep}, d["figure"].get("credit") or "Drawn by Wit Cards from the card")
    return new if new and not figure_problems(dict(d, figure=new)) else None


_LABELS: dict = {}
GENERIC_CALLOUT = {"male", "female", "growth", "menstrual", "primary", "secondary", "object", "image", "time", "input", "output",
                   "start", "end", "result", "step", "phase", "cell", "energy", "light", "water", "heat", "force", "mass"}


def _labels(fam: str) -> list:
    """The text labels of a kit family's default drawing ($0, cached)."""
    if fam not in _LABELS:
        try:
            g = kit.layout({"family": fam})
            _LABELS[fam] = [re.sub(r"<[^>]+>", "", m).strip() for m in re.findall(r"<text[^>]*>(.*?)</text>", "".join(g.parts))]
        except Exception:
            _LABELS[fam] = []
    return _LABELS[fam]


def callout_figure(d: dict, used: set) -> dict | None:
    """Root (iteration 96): a depth card gets the chapter's verified kit diagram with ITS structure / phase called out, if a label
    of one of the chapter's diagrams names the card's subject; else None (the caller uses the card-face box)."""
    W = db()["witcards"]
    fams = {f for f in W.distinct("figure.spec.family", {"chapter_id": d["chapter_id"], "hidden": {"$ne": True}, "figure.kind": "kit"})
            if f and f not in TEXTFAM and f in kit.DRAW}
    ttl = str(d.get("title") or "").lower()
    txt = ttl + " " + str(d.get("gist") or "").lower()
    best, score = None, None
    for f in sorted(fams):
        for lab in _labels(f):
            term = re.sub(r"^[\d\s×x+]+", "", re.split(r"[:(→=]", lab)[0]).strip().lower()
            if len(term) >= 4 and term not in GENERIC_CALLOUT and re.search(r"\b" + re.escape(term) + r"\b", txt) and (f, term) not in used:
                sc = (bool(re.search(r"\b" + re.escape(term) + r"\b", ttl)), len(term))  # the title's subject beats a gist mention
                if not score or sc > score:
                    best, score = (f, term), sc
    if not best:
        return None
    from .gold import scripts
    sp = {"family": best[0], "callout": best[1], "caption": scripts(re.split(r"[:(]", str(d.get("title") or ""))[0].strip())[:60]}
    fig = fallbacks.store_spec(sp, "Drawn by Wit Cards (NCERT diagram, this card's part called out)")
    if fig and not figure_problems(dict(d, figure=fig)):
        used.add(best)
        return fig
    return None


CHIP_UNIT = r"(?:cm|mm|µm|nm|m|km|kg|mg|g|mL|ml|L|days?|weeks?|months?|years?|hours?|minutes?|seconds?|%|million|billion|°C|K|J|kJ|eV|N|W|V|A|Ω|mol|Pa|atm|Hz|chromosomes|pairs?)"
SUBJ_OF = {"bio": "bio", "chem": "chem", "phy": "phy", "math": "math"}


def _chip_ok(t: str) -> bool:
    from .gold import _dangling
    t = t.strip()
    from .textgate99 import chip_bad  # root (iteration 100): one strict chip rule for the builder and the gate
    from .chips101 import kind  # root (iteration 101): only typed chips
    return 3 <= len(t) <= 44 and not _dangling(t) and not chip_bad(t) and bool(kind(t))


def keyfact_specs(d: dict) -> list:
    """Root (iteration 97): the card-face key-fact panel, built from the card at $0 - term = the title's subject, chip = the card's
    key number, contrast, formula or defining phrase (from gist, then core). Returns candidates, best first."""
    from .gold import scripts
    title = re.sub(r"\s+", " ", str(d.get("title") or "")).strip()
    term = scripts(re.split(r"\s*[:–—]\s*", title)[0].strip()) or scripts(title)
    if len(term) > 70:  # a very long title: its first clause (never a cut-off word run)
        term = re.split(r"\s+(?:and|in|of|for|with|on)\s+", term)[0]
    subj = SUBJ_OF.get(str(d.get("chapter_id", "")).split("-")[1], "")
    from . import chips101  # root (iteration 101): typed chips only, never words cut from a sentence
    out = [{"family": "cardface", "term": term, "chip": c, "subject": subj, "chip_kind": k} for k, c in chips101.chips(d, scripts, term)[:4]]
    gist = scripts(re.sub(r"\$([^$]*)\$", r"\1", str(d.get("gist") or ""))).strip()
    if gist:  # no chip fits: the key term large and the whole gist below it
        out.append({"family": "cardface", "term": term, "chip": "", "gist": gist, "subject": subj})
    return out


def rebuild(d: dict) -> dict | None:
    """$0 rebuild from the card's own content: a point-to-line spec whose point is on the line becomes the distance between the example's
    two points; an empty timeline takes the dated sentences of the card (≥ 3) ; anything else becomes the (fixed) concept text box.
    The result must pass every gate, otherwise None."""
    from .gold import _fit
    sp = (d.get("figure") or {}).get("spec") or {}
    cands = []
    ex = f"{d.get('example') or ''} {d.get('core') or ''}"
    if sp.get("family") == "line2d":
        pts = PAIR.findall(d.get("example") or "")
        if len(pts) >= 2:
            cands.append({"family": "dist2d", "P": [float(v) for v in pts[0]], "Q": [float(v) for v in pts[1]]})
        cands.append({k: v for k, v in sp.items() if k != "point"})
    if sp.get("family") == "timeline":
        ev = []
        for sent in re.split(r"(?<=[.;])\s+", ex):
            m = YEAR.search(sent)
            if m:
                lab = _fit(re.sub(r"\s+", " ", YEAR.sub("", sent)).strip(" ,.;:()"), 30)
                if lab:
                    ev.append({"t": m.group(1), "label": lab})
        ev = list({e["t"]: e for e in ev}.values())
        if len(ev) >= 3:
            cands.append({"family": "timeline", "events": sorted(ev, key=lambda e: e["t"])[:5]})
    tb = fallbacks.concept_figure(d)
    if tb:
        cands.append(tb)
    # root (iteration 93, decision 2): never a null figure - title + gist box, else the title alone (card face)
    from .gold import scripts
    ttl = scripts(re.sub(r"\s+", " ", str(d.get("title") or "")).strip())
    gist = scripts(_fit(str(d.get("gist") or ""), 120))
    cands += keyfact_specs(d)  # iteration 97: the key-fact panel, never 'title box + sentence box'
    if ttl:
        cands.append({"family": "cardface", "title": re.sub(r"\s+", " ", re.sub(r"[\\^_{}\[\]()'\"“”‘’]", " ", ttl)).strip()})  # never a null figure
    for c in cands:
        fig = fallbacks.store_spec(c, "Drawn by Wit Cards from the card")
        if fig and not figure_problems(dict(d, figure=fig)):
            return fig
    return None


if __name__ == "__main__":
    r = audit()
    print("AUDIT", json.dumps(r["counts"]), r["live_chapters"], r["live_cards"], flush=True)
    for k, v in r["issues"].items():
        print(" ", k, v[:5], flush=True)
    if "--fix" in sys.argv and r["counts"]:
        print("FIX", dict(fix(r)), flush=True)
        r2 = audit()
        print("REAUDIT", json.dumps(r2["counts"]), flush=True)
        for k, v in r2["issues"].items():
            print(" ", k, v[:5], flush=True)


def _fit_gist(d: dict) -> str:
    """The card's gist as one whole phrase for a box line (iteration 95), else ''."""
    from .gold import _fit
    return _fit(str(d.get("gist") or ""), 120)
