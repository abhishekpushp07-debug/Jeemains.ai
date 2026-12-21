"""Phase 62 (root, iteration 88): inline LaTeX in card text -> plain Unicode, by code. The `formula` field stays LaTeX (it is
rendered to SVG); every other text field must pass `leaks()` - no '$', '\\', '_{', '^{' or 'frac'."""
import math
import re

TEXT_FIELDS = ("title", "gist", "core", "example", "shortcut", "insight", "trap")
SUP = dict(zip("0123456789+-−=()n", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁻⁼⁽⁾ⁿ"))  # root (iteration 90): superscripts only from this whitelist, else '^' forms
SUB = dict(zip("0123456789+-−=()aeoxhklmnpstijruv", "₀₁₂₃₄₅₆₇₈₉₊₋₋₌₍₎ₐₑₒₓₕₖₗₘₙₚₛₜᵢⱼᵣᵤᵥ"))
SYM = {
    "alpha": "α", "beta": "β", "gamma": "γ", "Gamma": "Γ", "delta": "δ", "Delta": "Δ", "epsilon": "ε", "varepsilon": "ε", "eta": "η",
    "theta": "θ", "Theta": "Θ", "lambda": "λ", "Lambda": "Λ", "mu": "μ", "nu": "ν", "pi": "π", "Pi": "Π", "rho": "ρ", "sigma": "σ",
    "Sigma": "Σ", "tau": "τ", "phi": "φ", "varphi": "φ", "Phi": "Φ", "chi": "χ", "psi": "ψ", "omega": "ω", "Omega": "Ω", "kappa": "κ",
    "zeta": "ζ", "xi": "ξ", "le": "≤", "leq": "≤", "ge": "≥", "geq": "≥", "neq": "≠", "ne": "≠", "approx": "≈", "sim": "~",
    "simeq": "≃", "propto": "∝", "times": "×", "cdot": "·", "div": "÷", "pm": "±", "mp": "∓", "infty": "∞", "to": "→",
    "rightarrow": "→", "Rightarrow": "⇒", "leftarrow": "←", "leftrightarrow": "↔", "implies": "⇒", "iff": "⇔", "ll": "≪", "gg": "≫",
    "sum": "Σ", "int": "∫", "oint": "∮", "partial": "∂", "nabla": "∇", "circ": "°", "degree": "°", "angle": "∠", "perp": "⊥",
    "parallel": "∥", "ldots": "…", "dots": "…", "cdots": "⋯", "therefore": "∴", "because": "∵", "hbar": "ħ", "ell": "ℓ",
    "in": "∈", "forall": "∀", "exists": "∃", "equiv": "≡", "prime": "′", "%": "%", "$": "", "{": "{", "}": "}", "_": "_",
    ",": " ", ";": " ", ":": " ", "!": "", " ": " ", "quad": " ", "qquad": " ", "left": "", "right": "", "big": "", "Big": "",
    "bigg": "", "displaystyle": "", "limits": "", "lvert": "|", "rvert": "|", "vert": "|", "mid": "|", "langle": "⟨", "rangle": "⟩",
    "sin": "sin", "cos": "cos", "tan": "tan", "cot": "cot", "sec": "sec", "csc": "csc", "log": "log", "ln": "ln", "exp": "exp",
    "min": "min", "max": "max", "lim": "lim", "det": "det", "cancel": "",
}
WRAP = ("text", "mathrm", "mathbf", "mathit", "textbf", "textit", "operatorname", "boldsymbol", "mathsf", "mathcal", "rm", "bf")
GROUP = r"\{((?:[^{}]|\{[^{}]*\})*)\}"


PLAIN = [False]  # root (iteration 89): this card has a subscript letter Unicode cannot write -> every letter subscript is plain


def _script(s: str, table: dict, mark: str) -> str:
    s = s.strip()
    if mark == "_" and (PLAIN[0] or not all(ch in table for ch in s) or len(re.findall(r"[A-Za-z]", s)) >= 2) and re.search(r"[A-Za-zα-ω]", s):
        return s  # A_x, A_y, A_z -> Ax, Ay, Az (never Aₑ / Aᵥ: Unicode has no subscript y, z, b, c, d, f, g, q, w or capitals)
    if s and all(ch in table for ch in s):
        return "".join(table[ch] for ch in s)
    return ("^(" + s + ")" if mark == "^" else "_" + s) if len(s) > 1 else (mark + s if mark == "^" else "_" + s)


def _frac(a: str, b: str) -> str:
    wrap = lambda x: x if re.fullmatch(r"[\w.′²³⁰-⁹ₐ-ₜ₀-₉α-ωΑ-Ω]+|[A-Za-z]\([^()]*\)", x) else f"({x})"  # iteration 99: P(E ∩ F)/P(F)
    return f"{wrap(a)}/{wrap(b)}"


# root (iteration 99): set and relation commands ('P(E cap F)' leaked because \cap had no symbol)
SYM.update({"oplus": "⊕", "otimes": "⊗"})  # root (20 Dec): \\oplus leaked as the word "oplus" into a chip
SYM.update({"cap": "∩", "cup": "∪", "emptyset": "∅", "varnothing": "∅", "subset": "⊂", "subseteq": "⊆", "supset": "⊃", "supseteq": "⊇",
            "setminus": "∖", "notin": "∉", "in": "∈", "mid": "|", "neq": "≠", "ne": "≠", "leq": "≤", "le": "≤", "geq": "≥", "ge": "≥",
            "cdot": "·", "infty": "∞", "Rightarrow": "⇒", "implies": "⇒", "iff": "⇔", "forall": "∀", "exists": "∃"})


def tex_to_unicode(t: str) -> str:
    """Inline math in prose -> Unicode. Idempotent; text without TeX is returned unchanged."""
    if not t or not isinstance(t, str) or not re.search(r"[$\\]|_\{|\^\{|frac|(?<=[A-Za-zα-ωΑ-Ω)\u20d7ₐ-ₜ])_[0-9A-Za-z]", t):
        return t
    s = t.replace("$$", "").replace("\\$", "＄").replace("$", "").replace("\\{", "｛").replace("\\}", "｝")  # iteration 99: set braces \{x : ...\} survive
    for _ in range(6):  # nested groups unwind from the inside out
        old = s
        s = re.sub(r"\\(?:d|t)?frac\s*" + GROUP + r"\s*" + GROUP, lambda m: _frac(tex_to_unicode_inner(m.group(1)), tex_to_unicode_inner(m.group(2))), s)
        s = re.sub(r"\\sqrt\s*\[(\w+)\]\s*" + GROUP, lambda m: _script(m.group(1), SUP, "^") + "√" + _frac_par(m.group(2)), s)
        s = re.sub(r"\\sqrt\s*" + GROUP, lambda m: "√" + _frac_par(m.group(1)), s)
        s = re.sub(r"\\sqrt\s*(\w)", r"√\1", s)
        s = re.sub(r"\\(?:" + "|".join(WRAP) + r")\s*" + GROUP, r"\1", s)
        s = re.sub(r"\\vec\s*" + GROUP, lambda m: m.group(1) + "\u20d7", s)
        s = re.sub(r"\\vec\s*(\w)", "\\1\u20d7", s)
        s = re.sub(r"\\hat\s*" + GROUP, lambda m: m.group(1) + "\u0302", s)
        s = re.sub(r"\\(?:bar|overline)\s*" + GROUP, lambda m: m.group(1) + "\u0305", s)
        s = re.sub(r"\\dot\s*" + GROUP, lambda m: m.group(1) + "\u0307", s)
        s = re.sub(r"\\(?:overparen|underparen|underline)\s*" + GROUP, r"\1", s)  # root (20 Dec): NCERT floral notation (adhesion arc, ovary line)
        s = re.sub(r"\\overset\s*\{\\frown\}\s*" + GROUP, r"\1", s)
        s = re.sub(r"\^\s*" + GROUP, lambda m: _script(tex_to_unicode_inner(m.group(1)), SUP, "^"), s)
        s = re.sub(r"_\s*" + GROUP, lambda m: _script(tex_to_unicode_inner(m.group(1)), SUB, "_"), s)
        if s == old:
            break
    s = re.sub(r"\^\\circ|\^\{\\circ\}", "°", s)
    s = re.sub(r"\\([A-Za-z]+)", lambda m: SYM.get(m.group(1), m.group(1)), s)
    s = re.sub(r"\\([%{}_,;:! $])", lambda m: SYM.get(m.group(1), m.group(1)), s)
    s = re.sub(r"\^([0-9n+\-−])", lambda m: SUP.get(m.group(1), m.group(1)), s)
    for _ in range(3):  # bare subscripts, also multi-letter and chained (f_s_max): a word (4+ letters) -> v(final)
        s = re.sub(r"(?<=[A-Za-zα-ωΑ-Ω)\u20d7ₐ-ₜ])_([0-9A-Za-z+\-]+)", lambda m: f"({m.group(1)})" if len(m.group(1)) >= 4 and m.group(1).isalpha()
                   else _script(m.group(1), SUB, "_"), s)
    s = s.replace("\\", "").replace("{", "").replace("}", "").replace("＄", "$").replace("｛", "{").replace("｝", "}")
    s = re.sub(r"(?<![A-Za-z])frac(?!tion|tional|ture|tal)", "/", s)
    return re.sub(r"[ \t]{2,}", " ", s).strip() if s != t else s


def tex_to_unicode_inner(s: str) -> str:
    return tex_to_unicode("$" + s + "$") if re.search(r"[\\^_]", s) else s


def _frac_par(x: str) -> str:
    x = tex_to_unicode_inner(x)
    return x if re.fullmatch(r"\d+(\.\d+)?|[A-Za-zα-ωΑ-Ω]", x) else f"({x})"


LEAK = re.compile(r"\$|\\|_\{|\^\{|(?<![A-Za-z])frac(?!tion|tional|ture|tal)")  # never the words fraction / fracture


LEAK = re.compile(LEAK.pattern + r"|(?<=[A-Za-zα-ωΑ-Ω)\u20d7ₐ-ₜ])_[A-Za-z0-9]")  # a bare underscore subscript (A_y) is a leak too
ODD = "ᵠᵧᵦᵨᵩᵪ"  # modifier letters no converter produces: a drafter's stand-in for a missing subscript
AXIS = re.compile(r"\b[xyzXYZ][- ]?(axis|axes|component|direction)|\bcomponents?\b|\b[îĵk̂]", re.I)
FAKE = "ₑₒᵥᵤₐ"  # what drafters write for subscript y / z (absent from Unicode)


def bad_subscripts(card: dict) -> list[str]:
    """Root (iteration 89, miap-010..013/053 showed Aₑ / Aᵥ / Aₒ for Ax / Ay / Az): a base letter carrying two or more of the
    stand-in subscripts in a card about axes / components, or any modifier letter no converter produces."""
    txt = " ".join(card.get(f) or "" for f in TEXT_FIELDS)
    out = [f"odd subscript {c!r}" for c in ODD if c in txt]
    if AXIS.search(txt):
        by = {}
        for b, sub in re.findall(r"([A-Za-zα-ωΑ-Ω])([" + FAKE + "ₓ])", txt):
            by.setdefault(b, set()).add(sub)
        out += [f"{b} has subscripts {''.join(sorted(v))}: write the components as {b}x, {b}y, {b}z" for b, v in by.items()
                if len(v) >= 2 and v & set(FAKE)]
    return out


def leaks(card: dict) -> list[str]:
    return [f"{f} has raw LaTeX: {m.group(0)!r}" for f in TEXT_FIELDS for m in [LEAK.search(card.get(f) or "")] if m] + bad_subscripts(card) + bad_scripts(card) + bad_exponents(card) + bad_formulas(card)


OLD_SUP = "ⁱᵃᵏᵐˣʸᵗᵇᶜᵈᵉ"  # letters the old converter wrote as superscripts: now '^x' forms
OLD_SUP_TO = dict(zip(OLD_SUP, "iakmxytbcde"))
UNSUP = {v: k for k, v in dict(zip("0123456789+−()n", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁽⁾ⁿ")).items()} | {"ᵞ": "γ", "ᵝ": "β", "ᵅ": "α"}
SUP_OK = set("⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾ⁿ")
SUB_LET = "ₐₑₒₓₕₖₗₘₙₚₛₜᵢⱼᵣᵤᵥ"
MODIFIER = re.compile(r"[\u02b0-\u02ff\u1d2c-\u1d6a\u1d9b-\u1dbf\u2071\u207f\u2c7c]")
HAT_BELOW = "ḒḓḘḙḼḽṊṋṰṱṶṷ"  # letters with a circumflex BELOW: never a vector hat (k̂ î ĵ use the combining circumflex above)


STANDIN = [("I", "ₑ", r"\benclos", "Ienc"), ("q", "ₑ", r"\benclos", "qenc")]  # vₑ (escape) and Fₑ (electric) are real notation


def _standins(txt: str) -> list:
    return [(b + g, rep) for b, g, kw, rep in STANDIN if re.search(re.escape(b + g) + r"(?![" + SUB_LET + "])", txt) and re.search(kw, txt, re.I)]


def bad_scripts(card: dict) -> list[str]:
    """Root (iteration 90): '10ⁱ⁴', '(x²+R²)ᴿᴸᵁ', '1/r²ᵁ', '2ḽ' and 'Sₗₐ' / 'Iₑ' (enclosed) are rejected - superscripts only from the
    whitelist, no multi-letter Unicode subscripts (write Sla, Ienc, vrms), no subscript letter standing in for a formula's longer
    subscript, and vector hats only as k̂ î ĵ."""
    out = []
    for f in TEXT_FIELDS:
        t = card.get(f) or ""
        if not isinstance(t, str):
            continue
        out += [f"{f}: modifier glyph {c!r} outside the whitelist" for c in sorted(set(MODIFIER.findall(t)) - SUP_OK - set(SUB_LET))]
        out += [f"{f}: hat-below glyph {c!r} (use k̂ / î / ĵ)" for c in sorted(set(t) & set(HAT_BELOW))]
        out += [f"{f}: multi-letter Unicode subscript {m!r} (write it as plain letters)" for m in re.findall(r"(?<=[A-Za-zα-ωΑ-Ω])[" + SUB_LET + "]{2,}", t)]
    fx = card.get("formula") or ""
    txt = " ".join(card.get(f) or "" for f in TEXT_FIELDS if isinstance(card.get(f), str))
    out += [f"stand-in subscript {a} for {rep}" for a, rep in _standins(txt)]
    for b, sub in set(re.findall(r"([A-Za-z])_\{?\\?(?:text|mathrm)?\{?([a-z]{2,})\}?", fx)):
        one = SUB.get(sub[0])
        if one and re.search(re.escape(b) + one + r"(?![" + SUB_LET + "])", txt):
            out.append(f"stand-in subscript {b}{one} for the formula's {b}_{sub} (write {b}{sub})")
    return out


def fix_scripts(card: dict) -> dict:
    """Repair the stand-ins bad_scripts flags where the intent is code-derivable: multi-letter subscripts -> plain, a single subscript
    letter standing in for the formula's longer subscript -> that subscript in plain letters, 'ⁱ' among superscript digits -> '¹'."""
    inv = {v: k for k, v in SUB.items()}
    fx = card.get("formula") or ""
    pairs = set(re.findall(r"([A-Za-z])_\{?\\?(?:text|mathrm)?\{?([a-z]{2,})\}?", fx))
    reps = _standins(" ".join(card.get(f) or "" for f in TEXT_FIELDS if isinstance(card.get(f), str)))
    for f in TEXT_FIELDS:
        t = card.get(f)
        if not isinstance(t, str):
            continue
        t = re.sub(r"(?<=[A-Za-zα-ωΑ-Ω])([" + SUB_LET + "]{2,})", lambda m: "".join(inv.get(c, c) for c in m.group(1)), t)
        for b, sub in pairs:
            one = SUB.get(sub[0])
            if one:
                t = re.sub(re.escape(b) + one + r"(?![" + SUB_LET + "])", b + sub, t)
        for a, rep in reps:
            t = re.sub(re.escape(a) + r"(?![" + SUB_LET + "])", rep, t)
        t = fix_exponents(t)
        t = re.sub(r"(?<=[⁰-⁹¹²³])ⁱ|ⁱ(?=[⁰-⁹¹²³])", "¹", t)
        t = re.sub("[⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁽⁾ⁿᵞᵝᵅ]*[ᵞᵝᵅ][⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁽⁾ⁿᵞᵝᵅ]*", lambda m: "^" + (lambda x: x if len(x) == 1 else "(" + x + ")")("".join(UNSUP[c] for c in m.group(0))), t)
        t = re.sub("[" + OLD_SUP + "]+", lambda m: "^" + (lambda x: x if len(x) == 1 else "(" + x + ")")("".join(OLD_SUP_TO[c] for c in m.group(0))), t)
        card[f] = t
    return card


def fix_fake_subscripts(card: dict) -> dict:
    """Repair a drafter's stand-ins: in a flagged card, the base letter's subscripts in order of first use -> x, y, z (plain), and
    any ₓ in the card -> x, so the card writes Ax, Ay, Az consistently."""
    txt = " ".join(card.get(f) or "" for f in TEXT_FIELDS)
    if not bad_subscripts(card):
        return card
    order = []
    for b, sub in re.findall(r"([A-Za-zα-ωΑ-Ω₀-₉])([" + FAKE + "ₓ" + ODD + "])", txt):
        if sub not in order and sub not in "ₓᵧ":
            order.append(sub)
    to = dict(zip(order, "yz" if "ₓ" in txt else "xyz"))
    to.update({"ₓ": "x", "ᵧ": "y"})  # subscript gamma is a drafter's stand-in for y
    for f in TEXT_FIELDS:
        if isinstance(card.get(f), str):
            card[f] = re.sub(r"(?<=[A-Za-zα-ωΑ-Ω₀-₉])[" + FAKE + "ₓ" + ODD + "]", lambda m: to.get(m.group(0), m.group(0)), card[f])
    return card


def needs_plain(card: dict) -> bool:
    """Any letter subscript in the card's text that Unicode cannot write (y, z, b, c, d, f, g, q, w, capitals, Greek) -> plain letters."""
    subs = []
    for f in TEXT_FIELDS:
        t = card.get(f) or ""
        subs += re.findall(r"_\s*\{([^{}]*)\}", t) + [w for w in re.findall(r"(?<=[A-Za-zα-ωΑ-Ω)\u20d7ₐ-ₜ])_([A-Za-z0-9]+)", t) if len(w) < 4 or not w.isalpha()]
    return any(re.search(r"[A-Za-zα-ω]", x) and not all(ch in SUB for ch in re.sub(r"\\[A-Za-z]+|\s", "", x)) for x in subs)


def clean_card(card: dict) -> dict:
    PLAIN[0] = needs_plain(card)
    try:
        for f in TEXT_FIELDS:
            if isinstance(card.get(f), str):
                card[f] = tex_to_unicode(card[f])
    finally:
        PLAIN[0] = False
    for f in TEXT_FIELDS:  # root (iteration 91): canonical exponents (and chemistry formulas) on every card that is published
        if isinstance(card.get(f), str):
            card[f] = fix_exponents(card[f])
            if "chem" in str(card.get("chapter_id") or card.get("subject") or ""):
                card[f] = fix_formulas(card[f])
    return fix_scripts(card)


SUPD = dict(zip("0123456789-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻"))


def sci(x: float, digits: int = 2) -> str:
    """Root (iteration 91): the one canonical exponent form - mantissa × 10 then Unicode superscript digits, one leading ⁻."""
    if x == 0:
        return "0"
    e = int(math.floor(math.log10(abs(x))))
    m = x / 10 ** e
    return f"{m:.{digits}g} × 10" + "".join(SUPD[c] for c in str(e))


EXP_BAD = re.compile(r"[\u2072\u2073]|⁻[\u2010\u2011\u2012\u2013\u2015\u2212-]|10⁻(?![⁰¹²³⁴⁵⁶⁷⁸⁹])|⁻⁺|⁺⁻|10[\u2010\u2011\u2012\u2013\u2015\u2212-][⁰¹²³⁴⁵⁶⁷⁸⁹]|10\^\(?[-−+]?\d|\d(?:\.\d+)?[eE][-+]?\d{1,3}\b|×\s*10[\u2010\u2011\u2013-]\d")


def bad_exponents(card: dict) -> list[str]:
    out = []
    for f in TEXT_FIELDS:
        t = card.get(f)
        if isinstance(t, str):
            out += [f"{f}: non-canonical exponent {m.group(0)!r} (write ×10⁻⁶ style)" for m in [EXP_BAD.search(t)] if m]
    return out


def fix_exponents(t: str) -> str:
    t = t.replace("\u2072", "²").replace("\u2073", "³")  # unassigned code points some writers use for ² ³
    t = re.sub(r"⁻[\u2010\u2011\u2012\u2013\u2015\u2212-]+", "⁻", t)
    t = re.sub(r"10⁻(\d+)", lambda m: "10⁻" + "".join(SUPD[c] for c in m.group(1)), t)
    t = re.sub(r"(?<=[\dπ)]) \* (?=[\d(]|10)", " × ", t)
    t = t.replace("⁻⁺", "⁻").replace("⁺⁻", "⁻")
    t = re.sub(r"10[\u2010\u2011\u2012\u2013\u2015\u2212-]([⁰¹²³⁴⁵⁶⁷⁸⁹]+)", r"10⁻\1", t)
    # iteration 100: the brackets are PAIRED - '(Ksp ≈ 10^-38)' kept its own ')' ('\(?...\)?' ate the outer one)
    t = re.sub(r"10\^(?:\(([-−+]?)(\d+)\)|([-−+]?)(\d+))", lambda m: "10" + ("⁻" if (m.group(1) or m.group(3) or "") in "-−" and (m.group(1) or m.group(3)) else "")
               + "".join(SUPD[c] for c in (m.group(2) or m.group(4))), t)
    t = re.sub(r"(?<![\w.])(\d+(?:\.\d+)?)[eE]([-+]?)(\d{1,3})\b",
               lambda m: f"{m.group(1)} × 10" + ("⁻" if m.group(2) == "-" else "") + "".join(SUPD[c] for c in m.group(3).lstrip("0") or "0"), t)
    return t


ELEMENTS = set("""H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr Rb Sr Y Zr Nb Mo Tc Ru
Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Ce Pt Au Hg Tl Pb Bi Po At Rn Fr Ra U Pu""".split())
SUBD = dict(zip("0123456789", "₀₁₂₃₄₅₆₇₈₉"))
FORMULA = re.compile(r"(?<![A-Za-z_])((?:[A-Z][a-z]?\d*|\((?:[A-Z][a-z]?\d*)+\)\d*){1,8})(?![A-Za-z0-9])")


def _is_formula(tok: str) -> bool:
    parts = re.findall(r"([A-Z][a-z]?)(\d*)", tok)
    return (bool(re.search(r"[A-Za-z)]\d", tok)) and all(e in ELEMENTS for e, _ in parts)
            and (len(parts) >= 2 or tok in ("O2", "N2", "H2", "Cl2", "F2", "Br2", "I2", "O3", "S8", "P4")))


def bad_formulas(card: dict) -> list[str]:
    """Root (iteration 91): in Chemistry cards a chemical formula uses Unicode subscripts (H₂O, H₂O₂, CO₂), never H2O."""
    if "chem" not in str(card.get("chapter_id") or card.get("id") or ""):
        return []
    return [f"{f}: formula {m.group(1)!r} needs subscripts" for f in TEXT_FIELDS if isinstance(card.get(f), str)
            for m in FORMULA.finditer(card[f]) if _is_formula(m.group(1))][:3]


def fix_formulas(t: str) -> str:
    return FORMULA.sub(lambda m: re.sub(r"(?<=[A-Za-z)])(\d+)", lambda d: "".join(SUBD[c] for c in d.group(1)), m.group(1))
                       if _is_formula(m.group(1)) else m.group(1), t)
