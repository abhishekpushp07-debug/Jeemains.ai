"""Phase 90 pilot v2 (root, 20 Dec): the $0 content lint that runs BEFORE the strong verifier.
fix(text)          -> (text, [fixes])   deterministic notation repair: ASCII minus between maths terms -> "−",
                                         digit subscripts in chemical formulas (H2O -> H₂O), sp3 / sp3d2 -> sp³ / sp³d².
fact_flags(text)   -> [flags]           "label_tile" (a heading: no verb, number, symbol or colon),
                                         "ascii_subscript" (rA + rB style - no Unicode subscript exists: write it out),
                                         "ascii_minus" (left after fix = could not be repaired safely).
anchor_flags(text) -> [flags]           "worked_calc" (arithmetic, e.g. "Total e⁻ = 6 + 2(1) = 8"), "ascii_minus".
Pure functions, no I/O."""
import collections
import os
import re
from functools import lru_cache
import unicodedata

ELEMENTS = set("""H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr Rb Sr Y Zr
Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po
At Rn Fr Ra Ac Th Pa U""".split())
SUB = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")
SUP = str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹")
MATH = re.compile(r"[=<>∝≈≤≥±×÷√∑∫Δ→←↑↓·/]")
SYMBOL = re.compile(r"[0-9=<>∝≈≤≥±×÷√∑∫Δ→←↑↓·/:°%−≡≠∞⊥∥⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉⁺⁻α-ωΑ-Ω⃗]")
HOMOGRAPHS = set("overlap share shared form balance change result point measure double lead add need gain cause act show hold rise fall".split())  # nouns too: only their -s forms count
VERBS = set("""defines define fixes conserves conserve accelerates accelerate implies imply relates relate denotes denote represents represent determines determine converts convert obeys obey follows follow
is are was were be has have had acts act depends depend gives give equals equal increases increase decreases decrease
rises rise falls fall makes make forms form holds hold remains remain can cannot must needs need lies lie points point opposes oppose
produces produce causes cause changes change keeps keep stays stay exists exist means mean shows show contains contain requires require
becomes become exceeds exceed balances balance acts moves move resists resist doubles double halves halve vanishes vanish varies vary
measures measure determines determine provides provide leads lead results result reduces reduce adds add cancels cancel repel repels
attract attracts share shares shared donates donate accepts accept gains gain loses lose lost gained occupies occupy overlaps overlap
stabilises stabilise stabilizes stabilize weakens weaken strengthens strengthen allows allow prevents prevent obeys obey follows follow
applies apply only never always not no zero same""".split()) - HOMOGRAPHS


def _chem(tok: str) -> str | None:
    """'H2O' -> 'H₂O' when the token is made only of element symbols + counts (and has a count)."""
    if not re.search(r"\d", tok) or not re.fullmatch(r"(?:[A-Z][a-z]?\d*)+", tok):
        return None
    parts = re.findall(r"([A-Z][a-z]?)(\d*)", tok)
    if any(p not in ELEMENTS for p, _ in parts):
        return None
    return "".join(p + n.translate(SUB) for p, n in parts)


def fix(text: str) -> tuple[str, list[str]]:
    t, fixes = text, []
    t2 = re.sub(r"\bsp(\d)(?:d(\d))?\b", lambda m: "sp" + m.group(1).translate(SUP) + ("d" + m.group(2).translate(SUP) if m.group(2) else ""), t)
    if t2 != t:
        fixes.append("sp_superscript"); t = t2
    t2 = re.sub(r"\b[A-Z][A-Za-z0-9]*\b", lambda m: _chem(m.group(0)) or m.group(0), t)
    if t2 != t:
        fixes.append("chem_subscript"); t = t2
    # ASCII minus between maths terms: spaced " - " between short tokens, or glued after a subscript / ")" / single letter in an equation
    t2 = re.sub(r"(?<=[\w)⁰-⁹₀-₉²³])\s+-\s+(?=[\w(√])", " − ", t) if (MATH.search(t) or re.search(r"\b\w{1,4}\s+-\s+\w{1,4}\b", t)) else t
    if "=" in t2 or MATH.search(t2):
        t2 = re.sub(r"(?<=[₀-₉)²³])-(?=[A-Za-z(√0-9])", "−", t2)
        t2 = re.sub(r"(?<=\b[A-Za-z])-(?=[A-Za-z0-9](?:\b|[₀-₉]))", "−", t2)
    t2 = sign_minus(t2)
    if t2 != t:
        fixes.append("unicode_minus"); t = t2
    return t, fixes


def sign_minus(t: str) -> str:
    """root 21 Dec: an ASCII hyphen used as a SIGN before a number -> "−": at the tile start or after ":", "=", "(", ",", "/" or a
    space ("Halide: -1 state", "O.N.(O) = -1/2"). A hyphen between words ("C-chain", "m-Nitro") or after a locant digit
    ("3-Bromopropene", "2-3") or a locant suffix ("-2-ol", "-1,3-diene") is never touched."""
    return re.sub(r"(?:(?<=^)|(?<=[\s:=(,/≈<>≤≥]))-(?=[0-9½¼¾⅓⅔.]\d?)(?![\d,]+-[A-Za-z])", "−", t)  # "-2-ol" is a locant suffix


def _ascii_minus(t: str) -> bool:
    t = re.sub(r"(?<![A-Za-z])[A-Za-z]-(?=[A-Za-z]{3,})", "", t)  # x-intercept, y-axis, C-chain: a word hyphen (root 21 Dec, Maths canary)
    return bool(("=" in t or MATH.search(t)) and re.search(r"(?<=[\w)])\s*-\s*(?=[\w(])", t) and not re.search(r"[A-Za-z]{3,}-[A-Za-z]{3,}", t))


PLACEHOLDER_ELLIPSIS = re.compile(r"\(\s*(\.\.\.|…)\s*\)|(^|[=(:⇒→])\s*(\.\.\.|…)")  # "sin⁻¹(...)", "= ...": a hidden formula


def placeholder_ellipsis(text: str) -> bool:
    """root 22 Dec: an ellipsis standing in for the formula ("sin⁻¹(...)", "= …") is banned in anchors and tiles; a genuine series
    ellipsis between or after terms ("1² + 2² + … + n²", "n = 0, 1, 2, …", "f(aₙ₋₁, aₙ₋₂, …)") stays."""
    return bool(PLACEHOLDER_ELLIPSIS.search(text.replace("\u00ad", "")))


def fact_flags(text: str) -> list[str]:
    text = text.replace("\u00ad", "")  # soft hyphens are layout only (root 21 Dec): lint the words
    t, out = text.strip(), []
    if placeholder_ellipsis(t):
        out.append("placeholder_ellipsis")
    words = re.findall(r"[A-Za-z]+", t)
    if not SYMBOL.search(t) and not any(w.lower() in VERBS for w in words):
        out.append("label_tile")
    if (MATH.search(t) or "+" in t) and re.search(r"\b[a-zA-Z][A-Z]\b", t) and not any(_chem(w) or w in ELEMENTS for w in re.findall(r"\b[a-zA-Z][A-Z]\b", t)):
        out.append("ascii_subscript")
    if _ascii_minus(t):
        out.append("ascii_minus")
    if broken_subscript(t):
        out.append("broken_subscript")
    if mixed_subscript(t):
        out.append("mixed_subscript")
    if ABBREV.search(t) or re.search(r"[A-Za-z]\.$", t.strip()):  # any trailing word dot: a truncation or a sentence stop - tiles carry neither
        out.append("abbrev")  # root (21 Dec): "const." etc. read poorly - rejected, the writer rewrites within budget
    if plain_words(t):
        out.append("plain_word")
    if UNDERSCORE.search(t):
        out.append("underscore")
    if tex_residue(t):
        out.append("tex_residue")
    if "\n" in t or "\r" in t:
        out.append("newline")  # root 21 Dec: the app wraps tiles itself; a writer's line break never reaches a tile  # phase 93: converter leftovers ("DeltafusH°", "{") never reach a tile
    if glyph_safe(t) != t.strip() or any(unicodedata.decomposition(c).startswith("<super>") and c not in SAFE_SUP for c in t):
        out.append("unsafe_glyph")
    return out


SUBL = "ₐₑₒₓₔₕₖₗₘₙₚₛₜᵢᵣᵤᵥⱼ"


def mixed_subscript(t: str) -> bool:
    t = t.replace("\u00ad", "")  # soft hyphens are layout only (root 21 Dec): lint the words
    """Two subscript styles inside one tile: a Unicode letter subscript (mₕ) beside a plain-lowercase one on the same base
    letter (mc) or an underscore one (f_cart)."""
    uni = set(re.findall(rf"([A-Za-z])[{SUBL}]", t))
    fam = set(re.findall(rf"([A-Za-z])[\u20d7\u0302]+[{SUBL}]", t))  # root 21 Dec: P⃗ᵢ beside P⃗f - the same symbol family
    if fam and any(re.search(rf"(?<![A-Za-z]){b}[\u20d7\u0302]+[a-z](?![A-Za-z])", t) for b in fam):
        return True
    if not uni:
        return False
    if "_" in t or any(re.search(rf"(?<![A-Za-z]){b}[a-z]{{1,4}}(?![a-z])", t) for b in uni):
        return True
    # root (21 Dec, W3 sheet): any plain one-letter subscript beside a Unicode one inside a formula ("vₓ² + vy²")
    return bool(MATH.search(t)) and any(m.lower() not in WORD2 and not m.startswith("d") for m in re.findall(r"(?<![A-Za-z])[A-Za-z][a-z](?![a-z])", t))  # dx, dt: differentials


WORD2 = set("is in of at to by or an as on up if it be we no so do am".split())
SAFE_SUB = set("₀₁₂₃₄₅₆₇₈₉₊₋₌₍₎ₐₑₒₓₔₕₖₗₘₙₚₛₜᵢⱼᵣᵤᵥ")
SAFE_SUP = set("⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻ⁿ")
SAFE_MARK = {"\u20d7", "\u0302", "\u0304"}  # combining right arrow above, circumflex (hats), macron (means x̄, root 22 Dec: same font coverage as the hat - Geist-700 has both, 600 neither); precomposed î ĵ are ordinary letters
CONFUSABLE = {"\ua700": "c", "\ua71c": "c", "\ua71d": "c",
              "\u1dbf": "°", "\u29b5": "°"}  # root 21 Dec (W4 note): the standard-state symbol is "°" (ΔfH°, ΔₐH°), never ᶿ / ⦵  # look-alike "subscripts"
ABBREV = re.compile(r"\b(const|approx|eqn|eq|resp|wrt|w\.r\.t|avg|vs|i\.e|e\.g|etc|max|min|perp|accn|vel|disp|dir|mag|comp)\.", re.I)


def _letter(name: str) -> str:
    w = name.split()[-1] if name else ""
    if len(w) == 1:
        return w
    try:
        return unicodedata.lookup(f"GREEK SMALL LETTER {w}")  # MODIFIER LETTER SMALL THETA -> θ
    except KeyError:
        return ""


def glyph_safe(t: str) -> str:
    """root (21 Dec): only reliably-supported sub/superscripts survive; any other subscript / superscript / modifier letter becomes
    the plain lowercase letter it stands for ("a꜀" -> "ac"); a plain sentence-final full stop is dropped ($0 repair)."""
    out, subconv = [], False
    for ch in t:
        if ord(ch) < 128 or ch in SAFE_SUB or ch in SAFE_SUP or ch in SAFE_MARK:
            out.append(ch)
            continue
        if ch in CONFUSABLE:
            out.append(CONFUSABLE[ch])
            subconv = subconv or CONFUSABLE[ch].isalpha()
            continue
        cat, name = unicodedata.category(ch), unicodedata.name(ch, "")
        if cat in ("Lm", "Sk", "Mn") or "SUBSCRIPT" in name or "SUPERSCRIPT" in name or "MODIFIER LETTER" in name:
            dec = unicodedata.decomposition(ch).split()
            if (dec and dec[0] == "<super>") or "SUPERSCRIPT" in name:  # an exponent: plain text would change the maths -> keep, lint drops it
                out.append(ch)
                continue
            base = chr(int(dec[-1], 16)) if dec and dec[0] in ("<sub>", "<super>") else _letter(name)
            subconv = subconv or base.isalpha()
            out.append(base.lower() if base.isalpha() else base)
            continue
        out.append(ch)
    s = "".join(out).strip()
    if (subconv or mixed_subscript(s)) and any(c in SUBL for c in s) and not re.search("[" + SUBL + "]{3}", s):  # consistent within the tile: every letter subscript plain
        # (also when the tile mixes ₓ with a plain y/z: Unicode has no subscript y or z, so the tile can only be consistent in plain)
        s = _plainify(s)[0]
    return s


# root 21 Dec (Gravitation sheet): plain subscripts must not spell words; a coefficient beside a subscripted variable gets "·"
WORDS = set("""max may maz min mix fix six box fox tax wax fax lax sax hex vex rex lux tux pay day way say lay ray bay hay jay
gay nay key sky fry dry cry try ply fly shy spy sly why any icy boy toy joy guy buy yay soy coy spa sea tea pea pet net set bet get
jet let met wet yet vet ant art arc are ate era tie toe tip top tin ton ten tan tar ram rat rate mat may mar man men mix
""".split())
NOPREFIX = set("ΣΔ∂d")


def _plainify(s: str) -> tuple[str, list[str]]:
    """Letter subscripts -> plain letters. A subscript after a 2+ letter product (maₓ) gets a middle dot before its base (m·ax);
    returns (text, converted tokens that still spell an English word)."""
    res, conv = [], set()
    for i, c in enumerate(s):
        if c not in SUBL:
            res.append(c)
            continue
        if (i == 0 or s[i - 1] not in SUBL) and len(res) >= 2 and res[-1].isalpha() and res[-2].isalpha() and res[-2] not in NOPREFIX:
            res.insert(len(res) - 1, "·")
        res.append(unicodedata.normalize("NFKC", c))
        conv.add(len(res) - 1)
    out = "".join(res)
    if conv:
        out = dot_components(out)
    words = [m.group(0) for m in re.finditer(r"[A-Za-z]+", out) if any(m.start() <= k < m.end() for k in conv) and m.group(0).lower() in WORDS]
    return out, words


def dot_components(out: str) -> str:
    """In a component tile ("Fy = may"), a coefficient written against a plain component is a product: "m·ay"."""
    if len(re.findall(r"(?<![A-Za-z])[A-Za-z][xyz](?![A-Za-z])", out)) < 1:
        return out
    return re.sub(r"(?<=[=,] )([a-ce-z])([a-z][xyz])(?![A-Za-z(])", lambda m: f"{m.group(1)}·{m.group(2)}", out)  # right of "=" / ","; d.. = differential


def plain_words(t: str) -> list[str]:
    t = t.replace("\u00ad", "")  # soft hyphens are layout only (root 21 Dec): lint the words
    """English words a plain-subscript conversion of this tile would spell (lint: plain_word)."""
    g = t.strip()
    return _plainify(g)[1] if glyph_safe(g) != g and not any(c in SUBL for c in glyph_safe(g)) and any(c in SUBL for c in g) else []


UNITS = set("kg mol Hz km cm mm nm Pa eV kJ kW MW Wb rad sr lx Bq Gy Sv dB kV mA mV GW".split())
SYMCH = "₀₁₂₃₄₅₆₇₈₉ₐₑₒₓₔₕₖₗₘₙₚₛₜᵢⱼᵣᵤᵥ⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻ⁿ\u20d7\u0302\u0304"
FUNCS = ("sin", "cos", "tan", "cot", "sec", "log", "ln", "exp")


def species(tok: str) -> bool:
    """A single chemical species or ion (formula + optional charge): Fe²⁺, MnO₄⁻, H₂O, Na⁺, Cl⁻, NaCl. Needs no denominator brackets."""
    base = "".join(c for c in tok if c not in SYMCH)
    if not re.fullmatch(r"(?:[A-Z][a-z]?)+", base or "-") or not _chem(base + "1"):
        return False
    return bool(re.search(r"[⁺⁻₀-₉]", tok) or re.search(r"[a-z]", base))


def _denominator(m) -> str:
    tok = m.group(1)
    if species(tok):
        return m.group(0)  # "MnO₄⁻/Fe²⁺": one species, never "/(Fe²⁺)"
    base = "".join(c for c in tok if c not in SYMCH)
    letters = re.findall(r"[A-Za-zα-ωΑ-Ω]", base)
    if (tok in UNITS or base in UNITS or base.startswith(FUNCS) or (base[:1] == "d" and len(letters) == 2) or not letters
            or re.fullmatch(r"[ΔδΣ][A-Za-zα-ωΑ-Ω]", base)  # Δt, δx: one quantity
            or re.search(r"[A-Za-z]{3,}", base) and re.search(r"[aeiou]", base)):  # a word or named quantity: Strain, length, keq, σactual
        return m.group(0)
        return m.group(0)
    if len(letters) >= 2 or re.match(r"\d", base):  # "/2r", "/GM": a multi-symbol product needs brackets
        return f"/({tok})"
    return m.group(0)


def notation(t: str, canon=None) -> tuple[str, list[str], bool]:
    """$0 notation repair: glyph whitelist + plain-subscript dots, redundant numerator brackets stripped, a multi-symbol product
    after "/" bracketed. Returns (text, plain-word hits, meaning_changed) - a bracketed denominator changes the literal meaning."""
    t = t.replace("\u00ad", "")  # idempotent: soft hyphens are re-derived at the end, never read as text
    t = re.sub(r"(?<=[A-Za-z])(?<!_)_([A-Z])(?![A-Za-z])", lambda m: m.group(1).lower(), t)  # F_B -> Fb (a capital plain subscript reads as a product)
    t = re.sub(r"(?<=[A-Za-zα-ωΑ-Ω0-9\u20d7\u0302)])(?<!_)_-?(?!_)(?=[A-Za-zα-ωΑ-Ω0-9({])", "", t)  # ρ_body -> ρbody  # F_ext -> Fext, N_b -> Nb, π2p_-x,y -> π2px,y
    t = re.sub(r"_\{([A-Za-z0-9,]+)\}", r"\1", t)  # p_{x} -> px
    words = plain_words(t)
    s = glyph_safe(t)
    if canon is not None:  # chapter symbol canon BEFORE brackets ("d/RE" -> "d/Rₑ", one symbol); then within-tile consistency again
        s = glyph_safe(canon(s))
        if mixed_subscript(s) and any(c in SUBL for c in s):
            s = _plainify(s)[0]
    s = re.sub(r"(?:(?<=^)|(?<=[\s=(]))\(([^()+\-−/=,\s]+)\)(?=/)", r"\1", s)  # only a single bracketed token  # "(dp⃗)/dt" -> "dp⃗/dt", "(GMₑm)/" -> "GMₑm/"
    d = re.sub(r"/([0-9A-Za-zα-ωΑ-Ω][0-9A-Za-zα-ωΑ-Ω" + SYMCH + r"]*)", _denominator, s)
    from features.match import tilefit  # root 21 Dec: long words get soft hyphens at syllable points (no meaning change)
    return tilefit.soft_hyphenate(d), words, d != s


CANON_SUB = "ₐₑₒₔₕₖₗₘₙₚₛₜᵢⱼᵣᵤᵥ"


def chapter_canon(texts: list[str]):
    """root 21 Dec: one written form per symbol across a chapter. A whitelisted Unicode subscript form (Rₑ) replaces its plain
    upper-case spelling (RE); an x-component whose y/z sibling must be plain (vy) is written plain everywhere (vx)."""
    uni = {(m.group(1), m.group(2)) for t in texts for m in re.finditer(r"(?<![A-Za-z])[A-Z]?([A-Za-z])([" + CANON_SUB + r"])(?![A-Za-z" + CANON_SUB + r"])", t)}
    plain_y = {m.group(1) for t in texts if MATH.search(t) for m in re.finditer(r"(?<![A-Za-z])([A-Za-z])[yz](?![A-Za-z])", t)}
    rules = [(re.compile(r"(?<![A-Za-z])([A-Z]?)" + re.escape(b) + unicodedata.normalize("NFKC", sub).upper() + r"(?![A-Za-z])"), r"\1" + b + sub) for b, sub in uni]
    if plain_y:  # a chapter that must write y/z plain writes every x-component plain too (Rx = Ax + Bx, never Rₓ = Ax + Bₓ)
        rules += [(re.compile(r"(?<=[A-Za-z)])ₓ"), "x")]

    # root 21 Dec (item 4): one casing per force symbol across the chapter - "fc" beside "Fc"/"Fcf" is written "Fc". Only the force family
    # (F/f + a plain subscript) is rewritten: other casing pairs are different quantities (ay = acceleration, Ay = a vector component)
    # or ordinary words, so they are reported (casing_groups), never rewritten.
    syms = collections.Counter(m.group(0) for t in texts if MATH.search(t)
                               for m in re.finditer(r"(?<![A-Za-z\u20d7])[Ff][a-z]{1,2}(?![A-Za-z])", t) if m.group(0).lower() not in FUNITS)
    case = []
    if any(f[0] == "F" for f in syms):
        case = [(re.compile(r"(?<![A-Za-z\u20d7])" + re.escape(f) + r"(?![A-Za-z])"), "F" + f[1:]) for f in syms if f[0] == "f" and f.lower() not in STOP]
    rules += case

    def apply(t: str) -> str:
        for rx, w in rules:
            t = rx.sub(w, t)
        return t
    apply.case = lambda t: any(rx.search(t) for rx, _ in case)  # reporting: a casing-canon change
    return apply


FUNITS = {"fm", "ft", "fs", "fps", "fo", "fy"}  # femtometre etc. - never a force symbol
STOP = set("no on in is as at of or to if an by up it be do so we he me my us am are the and for not but all any can its has had was one two".split())


def broken_subscript(t: str) -> bool:
    """A subscript word with a subscript DIGIT inside it (the model's "ₚₛₑᵤ₀" for "pseudo") - no such glyph run is readable."""
    return bool(re.search(r"[ₐₑₒₓₔₕₖₗₘₙₚₛₜᵢᵣᵤᵥⱼ]{2,}[₀-₉]|[₀-₉][ₐₑₒₓₔₕₖₗₘₙₚₛₜᵢᵣᵤᵥⱼ]{2,}", t))


UNDERSCORE = re.compile(r"(?<!_)_(?!_)")  # root 21 Dec: no "_" in any tile ("__" = a question blank)
QBLANK = lambda t: "__" in t or t.rstrip().endswith("?")  # noqa: E731 - a question anchor shows its blank or asks


def anchor_flags(text: str) -> list[str]:
    text = text.replace("\u00ad", "")  # soft hyphens are layout only (root 21 Dec): lint the words
    t, out = text.strip(), []
    if placeholder_ellipsis(t):
        out.append("placeholder_ellipsis")
    if UNDERSCORE.search(t):
        out.append("underscore")
    if tex_residue(t):
        out.append("tex_residue")
    if "\n" in t or "\r" in t:
        out.append("newline")  # root 21 Dec: the app wraps tiles itself; a writer's line break never reaches a tile
    if "=" in t and (re.search(r"\d\s*[+\-−×*/]\s*\(?\d", t) or re.search(r"=\s*\d+(?:\.\d+)?\s*[+\-−×*/]", t) or t.count("=") >= 2 and re.search(r"=\s*\d+\s*$", t)):
        out.append("worked_calc")
    if _ascii_minus(t):
        out.append("ascii_minus")
    if broken_subscript(t):
        out.append("broken_subscript")
    if mixed_subscript(t):
        out.append("mixed_subscript")
    return out


def akey(t: str) -> str:
    """Anchor identity: NFKC (ₑₓₜ -> ext, ² -> 2), apostrophes / vector arrows / spaces / case folded."""
    t = unicodedata.normalize("NFKC", t or "").replace("\u20d7", "").replace("\u00ad", "")  # soft hyphens never change identity
    return re.sub(r"[\s'’`]", "", t).lower()


def fkey(t: str) -> str:
    """Fact meaning key: akey of the tile minus a leading 'Label:' prefix ("He₂: B.O. = 0" ~ "B.O. = 0")."""
    k = akey(t)
    return k.split(":", 1)[1] if ":" in k and len(k.split(":", 1)[1]) >= 3 else k


# ---------------------------------------------------------------------------------------------------------------- phase 93 (W4)
TEX_RESIDUE = re.compile(r"[{}\\]|(?<![A-Za-z])(?:frac|dfrac|mathrm|mathbb|mathbf|rightleftharpoons|leftrightarrow|binom|cdot|quad|equiv|"
                         r"vmatrix|pmatrix|bmatrix|infty|neq|leq|geq)(?![a-z])|binom|mathbb|mathrm|rightleftharp|operatorname"
                         r"|(?<![A-Za-z])Delta(?=[A-Za-z])|(?<=[a-z])Delta")
TEX_WORDS = [(re.compile(p), w) for p, w in ((r"\bDelta\s*(?=[A-Za-z])", "Δ"), (r"(?<![A-Za-z])nu(?=[A-Z])", "ν"), (r"\bequiv\b", "≡"), (r"mathbb\s*Z", "ℤ"),
                                              (r"mathbb\s*R", "ℝ"), (r"mathbb\s*N", "ℕ"), (r"\brightleftharpoons\b", "⇌"), (r"\^°", "°"), (r"\^\(°\)", "°"))]


def tex_residue(t: str) -> bool:
    """phase 93: TeX left in a tile ("DeltafusH°", "binomnr", "{", "\\") - the formula converter's leftovers, never shown."""
    return bool(TEX_RESIDUE.search(t.replace("\u00ad", "")))


def tex_words(t: str) -> str:
    """$0 repair of the converter's common leftovers before the residue check (DeltafusH° -> ΔfusH°, nuCO -> νCO, ^° -> °)."""
    for rx, w in TEX_WORDS:
        t = rx.sub(w, t)
    return t


CHARGE = re.compile(r"(?<=[A-Za-z₀-₉)\]])\^?\(?(\d?)([+-])\)?(?=$|[\s,;:)\]]|(?=\s?[→⇌]))")
# root 21 Dec (chem12b sheet): an ordinal ionisation enthalpy "Δᵢ H₂(Mn)" reads like H₂ - it is IE₂(Mn), the chapters' dominant form
IE_ORD = (re.compile(r"Δ[ᵢi]\s?H([₁₂₃₄])(?![A-Za-z₀-₉])"), r"IE\1")
# root 22 Dec (repair sheet): a Δ-quantity glued to the next word / a relation glued to it - "ΔsolHcalculation", "ΔsolH> 0"
DELTA_SPACE = [(re.compile(r"(Δ[a-zᵣₐₒ]{0,8}[HGSUV]°?)(?=[a-z]{5,}\b)(?!(?:surr|sys|total|system|surroundings)\b)"), r"\1 "), (re.compile(r"(?<=[A-Za-z°₀-₉⁰-⁹])([<>≤≥])(?=\s)"), r" \1")]
CHEM_CANON = [(re.compile(r"Δ\s?([ᵣₐₒ]|r|f|c|a|o|vap|fus|sub|sol|hyd|ion|eg|lattice|bond|comb|neut|dil)\s?([HGSU])\s?(°|ᶿ|⦵)?"),
               lambda m: "Δ" + unicodedata.normalize("NFKC", m.group(1)) + m.group(2) + ("°" if m.group(3) else "")),
              (re.compile(r"(?<![A-Za-z])K([ₚₐₕ]|꜀)(?![A-Za-z₀-₉])"), lambda m: "K" + (unicodedata.normalize("NFKC", m.group(1)) if m.group(1) != "꜀" else "c")),
              (re.compile(r"E°\s?₍?(cell|red|ox)₎?"), lambda m: "E°" + m.group(1)),
              (re.compile(r"\s?<=+>\s?|\s?<-+>\s?|\s?⇄\s?"), lambda m: " ⇌ "), (re.compile(r"\s?-+>\s?"), lambda m: " → "),
              (re.compile(r"(?<=\d)\s?deg\s?C\b|(?<=\d) ?º ?C\b"), lambda m: " °C"),
              (re.compile(r"\(-\)|\(–\)"), lambda m: "(−)"), (re.compile(r"\+/-|±/-"), lambda m: "±"),
              # root 21 Dec: SN1 / SN2 / E1 / E2 are names (the digit is no subscript): Sₙ₁, SN₂, Sₙ2 -> SN1, SN2; E₁ / E₂ beside a mechanism word
              (re.compile(r"S[ₙɴN]\s?([₁₂12])(?![\d₀-₉])"), lambda m: "SN" + m.group(1).translate(str.maketrans("₁₂", "12"))),
              (re.compile(r"(?<![A-Za-z])E([₁₂])(?=\s?(?:reaction|elimination|mechanism|pathway|route|vs|/|,|\)|$))|(?<=SN[12]/)E([₁₂])|(?<=SN[12] vs )E([₁₂])"),
               lambda m: "E" + (m.group(1) or m.group(2) or m.group(3)).translate(str.maketrans("₁₂", "12"))),
              (re.compile(r"(?<=\d)\^o\b|(?<=\d)\^°"), lambda m: "°")]  # 1^o (a carbon's degree) -> 1°  # the laevo sign is a minus, never a hyphen
MATH_CANON = [(re.compile(r"\s?<=>\s?|\s?<==>\s?|\s?\biff\b\s?"), " ⇔ "), (re.compile(r"\s?=>\s?|\s?\bimplies\b\s?"), " ⇒ "), (re.compile(r"\s?<=\s?"), " ≤ "),
              (re.compile(r"\s?>=\s?"), " ≥ "), (re.compile(r"\s?!=\s?"), " ≠ "), (re.compile(r"\^\(?-1\)?(?![\d.])"), "⁻¹"), (re.compile(r"\^2(?![\d.])"), "²"),
              (re.compile(r"\^3(?![\d.])"), "³"), (re.compile(r"\^n(?![A-Za-z\d])"), "ⁿ"), (re.compile(r"\bsqrt\s?\("), "√("), (re.compile(r"\binfinity\b|\binf\b"), "∞"),
              (re.compile(r"\bpi\b"), "π"), (re.compile(r"\s?-->?\s?|\s?->\s?"), " → "),  # lim x->0 -> lim x → 0
              (re.compile(r"\barc(sin|cos|tan|cot|sec|cosec)\b|\ba(sin|cos|tan)\b(?=\s?\(|\s[a-zθ])"), lambda m: (m.group(1) or m.group(2)) + "⁻¹")]  # arcsin x / asin(x) -> sin⁻¹


def _bond_dash(before: str) -> bool:
    """root 22 Dec (repair rejects): a trailing "-" on a group written with bond dashes is a bond, never a charge -
    -CO-NH-, -O-O-, CH₃-CO-, -CH₂-, (CH₃)₂CH- (an alkyl group); Cl-, OH-, MnO4- stay ions."""
    tok = re.split(r"[\s(]", before)[-1] if not before.endswith(")") else before.split()[-1] if before.split() else before
    return "-" in tok or bool(re.search(r"(?:\bCH|CH[₂₃]|\)[₂₃]?CH|[A-Z]=O)$", before))


def subject_fix(t: str, subject: str) -> str:
    """phase 93 subject notation canon, $0 and meaning-preserving.
    Chemistry: H2SO4 -> H₂SO₄ (lint.fix), Fe3+ / Fe^3+ -> Fe³⁺, SO4 2- -> SO₄²⁻, 1s2 2p6 -> 1s² 2p⁶, -> / <=> -> → / ⇌, deg C -> °C;
               one form per symbol family: Kc Kp Ka Kb Kh Ksp (plain - c has no safe subscript), ΔrH° ΔfH° ΔcH° ΔvapH° (plain), E°cell.
    Maths: <= >= != => <=> -> ≤ ≥ ≠ ⇒ ⇔, ^2 ^3 ^n ^-1 -> ² ³ ⁿ ⁻¹, sqrt( -> √(, pi -> π, -> -> →, arcsin x -> sin⁻¹ x."""
    t = tex_words(t) if subject == "Mathematics" else unglue(tex_words(t))  # no glued-subscript rule in Maths: sinx, logx, dx are not P(output)
    t = re.sub(r"Δ\s+(?=[A-Za-z])", "Δ", t)  # the converter's "Δ S" -> "ΔS"
    if subject == "Chemistry":
        t = re.sub(r"(?<![A-Za-z0-9])([A-Z][a-z]?)\^?([1-8])([+-])(?=$|[\s,;:)\]→⇌])", lambda m: m.group(1) + m.group(2).translate(SUP) + ("⁺" if m.group(3) == "+" else "⁻")
                   if m.group(1) in ELEMENTS else m.group(0), t)  # Fe3+ / Fe^3+ -> Fe³⁺ (a monatomic ion: the digit is its charge, never a count)
        t = re.sub(r"(?<![A-Za-z0-9.])(\d+)([A-Z][A-Za-z0-9]*)", lambda m: m.group(1) + (_chem(m.group(2)) or m.group(2)), t)  # 3H2 -> 3H₂
        t = re.sub(r"(?<![A-Za-z0-9])((?:[A-Z][a-z]?\d*)+)(?=[\s,;:)\]>]|$)", lambda m: _rx(m.group(1)), t)  # CH3X, RCH2X -> CH₃X, RCH₂X
        t = fix(t)[0]
        t = re.sub(r"\(([A-Z][A-Za-z0-9₀-₉]*)\)(\d{1,2})(?=[\]A-Z(\s,;:⁺⁻→⇌]|$)", lambda m: f"({m.group(1)}){m.group(2).translate(SUB)}"
                   if _chem(m.group(1).translate(str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")) + "1") else m.group(0), t)  # [Co(NH₃)6] -> [Co(NH₃)₆]
        t = re.sub(r"(?<=[A-Za-z₀-₉)\]])\s?(\^)?\(?(\d?)([+-])\)?(?=$|[\s,;:)\]]|[→⇌])",
                   lambda m: (m.group(2).translate(SUP) + ("⁺" if m.group(3) == "+" else "⁻")) if (m.group(1) or m.group(2) or not m.string[m.start():m.start() + 1].isspace())
                   and not (m.group(3) == "-" and _bond_dash(m.string[:m.start()])) else m.group(0), t)
        t = re.sub(r"(?<![A-Za-z])([1-7])([spdf])(\d{1,2})(?![\d.])", lambda m: m.group(1) + m.group(2) + m.group(3).translate(SUP), t)
        t = re.sub(r"(?<![A-Za-z0-9])([df])(\d{1,2})(?![\d.A-Za-z])", lambda m: m.group(1) + m.group(2).translate(SUP) if 1 <= int(m.group(2)) <= 14 else m.group(0), t)  # d⁵, f⁷
        for rx, w in CHEM_CANON + [IE_ORD] + DELTA_SPACE:
            t = rx.sub(w, t)
    elif subject == "Mathematics":
        for rx, w in MATH_CANON:
            t = rx.sub(w, t)
        # root 21 Dec (Maths canary): a binary minus between operands is "−" (x-1, 1-r, (n-1), a-b, e^x - 1); a word hyphen stays (x-intercept, one-one)
        t = re.sub(r"(?<=[0-9A-Za-z)\]²³ⁿ⁻¹|!])(\s?)-(\s?)(?=[0-9(√π|∞])", lambda m: m.group(1) + "−" + m.group(2), t)
        t = re.sub(r"(?<![A-Za-z])([A-Za-zθαβ0-9])-([A-Za-zθαβ])(?![A-Za-z])", r"\1−\2", t)
        t = re.sub(r"(?:(?<=^)|(?<=[\s=(,:\[{]))-(?=[(A-Za-zθ√π∞0-9](?![A-Za-z]{2}))", "−", t)  # a sign: = -(b−a), Slope: -a/b
        # root 21 Dec (Maths canary sheet): a function of a ratio is bracketed - sin⁻¹ x/a -> sin⁻¹(x/a), log x/a -> log(x/a) (single
        # letters only: "sin 2x/2" = (sin 2x)/2 is left alone); a leading fractional coefficient of a function: 1/a F(ax + b) -> (1/a)F(ax + b);
        # set membership: x in [a, b] -> x ∈ [a, b]
        t = re.sub(r"\b((?:sin|cos|tan|cot|sec|cosec)(?:⁻¹)?|log|ln)\s([a-zθ])/([a-zθ0-9])(?![\w(])", r"\1(\2/\3)", t)
        t = re.sub(r"(?:(?<=^)|(?<=[\s:=(+−]))1/([a-z0-9]+)\s([A-Za-z])\(", r"(1/\1)\2(", t)
        t = re.sub(r"\b([a-zθ])\sin\s(?=[\[(])", r"\1 ∈ ", t)
        # root 22 Dec (math11 sheet): x << 1 -> x ≪ 1; nC0 / nCr / 4C2 written plain -> ⁿC₀ / ⁿCᵣ / ⁴C₂ (the chapters' form)
        t = re.sub(r"\s?<<\s?", " ≪ ", re.sub(r"\s?>>\s?", " ≫ ", t))
        t = re.sub(r"(?<![A-Za-z0-9⁰-⁹ⁿ])([n0-9])C([0-9rk])(?![A-Za-z0-9])", lambda m: m.group(1).translate(str.maketrans("n0123456789", "ⁿ⁰¹²³⁴⁵⁶⁷⁸⁹")) + "C" + m.group(2).translate(str.maketrans("0123456789rk", "₀₁₂₃₄₅₆₇₈₉ᵣₖ")), t)
        t = re.sub(r"(?<=\S) - (?=\S)", " − ", t)
        t = sign_minus(t)
    return re.sub(r"\s{2,}", " ", t).strip()


MATRIX = re.compile(r"&|\\\\|\[\[|\]\s*\[")


def matrix_layout(t: str) -> bool:
    """Maths canon: no matrices or multi-line layouts in a tile (determinants only as named facts)."""
    return bool(MATRIX.search(t)) or "\n" in t


def _rx(tok: str) -> str:
    """A generic organic formula (R, X, Ar besides the elements) with counts -> Unicode subscripts; anything else unchanged."""
    parts = re.findall(r"([A-Z][a-z]?)(\d*)", tok)
    if not re.search(r"\d", tok) or "".join(a + b for a, b in parts) != tok or any(p not in ELEMENTS | {"R", "X", "Ar"} for p, _ in parts) or not any(p in ("R", "X", "Ar") for p, _ in parts):
        return tok
    return "".join(a + b.translate(SUB) for a, b in parts)


def circle_tighten(t: str) -> str:
    """phase 94b ($0, notation only): close the spaces around + − × · inside a side and around "/" so an anchor can fit its circle.
    Relations (= ≈ → ⇌ < >) keep their spaces; a unary minus after a relation or "(" keeps its place; never applied when the result
    trips an anchor gate (e.g. an unbracketed multi-symbol denominator)."""
    s = re.sub(r"(?<=[^\s=≈→⇌<>≤≥(])\s*([+−×·])\s*(?=\S)", r"\1", t)
    s = re.sub(r"\s+/\s+([0-9]+[A-Za-zα-ωΑ-Ω][0-9A-Za-zα-ωΑ-Ω₀-₉⁰-⁹²³]*)(?=$|[\s,;)])", r"/(\1)", s)  # " / 9η" -> "/(9η)": the denominator rule
    s = re.sub(r"\s*/\s*", "/", s)
    s = re.sub(r"\(\s+", "(", re.sub(r"\s+\)", ")", s))
    return t if s == t or anchor_flags(s) else s


# root 21 Dec: plain-letter subscripts that are WORDS read as glued text ("Poutput", "Bsolid", "vtop") -> P(output), B(solid), v(top).
# root 21 Dec (chem12a kinetics sheet): case-insensitive ("EReactants" -> E(reactants), its partner "ETS" -> E(TS)), and ANY glued
# subscript of 3+ letters is bracketed unless it is one of the standard glued forms below ("rinst" -> r(inst)). One form per chapter.
GLUE_KEEP = set("ext net cm max min avg rms eq cell sys surr vap fus".split())
# a prefix + unit is a unit, never a symbol with a subscript (kcal, kmol, mmol ...)
UNITS = set("kcal cal kmol mmol umol μmol kpa mpa hpa gpa kev mev gev kwh mah kgf ohm sinh cosh tanh cosec arcsin arccos arctan".split())


@lru_cache(maxsize=1)
def _words() -> frozenset:
    return frozenset(open(os.path.join(os.path.dirname(__file__), "data", "words.txt"), encoding="utf-8").read().split()) | {"anticlock", "clock"}


GLUED = re.compile(r"(?<![A-Za-z0-9_\u20d7\u00ad(])((?:[ΣΔ]\s?)?[A-Za-zα-ωΑ-Ω]\u20d7?)([a-z]{2,}|[A-Z][a-z]{2,})(?![A-Za-z(\u00ad])")
GLUED_CAPS = re.compile(r"(?<![A-Za-z0-9_\u20d7\u00ad(])((?:[ΣΔ]\s?)?[A-Za-zα-ωΑ-Ω]\u20d7?)([A-Z]{1,3})(?![A-Za-z(\u00ad])")
RELATION = re.compile(r"[=<>≤≥≈∝≫≪±×/−+]|\d")


@lru_cache(maxsize=1)
def _all_words() -> frozenset:
    return frozenset(open(os.path.join(os.path.dirname(__file__), "data", "words_all.txt"), encoding="utf-8").read().split())


@lru_cache(maxsize=1)
def _en() -> tuple:
    """a large English word list (pyspellchecker's, incl. common names: newton, bohr, lyman) as (set, sorted list) for prefix checks"""
    from spellchecker import SpellChecker
    w = sorted(x for x in SpellChecker().word_frequency.dictionary if x.isalpha())
    return frozenset(w), w


def _prefix(p: str) -> bool:
    """p begins some English word (inst -> instant, perp -> perpendicular; evr -> none)"""
    import bisect
    w = _en()[1]
    i = bisect.bisect_left(w, p)
    return i < len(w) and w[i].startswith(p)


OPS = "=<>≤≥≈∝≫≪±×/−+"


def _beside_op(t: str, a: int, b: int) -> bool:
    """the token t[a:b] stands next to a relation / operator (spaces allowed); a dash between two words (Dulong−Petit) is no operator"""
    i, j = a - 1, b
    while i >= 0 and t[i] == " ":
        i -= 1
    while j < len(t) and t[j] == " ":
        j += 1
    left = i >= 0 and t[i] in OPS and not (t[i] in "−+" and i == a - 1 and i > 0 and t[i - 1].isalpha())
    right = j < len(t) and t[j] in OPS and not (t[j] in "−+" and j == b and j + 1 < len(t) and t[j + 1].isalpha())
    return left or right


def unglue(t: str) -> str:
    """P_output written plain -> P(output), only in a formula-like tile (a relation, operator or digit). The symbol is one letter
    (optionally after Σ / Δ, optionally with its arrow); the glued token is no word or unit itself (dyne, Venturimeter, kcal stay).
     1. the subscript is a card-vocabulary word of 3+ letters, no standard glued form (W3 rule): P(output), B(solid), v(top);
     2. (root 21 Dec, chem12a) any other subscript of 3+ letters, no standard glued form (ext net cm max min avg rms eq cell sys
        surr vap fus), when the token stands beside a relation / operator: r(inst), r(perp), Z(eff), k(obs). The subscript must
        begin an English word (evr in "mevr" = mₑvr does not); after a capital symbol the token must not be or begin an English
        word or name (Newton, Faraday, Diam(ond) stay);
     3. (root 21 Dec, chem12a, case-insensitive) a capitalised vocabulary word beside an operator, written lower case:
        EReactants -> E(reactants).
    A partner of a bracketed symbol in the same tile follows it: a 2-letter in / up / on / off / out (I(in) = I(out)) or a 1-3
    capital abbreviation (E(TS) − E(reactants)), so one tile never mixes the forms."""
    if not RELATION.search(t.replace("\u00ad", "")):
        return t
    W, A = _words(), _all_words()
    EN = _en()[0]

    def ok(m):
        sym, sub = m.group(1), m.group(2)
        whole = (sym + sub).replace("\u20d7", "").replace(" ", "").lower()
        if len(sub) < 3 or whole in A or whole.lstrip("σδ") in A or whole in UNITS:
            return False
        if sub[0].isupper():
            return sub.lower() in W and whole not in EN and _beside_op(t, m.start(), m.end())
        if sub in GLUE_KEEP:
            return False
        if sym.replace("\u20d7", "")[-1:].isupper() and whole.lstrip("σδ") in EN and not _beside_op(t, m.start(), m.end()):
            return False  # a capitalised English word or name in prose: Prussian blue, Jones reagent (V(end) − ..., M(obs) = ... stay)
        if sub in W:
            return True
        if not _beside_op(t, m.start(), m.end()) or not _prefix(sub):
            return False
        bare = whole.lstrip("σδ")
        return not (sym[-1:].isupper() or sym.replace("\u20d7", "")[-1:].isupper()) or (bare not in EN and not _prefix(bare))
    done = set()

    def one(m):
        if ok(m):
            done.add(m.group(1))
            return f"{m.group(1)}({m.group(2).lower() if m.group(2)[0].isupper() else m.group(2)})"
        return m.group(0)
    out = GLUED.sub(one, t)
    if done:  # the partner of a bracketed symbol (f(out) = 2 fin -> f(in); t(down) -> t(up); ETS − E(reactants) -> E(TS)) follows it
        out = GLUED.sub(lambda m: f"{m.group(1)}({m.group(2)})" if m.group(2) in ("in", "up", "on", "off", "out") and (m.group(1) in done or (m.group(1) + m.group(2)).lower() not in A) else m.group(0), out)
        out = GLUED_CAPS.sub(lambda m: f"{m.group(1)}({m.group(2)})" if m.group(1) in done and (m.group(1) + m.group(2)).lower() not in A else m.group(0), out)
    return out
