"""Root (CTO decision): CAPABILITY pre-flight. Before any drafting, every planned idea whose figure is a Kit template gets a concrete
spec for its own case (one cheap batched text call), is rendered and code-gated ($0), and the survivors are judged in ONE batched
vision call on contact sheets. Ideas whose template fails are re-assigned (Commons photo or concept) BEFORE drafting; survivors carry
their judged spec into drafting, so the card's example is written on the figure's numbers (figure-first)."""
import base64
import io
import json
import re

from . import kit

JUDGE_RULE = ("\nJudge each tile as strictly as an examiner checking ONE card: PASS only if it shows THAT idea's own set-up or case (a "
              "picture that would suit a neighbouring idea better FAILS), every drawn number fits the idea, curves and paths are "
              "physically right and smooth, and the text is clean (no overlap, nothing cut). The tiles are independent: related ideas "
              "may rightly share a template, so never fail a tile for resembling another tile. Before failing a number or count, do "
              "the arithmetic (e.g. n = 3 has 9 orbitals, 18 electrons). When unsure about the science, FAIL. ")
SHEET = 6  # tiles per contact sheet (3 x 2): large enough to judge like a single card


def _specs(run, items: list, doc: str) -> dict:
    from .gold import _json
    lines = "\n".join(f"{n}) [{fam}] {idea}" for n, (idea, fam) in enumerate(items))
    r = _json(run.ai("text", "gemini", "gemini-3-flash-preview", "Reply with JSON only.",
                     "Each revision-card idea below is assigned a Kit figure template [in brackets]. Write that template's spec for THIS "
                     "idea's own case: every numeric parameter set to realistic values for the idea (the card's worked example will be "
                     "written on these same numbers), plus \"caption\" (<= 60 chars) naming the exact case. If the template cannot show "
                     "this idea, reply null for it.\n" + doc + "\n\nIdeas:\n" + lines +
                     '\nReply {"specs": [{"n": 0, "figure": {...} | null}, ...]}', est=0.012, params={"max_tokens": 24000}))
    out = {}
    for x in (r or {}).get("specs") or []:
        if isinstance(x, dict) and isinstance(x.get("n"), int) and isinstance(x.get("figure"), dict):
            out[x["n"]] = x["figure"]
    return out


def _code_ok(idea: str, fam: str, spec: dict) -> bool:
    from .figgate2 import direction_problems, molecule_problems
    if spec.get("family") != fam or kit.validate(spec):
        return False
    try:
        if kit.collisions(kit.layout(spec)):
            return False
    except Exception:  # noqa: BLE001 -- a spec the renderer cannot draw
        return False
    card = {"title": idea, "gist": idea}
    return not (molecule_problems(card, spec) + direction_problems(card, spec))


def _sheets(tiles: list) -> list[str]:
    from PIL import Image, ImageDraw
    out = []
    for g in range(0, len(tiles), SHEET):
        im = Image.new("RGB", (3 * 490, 2 * 350), "white")
        d = ImageDraw.Draw(im)
        for k, (n, raw) in enumerate(tiles[g:g + SHEET]):
            t = Image.open(io.BytesIO(raw)).convert("RGB")
            t.thumbnail((480, 320))
            x, y = (k % 3) * 490, (k // 3) * 350
            im.paste(t, (x + 5, y + 22))
            d.rectangle([x + 2, y + 2, x + 50, y + 20], fill="black")
            d.text((x + 8, y + 5), f"#{n}", fill="white")
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=70)
        out.append(base64.b64encode(buf.getvalue()).decode())
    return out


def capability(run, ideas: dict, figplan: dict, doc_for) -> dict:
    """{idea: spec} for ideas whose template drew their own case; figplan is updated in place for the re-assigned ones."""
    from .figures import KIT_SYS, VISION
    from .famfit import fits
    for v in ideas.values():  # root (18 Dec): a family takes only the ideas its spec can draw exactly; the rest go to the second pass
        for i in v:
            if figplan.get(i) in kit.FAMILIES and not fits(figplan[i], i):
                figplan[i] = "concept"
    items = [(i, figplan[i]) for v in ideas.values() for i in v if figplan.get(i) in kit.FAMILIES]
    if not items:
        return {"specs": {}, "report": {"template_planned": 0}}
    specs = _specs(run, items, doc_for(tuple(dict.fromkeys(f for _, f in items))))
    ok_code, tiles = {}, []
    for n, (idea, fam) in enumerate(items):
        sp = specs.get(n)
        if sp and _code_ok(idea, fam, sp):
            try:
                tiles.append((n, kit.render(sp)[0]))
                ok_code[n] = sp
            except Exception:  # noqa: BLE001
                pass
    passed, why = set(), {}
    for g0 in range(0, len(tiles), SHEET):  # one cheap call per 6-tile sheet: a long multi-image call loses track of the numbers
        chunk = tiles[g0:g0 + SHEET]
        listing = "\n".join(f"#{n}: {items[n][0]}" for n, _ in chunk)
        r = run.ai("vision", *VISION, KIT_SYS,
                   "Each numbered tile is a code-drawn diagram for the revision-card idea with the same number:\n" + listing +
                   JUDGE_RULE +
                   'Reply {"pass": [numbers that pass], "fail": {"number": "reason in <= 12 words"}}', images=_sheets(chunk), est=0.004)
        m = re.search(r'"pass"\s*:\s*\[([^\]]*)\]', r or "")
        passed |= {int(x) for x in re.findall(r"\d+", m.group(1))} if m else set()
        for k, v in re.findall(r'"(\d+)"\s*:\s*"([^"]*)"', r or ""):
            if int(k) < len(items):
                why[items[int(k)][0]] = v
    good = {items[n][0]: ok_code[n] for n in ok_code if n in passed}
    for n, (idea, fam) in enumerate(items):
        if idea not in good:  # re-assigned before drafting: a licensed photo of the idea, else the concept figure
            figplan[idea] = "concept"
    report = {"template_planned": len(items), "spec_written": len(specs), "code_ok": len(ok_code), "judged_ok": len(good),
              "ideas": sum(len(v) for v in ideas.values()),
              "template_coverage_after": round(len(good) / max(1, sum(len(v) for v in ideas.values())), 3)}
    return {"specs": good, "report": report, "why": why}


def save(path: str, res: dict):
    json.dump(res, open(path, "w"), ensure_ascii=False, indent=0)


def second_pass(run, cres: dict, ideas: dict, figplan: dict, families: tuple, doc_for) -> dict:
    """Root: failed / concept ideas are RE-ASSIGNED before drafting. One batched text call picks, for each idea, the chapter template
    that draws its own case (told the judge's reason when it failed) and writes its spec; the survivors pass the same code gates and
    the same per-sheet strict judge. Merged into cres (specs, figplan, report)."""
    from .figures import KIT_SYS, VISION
    good, why = cres.get("specs") or {}, cres.get("why") or {}
    flat = [i for v in ideas.values() for i in v]
    todo = [i for i in flat if i not in good and not str(figplan.get(i, "")).startswith("photo:")][:80]
    if not todo:
        return cres
    from .gold import _json
    fams = [f for f in families if f in kit.FAMILIES]
    from .famfit import allowed, fits, SUBJECT
    if SUBJECT[0] == "maths":  # each idea may only take a family whose cues it carries; an idea with none stays a text box
        todo = [i for i in todo if allowed(fams, i)]
        if not todo:
            return cres
    lines = "\n".join(f"{n}) {i}" + (f"  [only: {', '.join(allowed(fams, i))}]" if SUBJECT[0] == "maths" else "")
                      + (f"  [previous figure failed: {why[i]}]" if i in why else "") for n, i in enumerate(todo))
    r = _json(run.ai("text", "gemini", "gemini-3-flash-preview", "Reply with JSON only.",
                     "For each revision-card idea below choose the ONE Kit template from this chapter's list that draws THIS idea's own "
                     "set-up or case (not a neighbouring idea), and write its spec with realistic values plus \"caption\" (<= 60 chars). "
                     "Use the reason given when a previous figure failed. If no template truly shows the idea, reply null.\n"
                     + doc_for(tuple(fams)) + "\n\nIdeas:\n" + lines + '\nReply {"specs": [{"n": 0, "figure": {...} | null}, ...]}',
                     est=0.012, params={"max_tokens": 24000}))
    items, tiles, ok_code = [], [], {}
    for x in (r or {}).get("specs") or []:
        if isinstance(x, dict) and isinstance(x.get("n"), int) and 0 <= x["n"] < len(todo) and isinstance(x.get("figure"), dict):
            sp = x["figure"]
            idea = todo[x["n"]]
            if sp.get("family") in fams and fits(sp["family"], idea) and _code_ok(idea, sp["family"], sp):
                try:
                    tiles.append((len(items), kit.render(sp)[0]))
                    ok_code[len(items)] = sp
                    items.append((idea, sp["family"]))
                except Exception:  # noqa: BLE001
                    pass
    passed = set()
    for g0 in range(0, len(tiles), SHEET):
        chunk = tiles[g0:g0 + SHEET]
        listing = "\n".join(f"#{n}: {items[n][0]}" for n, _ in chunk)
        rr = run.ai("vision", *VISION, KIT_SYS,
                    "Each numbered tile is a code-drawn diagram for the revision-card idea with the same number:\n" + listing + JUDGE_RULE +
                    'Reply {"pass": [numbers that pass], "fail": {"number": "reason in <= 12 words"}}', images=_sheets(chunk), est=0.004)
        m = re.search(r'"pass"\s*:\s*\[([^\]]*)\]', rr or "")
        passed |= {int(v) for v in re.findall(r"\d+", m.group(1))} if m else set()
        for k, v in re.findall(r'"(\d+)"\s*:\s*"([^"]*)"', rr or ""):
            if int(k) < len(items):
                why[items[int(k)][0]] = v
    cres["why"] = why
    added = 0
    for n, sp in ok_code.items():
        if n in passed:
            good[items[n][0]] = sp
            figplan[items[n][0]] = items[n][1]
            added += 1
    cres["specs"], cres["figplan"] = good, dict(figplan)
    rep = cres.setdefault("report", {})
    rep["second_pass_added"] = rep.get("second_pass_added", 0) + added
    rep["judged_ok"] = len(good)
    rep["template_coverage_after"] = round(len(good) / max(1, len(flat)), 3)
    return cres
