"""Root (iteration 101): typed chips only. A card-face chip is a number with its unit, a formula / equation, a symbol / notation, or a
noun phrase of at most 5 words that ends in a noun or number (POS-checked) - never free text cut from a sentence. When none fits, the
face has NO chip: the key term large, the whole gist below it, the subject glyph."""
import re

from .textgate99 import chip_bad

UNIT = r"(?:%|°C|°|K|m|cm|mm|km|nm|µm|μm|Å|kg|g|mg|µg|s|ms|min|h|hr|days?|years?|yrs?|L|mL|ml|mol|M|N|J|kJ|eV|W|V|A|Ω|Hz|kHz|Pa|atm|bar|T|C|cal|kcal|dB|rad|m/s|m/s²|km/s|J/K|J/mol|kJ/mol|g/mol|mol/L|N/m|N/C|V/m|m²|m³|cm²|cm³|dm³|chromosomes|pairs|bp|kb|million|billion)"
NUM = re.compile(r"(?<![\w.])(?:~|≈|about |approximately )?[−-]?\d[\d.,]*(?:\s*(?:–|-|to)\s*\d[\d.,]*)?(?:\s*×\s*10[⁻⁺]?[⁰¹²³⁴⁵⁶⁷⁸⁹]+)?(?:\s*(?:%|°C|°|Å|Ω)|\s+" + UNIT + r")(?![\w/])")
OPS = "=∝→⇌≈≤≥<>"
MATHCH = "⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉⁻⁺∩∪∈∉⊂⊆√π∫Σ∞θλμΔσωαβγφ°′″∂∇"
FUNCS = {"sin", "cos", "tan", "cot", "sec", "cosec", "csc", "log", "ln", "exp", "lim", "max", "min", "det", "adj", "mod"}
EQ = re.compile(r"[A-Za-zα-ωΑ-Ω0-9" + MATHCH + r"()\[\]{}/·×*+−\-^._',|!√ ]{1,30}?\s*[" + OPS + r"]\s*[A-Za-zα-ωΑ-Ω0-9" + MATHCH + r"()\[\]{}/·×*+−\-^._',|!√ ]{1,30}")
SYM = re.compile(r"(?=[A-Za-z₀-₉⁺⁻⁰-⁹()]*[₀-₉⁺⁻])(?:[A-Z][a-z]?[₀-₉]*|\((?:[A-Z][a-z]?[₀-₉]*)+\)[₀-₉]*){2,}(?:[⁰-⁹]*[⁺⁻])?|[\[(][−\-]?[\dπ/., ∞]+,\s*[−\-]?[\dπ/., ∞]+[\])]|\b(?:sin|cos|tan|cot|sec|cosec)⁻¹\s?x\b|\b[A-Z]\([A-Z](?: [∩∪|] [A-Z])?\)")
START_BAN = {"as", "other", "such", "some", "this", "these", "those", "it", "its", "their", "each", "any", "all", "both", "more", "most", "less",
             "very", "only", "also", "then", "when", "if", "while", "because", "due", "like", "so", "a", "an", "the"}
OK_TAGS = {"JJ", "JJR", "JJS", "NN", "NNS", "NNP", "NNPS", "CD", "IN", "CC", "DT", "HYPH", "POS"}
_tagger = None


def _tags(words):
    global _tagger
    if _tagger is None:
        import nltk
        try:
            nltk.pos_tag(["x"])
        except LookupError:
            nltk.download("averaged_perceptron_tagger_eng", quiet=True)
        _tagger = nltk.pos_tag
    return [t for _, t in _tagger(words)]


def _balanced(t):
    st = []
    for ch in t:
        if ch in "([{":
            st.append(ch)
        elif ch in ")]}":
            if not st or "([{"[")]}".index(ch)] != st.pop():
                return False
    return not st


def _long_words(t):
    return [w for w in re.findall(r"[A-Za-z]{4,}", t) if w.lower() not in FUNCS and not w.isupper()]


def kind(c: str) -> str | None:
    """The chip's type, or None when it is not one of the four allowed kinds (then it is not a chip)."""
    c = (c or "").strip()
    if not c or len(c) > 40 or not _balanced(c) or chip_bad(c) or re.search(r"[_{}\\]", c):
        return None
    if NUM.fullmatch(c):
        return "number"
    if re.fullmatch(r"[−-]?(?:\d[\d.]*|π|∞)(?:\s*/\s*\d+)?", c):
        return "symbol"  # a value the gist states (root, iteration 102)
    if any(o in c for o in OPS) and len(_long_words(c)) <= 1 and not re.search(r"[A-Za-z]{9,}", c) and not re.search(r"[" + OPS + r"+−\-×/·^]\s*$", c) and not re.match(r"^\s*[" + OPS + r"]", c):
        return "formula"
    if len(c) <= 20 and len(c.split()) <= 3 and not _long_words(c) and (any(ch in MATHCH for ch in c) or SYM.fullmatch(c)) and not re.fullmatch(r"[A-Z]{1,5}s?", c):
        return "symbol"
    words = c.split()
    if 2 <= len(words) <= 5 and words[0].lower() not in START_BAN and re.fullmatch(r"[A-Za-z0-9α-ωΑ-Ω'’\- ]+", c):
        tg = _tags(words)
        if (all(t in OK_TAGS for t in tg) and tg[-1] in ("NN", "NNS", "NNP", "NNPS", "CD") and tg[0] not in ("IN", "CC")
                and any(t.startswith("NN") for t in tg) and not (len(words) == 1 and tg[0].startswith("JJ"))
                and all(w.lower() in ("of", "and", "the", "a", "an") for w, t in zip(words, tg) if t in ("IN", "CC", "DT"))):
            return "noun"
    return None


STOP = {"the", "and", "for", "with", "from", "that", "this", "into", "than", "when", "which", "their", "there", "these", "those", "only",
        "also", "each", "every", "both", "such", "more", "most", "less", "very", "same", "other", "between", "within", "about", "over"}


def _content(t: str) -> set[str]:
    return {w.lower().rstrip("s") for w in re.findall(r"[A-Za-z]{4,}", t) if w.lower() not in STOP}


def _mathy(tok: str) -> bool:
    if any(ch in MATHCH or ch in OPS for ch in tok) or re.search(r"[\d()\[\]/^!+−×·*]", tok):
        return True
    w = re.sub(r"[^A-Za-z]", "", tok)
    return len(w) <= 3 or w.lower() in FUNCS or w.isupper()


def _whole_equations(t: str) -> list[str]:
    """Each equation as a whole: the maximal run of math tokens around an operator (never a cut-off half)."""
    toks, out = t.split(), []
    for j, tok in enumerate(toks):
        if tok.strip(",.;:") in tuple(OPS) or any(o in tok for o in "=∝⇌≈≤≥"):
            a = j
            while a > 0 and _mathy(toks[a - 1]) and not toks[a - 1].endswith((".", ";", ":", ",")):
                a -= 1
            b = j
            while b + 1 < len(toks) and _mathy(toks[b + 1]) and not toks[b].endswith((".", ";", ":", ",")):
                b += 1
            eq = " ".join(toks[a:b + 1]).strip(" ,.;:")
            if eq and eq not in out:
                out.append(eq)
    return out


def _sentences(t: str) -> list[str]:
    from .textsafe import sentences
    return sentences(t)


ORDER = {"number": 0, "formula": 1, "symbol": 2, "noun": 3}


def chips(d: dict, scripts, term: str) -> list[tuple[str, str]]:
    """Root (iteration 102) - where each kind may come from:
    formula: the card's own `formula` field, or a whole equation in `core` that contains the title's key symbol or term (<= 32 chars);
    number: from core / gist, in a sentence that names the title's key term (no bare percentages);
    noun phrase: an 'A vs B' contrast that shares a content word with the title or gist and does not restate the title;
    symbol: the title's own symbol / notation, or the value the gist states. Anything else: no chip."""
    from .texfix import tex_to_unicode
    clean = lambda x: re.sub(r"\blim(?=[a-z])", "lim ", scripts(tex_to_unicode(re.sub(r"\$([^$]*)\$", r"\1", str(x or "")))).strip())
    title, gist, core = clean(d.get("title")), clean(d.get("gist")), clean(d.get("core"))
    tl = term.lower()
    key = {w for w in _content(term)} or _content(title)
    tsyms = [m.group(0) for m in SYM.finditer(title)] + [t.strip(":,.()") for t in title.split() if any(ch in MATHCH for ch in t)]
    got = []

    def add(k, c):
        c = c.strip()
        if c and kind(c) == k and c.lower() != tl and (k, c) not in got:
            got.append((k, c))

    f = clean(d.get("formula"))
    if f and len(f) <= 32:
        add("formula", f)
    for eq in _whole_equations(core):
        if len(eq) <= 32 and (any(sy and sy in eq for sy in tsyms) or (tl and tl in eq.lower())):
            add("formula", eq)
    for src in (gist, core):
        for sent in _sentences(src):
            if not (_content(sent) & key):
                continue
            for m in NUM.finditer(sent):
                c = m.group(0).strip()
                if not c.endswith("%"):
                    add("number", c)
    for sy in tsyms:
        add("symbol", sy)
    for m in re.finditer(r"(?:=|\bequals\b|\bapproaches\b|\btends to\b|→)\s*([−-]?(?:\d[\d.]*|π|∞)(?:\s*/\s*\d+)?)\b", gist):
        v = m.group(1)
        if v:
            got.append(("symbol", v)) if ("symbol", v) not in got else None
    tc = _content(title)
    for src in (gist, core):
        for a, b in re.findall(r"\b([A-Za-z][\w-]*(?: [\w-]+)?) (?:vs\.?|versus) ([\w-]+(?: [\w-]+)?)\b", src):
            c = f"{a} vs {b}"
            cc = _content(c)
            if cc & (tc | _content(gist)) and not cc <= tc:
                add("noun", c)
    got.sort(key=lambda x: ORDER[x[0]])
    return got


# ---- root (20 Dec, Phase 76 gallery): rules-only chip defects, gated here so new faces are refused the same way ----
FUNC_WORDS = {"in", "of", "for", "the", "and", "to", "with", "by", "at", "as", "is", "are", "on", "from", "or", "into", "than", "that",
              "an", "be", "was", "were", "its", "per", "via", "if", "when", "where", "which", "then", "so", "but", "nor", "a"}
SUP = dict(zip("0123456789+-−=()niabcdefghjklmoprstuvwxyzABDEGHIJKLMNOPRTUVW",
               "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁻⁼⁽⁾ⁿⁱᵃᵇᶜᵈᵉᶠᵍʰʲᵏˡᵐᵒᵖʳˢᵗᵘᵛʷˣʸᶻᴬᴮᴰᴱᴳᴴᴵᴶᴷᴸᴹᴺᴼᴾᴿᵀᵁⱽᵂ"))
SUP_FALLBACK = {"°": "°", "C": "ᶜ", "F": "ᶠ", "S": "ˢ", "X": "ˣ", "Y": "ʸ", "Z": "ᶻ"}  # capitals with no superscript form: the modifier letter (S = CAᶻ)
CARET = re.compile(r"(\^|\*\*)\s*(\(([^()]{1,8})\)|[+\-−]?[A-Za-z0-9°]{1,4})")
DANGLE = "=+−-×/·^→<>≤≥∝≈,;:"


def _fw(tok: str) -> bool:
    return tok.lower() in FUNC_WORDS and len(tok) > 1  # 'a' alone is a variable (a² + b² = c²), never a function word


def chip_defect(c: str) -> str:
    """'' or the defect: a leading / trailing function word, ASCII exponent notation, an unbalanced bracket, a dangling operator,
    or a bare unit."""
    c = (c or "").strip()
    w = c.split()
    if w and (_fw(w[0]) or _fw(w[-1])):
        return "function word at " + ("start" if _fw(w[0]) else "end")
    if CARET.search(c) or "^" in c or "**" in c:
        return "ASCII exponent notation"
    if not _balanced(c):
        return "unbalanced bracket"
    from .texscan76 import leaked  # root (20 Dec): a LaTeX command word without its backslash ('oplus =Q K₍₅₎')
    lk = leaked(c, True)
    if lk:
        return "leaked LaTeX word: " + ", ".join(lk)
    if re.search(r"[₍₎]", c):  # subscript parentheses: a garbled K(5) / C(n, r) ('K₍₅₎', 'ⁿC₍ₙ₋₁₎/₂')
        return "garbled subscript"
    signed = len(c) > 1 and c[0] in "+-−" and not c[1].isspace()  # '−dR/dt = ...': a sign on its operand, not a dangling operator
    if c and ((c[0] in DANGLE and not signed) or c[-1] in DANGLE):
        return "dangling operator"
    if re.fullmatch(UNIT, c):
        return "bare unit"
    return ""


def caret_to_sup(c: str) -> str | None:
    """'S = CA^Z' -> 'S = CAᶻ', 'e^(-kt)' -> 'e⁻ᵏᵗ'; None if a character has no superscript form."""
    bad = False

    def rep(m):
        nonlocal bad
        body = m.group(3) if m.group(3) is not None else m.group(2)
        out = []
        for ch in body.replace(" ", ""):
            s = SUP.get(ch) or SUP_FALLBACK.get(ch)
            if not s:
                bad = True
                return m.group(0)
            out.append(s)
        return "".join(out)

    r = CARET.sub(rep, c)
    return None if bad or "^" in r or "**" in r else r


_kind_base = kind


def kind(c: str) -> str | None:  # noqa: F811  -- the iteration-101 kinds, now also refusing the 20 Dec defects
    return None if chip_defect(c) else _kind_base(c)
