"""Root (iteration 98): the figure ladder for DEPTH cards (breadth keeps its full ladder):
  a) a highlight variant of a verified chapter kit diagram, when the card's subject is a part / structure / stage / label in it ($0:
     the live card's verified spec + a callout with its leader line, checked by the kit's own callout/leader gate);
  b) web photo + vision scoring ONLY for a structure / organism / specimen / experiment / apparatus fact with no kit diagram;
  c) otherwise the key-fact card face."""
import re

from .core import db

PHOTO_TYPES = {"structure/label", "example organism", "named scientist/experiment", "structure", "organism", "experiment", "apparatus", "specimen"}
NOT_DIAGRAM = {"cardface", "flow", "compare", "tree", "venn", "cycle", "timeline", "steps", "table", "textbox", "graph", "molecule"}


def diagrams(ch: str) -> dict:
    """family -> {"spec": a live card's verified spec, "labels": the parts it labels (anchors)} for the chapter's kit diagrams."""
    from . import kit
    out = {}
    for c in db()["witcards"].find({"chapter_id": ch, "hidden": {"$ne": True}, "figure.kind": "kit"}, {"_id": 0, "figure.spec": 1}):
        sp = dict((c.get("figure") or {}).get("spec") or {})
        fam = sp.get("family")
        if not fam or fam in NOT_DIAGRAM or fam in out:
            continue
        sp.pop("callout", None)
        try:
            g = kit.Svg()
            kit.draw(g, sp)
        except Exception:  # noqa: BLE001 - a spec that no longer draws is simply not offered
            continue
        labels = {k for k in (getattr(g, "anchors", {}) or {}) if len(k) > 2}
        if fam in kit.LABEL_IS_PART:  # the label IS the part (chain boxes, phase bars): its short box labels can be highlighted
            import html
            labels |= {html.unescape(re.sub(r"<[^>]+>", "", t)).strip().lower() for t in re.findall(r"<text[^>]*>(.*?)</text>", g.svg())}
            labels = {x for x in labels if 2 < len(x) <= 22}
        out[fam] = {"spec": sp, "labels": sorted(labels)}
    return out


def prompt(dg: dict) -> str:
    lst = "\n".join(f"- {f}: {', '.join(v['labels'][:40])}" for f, v in dg.items() if v["labels"]) or "- (none)"
    tpl = ", ".join(f for f, v in dg.items() if not v["labels"])
    return ("\n\nFIGURE for each card, in this order of preference:\n"
            "a) when the card's subject is a part, structure, stage or label shown in one of these VERIFIED chapter diagrams, "
            'fig = "<diagram>:<that exact label>" (the diagram is drawn with that part highlighted):\n' + lst + "\n"
            + (f'   or fig = "<template>" when one of the chapter\'s verified templates draws THIS card\'s own case: {tpl}\n' if tpl else "")
            + 'b) else fig = "photo:<thing, 2-4 words>" ONLY when the fact is about a structure, organism, specimen, experiment or '
            "apparatus that a real photograph shows;\n"
            'c) else fig = "cardface" (the key-fact panel).')


def apply(ideas: dict, briefs: dict, types: dict, dg: dict, figplan: dict, raw: dict) -> dict:
    """After the plan: preset highlight specs (a), photo only for photo-type facts (b), the rest card faces (c). Returns
    {idea: preset spec} for the (a) ideas (no pre-flight spend for them) and records the mix."""
    from . import kit
    preset, mix = {}, {"highlight": 0, "photo": 0, "cardface": 0, "template": 0}
    for k, lst in ideas.items():
        bl = briefs.get(k) or []
        figs = {str(x.get("idea")): str(x.get("fig") or "") for x in (raw.get(k) or []) if isinstance(x, dict)}
        for n, idea in enumerate(lst):
            brief = bl[n] if n < len(bl) else ""
            t = types.get(brief, "")
            f = figs.get(idea, figplan.get(idea, ""))
            m = re.match(r"^\s*([a-z0-9_]+)\s*:\s*(.+)$", f) if not f.startswith("photo:") else None
            if m and m.group(1) in dg:
                part = m.group(2).strip().lower()
                lab = next((lb for lb in dg[m.group(1)]["labels"] if lb == part), None) or next(
                    (lb for lb in dg[m.group(1)]["labels"] if part in lb or lb in part), None)
                if lab:
                    sp = {**dg[m.group(1)]["spec"], "callout": lab}
                    g = kit.Svg()
                    kit.draw(g, sp)
                    if not getattr(g, "overflow", None):  # the kit's own gate: the callout names a label and has its leader line
                        preset[idea], figplan[idea] = sp, sp["family"]
                        mix["highlight"] += 1
                        continue
            if figplan.get(idea, "").startswith("photo:") and t in PHOTO_TYPES:
                mix["photo"] += 1
                continue
            if figplan.get(idea) in kit.FAMILIES and figplan.get(idea) not in NOT_DIAGRAM and figplan.get(idea) in dg:
                mix["template"] += 1  # the chapter's verified template drawing the card's own case
                continue
            figplan[idea] = "cardface"
            mix["cardface"] += 1
    LAST_MIX.clear()
    LAST_MIX.update(mix)
    return preset



def tally(ideas: dict, figplan: dict):
    """FULL ladder (JEE fill): the plan's own choices - template (capflight draws + judges it), photo / concept (web lane, >= 8),
    else card face. Only recorded; nothing is overridden."""
    from . import kit
    mix = {"template": 0, "photo": 0, "concept": 0, "cardface": 0}
    for lst in ideas.values():
        for idea in lst:
            f = figplan.get(idea, "concept")
            k = "photo" if f.startswith("photo:") else "template" if f in kit.FAMILIES and f != "cardface" else "cardface" if f == "cardface" else "concept"
            mix[k] += 1
    LAST_MIX.clear()
    LAST_MIX.update(mix)


LAST_MIX: dict = {}
