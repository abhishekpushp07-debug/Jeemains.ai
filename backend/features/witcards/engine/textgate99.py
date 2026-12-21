"""Root (iteration 99): $0 text / figure gates across ALL live cards (corruption left by the numfix rewrite and the flow / card-face
builders):
  split_decimal  - a digit, '. ', then a digit ('3.33. 67 < 3.33')
  paren          - an unbalanced ')' / '(' in a field, or a fragment that starts with a digit and ')' ('3°), and ...')
  latex_word     - a LaTeX command word between math symbols ('E cap F', 'x le 5')
  angle_fig      - an angle figure whose angle is not one the card works with ('45°' drawn, '40° 20′' worked)
  weak_chip      - a card-face chip that states no fact, number or contrast ('Product of these two values')
  weak_step      - a flow box that is an editor's aside or an anaphoric fragment ('Note that if r = -1')
  title_step     - a flow box that is the title with its function notation stripped ('k = B = A' from 'k(AB) = (kA)B = A(kB)')
"""
import json
import re

from .core import db

FIELDS = ("title", "gist", "core", "shortcut", "insight", "trap", "example")
SPLIT_DEC = re.compile(r"(?<![\d.])(\d+)\.\s(\d{1,3})(?=\s*(?:[a-zµ°′]{1,4}\s*)?(?:[<>=≤≥≠]|\b(?:and|is|vs)\b))")  # '3.33. 67 <': a decimal broken by a space before a comparison
ORPHAN = re.compile(r"(?:^|(?<=[.!?]\s))(?:0\d+\b|\d+\s*[+−×/=]\s*\d+\.\d)")  # iteration 100: '... cm. 44 + 0.02 = ...', '... ). 047 rad' - a decimal cut at its point
FRAG = re.compile(r"(?:^|[.;]\s+)\d+°[\d°′'″\s]{0,6}\)|(?:^|[.;]\s+)\d+(?:\.\d+)?\),")  # '3°), and' / '7.1) = ' fragments
LATEX = {"cap": "∩", "cup": "∪", "setminus": "∖", "le": "≤", "leq": "≤", "ge": "≥", "geq": "≥", "cdot": "·", "neq": "≠", "ne": "≠",
         "infty": "∞", "subseteq": "⊆", "subset": "⊂", "frac": None, "sqrt": None}
SETOP = r"(?<![A-Za-z])([A-Z]′?'?\)?|\))\s+(cap|cup|subseteq|subset|setminus)\s+(\(?[A-Z∅])(?![a-z])"  # 'E cap F', '(A cup B)'
RELOP = r"(?<![A-Za-z])([A-Za-z0-9]′?\)?)\s+(leq|geq|le|ge|neq|ne|cdot|frac|sqrt|infty)\s+(\(?[A-Za-z0-9∞])(?![a-z]{2})"
LATEX_RE = re.compile(SETOP + "|" + RELOP)
WEAK = re.compile(r"\b(these|this|those|them|it|such|the above|following|former|latter)\b|^(note|identical|similar|same as|also|thus|hence|then|and|or|but|so|which|where|while|because|in contrast|however|moreover|therefore|unlike)\b", re.I)


def _weak(t: str) -> bool:
    from .gold import _dangling
    t = str(t).strip()
    return bool(WEAK.search(t)) or _dangling(t) or bool(re.search(r"\b(that|which|who|raises|lowers|than|of|to|for|with|and|or)$", t, re.I))


ANGLE_FAM = {"unitcircle", "angle", "triangle", "trigratio", "radian"}
DEG = re.compile(r"(\d{1,3}(?:\.\d+)?)\s*°\s*(?:(\d{1,2})\s*['′])?")


CHIP_TAIL = re.compile(r"([,:;\-–—+−×=/∩∪≤≥<>(\[{.…]|\b(the|a|an|of|to|in|on|at|for|with|by|from|as|and|or|than|into|over|under|between|"
                       r"its|their|is|are|was|be|open|closed|which|that|this|these))$", re.I)
CHIP_GENERIC = re.compile(r"^(simplify|measure of|defined (in|as|by)|used (to|for|in)|known as|helps?|refers? to|consider|note|find|calculate|"
                          r"apply|use|identical|similar|same as|related to|based on|depends on|involves?|part of|type of|kind of|example of|"
                          r"product of these|sum of these)\b", re.I)


def chip_bad(t: str) -> str:
    """'' for a good card-face chip (a complete phrase stating a fact / number / contrast), else the reason (root, iteration 100)."""
    t = str(t or "").strip()
    if not t:
        return "empty"
    if not _bal(t) or t.count("[") != t.count("]") or t.count("(") != t.count(")"):
        return "unbalanced bracket"
    if CHIP_TAIL.search(t):
        return "trailing punctuation / operator / article / preposition"
    if CHIP_GENERIC.search(t) or _weak(t):
        return "generic / anaphoric phrase"
    if len(t) > 44:
        return "does not fit"
    return ""


def _bal(t: str) -> bool:
    t = re.sub(r"(?<=\s)'[\[\]()]'|(?<=\s)[\[\]()](?= as ')", " ", t)  # brackets named as characters ('( as included')
    L = r"(?:^|(?<=[.:;]\s))"
    if (re.search(L + r"1\)\s", t) and re.search(L + r"2\)\s", t)) or (re.search(L + r"i\)\s", t) and re.search(L + r"ii\)\s", t)):
        t = re.sub(L + r"(?:\d{1,2}|[ivx]{1,4})\)\s", " ", t)  # a real numbered list (1) ... 2) ...) - never a lone '7) and'
    t = re.sub(L + r"(?:\d{1,2}|[ivx]{1,4}|[a-h])\)\s(?=[A-Z])", " ", t)  # '1) Moles ...', '(ii) ...' list numbering
    t = re.sub(r"[\[(]\s*[-−+]?[\w./π√∞°+−-]+\s*,\s*[-−+]?[\w./π√∞°+−-]+\s*[\])]", "", t)  # half-open intervals [a, b) / (a, b]
    for _ in range(12):  # innermost pairs out
        t2 = re.sub(r"\([^()]*\)|\[[^\[\]]*\]", "", t)
        if t2 == t:
            break
        t = t2
    d = 0
    for ch in t:
        d += (ch == "(") - (ch == ")")
        if d < 0:
            return False
    return d == 0


def _angles(txt: str) -> set:
    return {round(float(a) + (int(m) / 60 if m else 0), 2) for a, m in DEG.findall(txt)}


# root (20 Dec) source-conflict rule: NCERT Lab Manual XI Ex 11 prints "Epigynous ... e.g., mustard, China rose" and "Hypogynous ... e.g.,
# sunflower" - reversed. The textbook rules (kebo105 5.6): "superior, e.g., mustard, china rose and brinjal"; inferior "...the ray florets
# of sunflower". A sentence restating the reversal is rejected; a negated / corrective sentence ("not", "never", "rather") passes.
_OV_A = re.compile(r"mustard|china rose|hibiscus|brinjal", re.I)
_OV_B = re.compile(r"sunflower|helianthus", re.I)
_OV_NEG = re.compile(r"\b(?:not|never|rather than|instead of|mistaken|wrongly|erratum|reversed)\b", re.I)


def ovary_conflict(t: str) -> bool:
    for s in re.split(r"(?<=[.;!?])\s+|\n", t or ""):
        if _OV_NEG.search(s):
            continue
        if (_OV_A.search(s) and re.search(r"epigyn|inferior", s, re.I)) or (_OV_B.search(s) and re.search(r"hypogyn|superior", s, re.I)):
            return True
    return False



def check(c: dict) -> dict:
    out = {}
    for f in FIELDS:
        t = str(c.get(f) or "")
        if str(c.get("chapter_id") or "").startswith("neet-bio") and re.search(r"\bJEE\b", t):  # root (iteration 105): Biology is NEET
            out.setdefault("bio_mentions_jee", []).append(f)
        if SPLIT_DEC.search(t) or ORPHAN.search(t):
            out.setdefault("split_decimal", []).append(f)
        if not _bal(t):  # a digit-')' fragment ('3°), and') always leaves the brackets unbalanced; a balanced 'O.N. -1),' is fine
            out.setdefault("paren", []).append(f)
        if LATEX_RE.search(t):
            out.setdefault("latex_word", []).append(f)
        if ovary_conflict(t):  # root (20 Dec): the textbook outranks the Lab Manual's reversed ovary-position examples
            out.setdefault("ovary_source_conflict", []).append(f)
    if isinstance(c.get("formula"), str) and c["formula"]:  # root (20 Dec): a unit set in math italic right after a number - FLAG only
        from .texscan76 import unit_hits
        multi, single = unit_hits(c["formula"])
        if multi:
            out["formula_unit"] = multi  # cm, μm, °C, ... : write 25\,\mu\mathrm{m}
        if single:
            out["unit_review"] = single  # m, g, s, K, V ... after a number: a unit or a variable (2g, 4s, 2K)? a human decides
    sp = (c.get("figure") or {}).get("spec") or {}
    fam = sp.get("family")
    boxes = [str(x) for x in (sp.get("steps") or [])] + ([str(sp["chip"])] if sp.get("chip") else []) + ([str(sp["caption"])] if sp.get("caption") else [])
    for b in boxes:
        if LATEX_RE.search(b):
            out.setdefault("latex_word", []).append("figure")
        if not _bal(b) or FRAG.search(b):
            out.setdefault("paren", []).append("figure")
    if fam == "cardface" and sp.get("term"):  # root (iteration 101): a chip is typed (number / formula / symbol / noun phrase) or absent
        from .chips101 import kind
        if sp.get("chip") and not kind(str(sp["chip"])):
            out["weak_chip"] = [f"{sp.get('chip')} (not a typed chip: {chip_bad(sp.get('chip')) or 'free text'})"]
        elif not sp.get("chip") and not str(sp.get("gist") or "").strip():
            out["weak_chip"] = ["no chip and no gist"]
    if fam == "flow":
        for s in sp.get("steps") or []:
            if _weak(s):
                out.setdefault("weak_step", []).append(s)
        t = str(c.get("title") or "")
        if re.search(r"[A-Za-z]\(", t) and sp.get("steps") and re.search(r"(?<![A-Za-z(])[A-Za-z]\s*=\s*[A-Z]\s*=", str(sp["steps"][0])):
            out["title_step"] = [sp["steps"][0]]
        elif re.search(r"\b[A-Z]\([^)]*\)", t) and sp.get("steps") and re.sub(r"\(.*?\)", "", t).split(":")[0].strip() in str(sp["steps"][0]) \
                and not re.search(r"\b[A-Z]\(", str(sp["steps"][0])):
            out["title_step"] = [sp["steps"][0]]
    if fam in ANGLE_FAM and sp.get("deg") is not None:
        worked = _angles(str(c.get("example") or "")) or _angles(str(c.get("title") or ""))  # the angle the card WORKS with
        if worked and round(float(sp["deg"]), 2) not in worked and not any(abs(round(float(sp["deg"]), 2) - w) < 0.01 for w in worked):
            out["angle_fig"] = [f"figure {sp['deg']}° vs card {sorted(worked)[:4]}"]
    return {k: sorted(set(map(str, v))) for k, v in out.items()}


def scan() -> dict:
    res = {}
    for c in db()["witcards"].find({"hidden": {"$ne": True}}, {"_id": 0, **{f: 1 for f in FIELDS}, "id": 1, "chapter_id": 1, "figure.spec": 1, "formula": 1}):
        r = check(c)
        if r:
            res[c["id"]] = r
    return res


if __name__ == "__main__":
    from collections import Counter
    r = scan()
    cnt = Counter(k for v in r.values() for k in v)
    print(json.dumps({"cards_flagged": len(r), "by_gate": cnt}))
    for g in cnt:
        ex = [(i, v[g]) for i, v in r.items() if g in v][:6]
        print(g, json.dumps(ex, ensure_ascii=False)[:900])
    json.dump(r, open("/app/memory/product/phase62/textgate99.json", "w"), indent=1, ensure_ascii=False)
