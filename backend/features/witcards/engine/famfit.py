"""Root (18 Dec): per-family spec matching. A Kit family accepts only the ideas its spec can draw exactly: the idea must carry one of the
family's own cues (words, symbols). A family without a rule accepts anything (the strict judge still decides). $0, code only. This stops a
broad template (venn2) from absorbing unrelated ideas (sample spaces, axioms, formulas) that then fail vision and fall to text boxes."""
import re

_R = lambda *w: re.compile("|".join(w), re.I)  # noqa: E731

ACCEPTS = {
    # maths
    "venn2": _R(r"\bunion\b", r"\bintersect", r"∪", r"∩", r"\bA\s*(and|or)\s*B\b", r"\bboth\b", r"mutually exclusive", r"\bdisjoint\b",
                r"de morgan", r"complement", r"\bsubset", r"⊂|⊆", r"A'|A′|Aᶜ|\bnot A\b", r"P\(A\s*[∪∩]", r"inclusion.exclusion", r"\bonly A\b", r"A\s*[−-]\s*B"),
    "venn": _R(r"\bvenn\b", r"\bsubset", r"⊆|⊂", r"\buniversal set\b", r"\bcomplement", r"∪|∩", r"\bunion\b", r"\bintersect", r"\bdisjoint\b",
               r"three sets", r"n\(A",
               r"\bevent\b", r"\bsample space", r"φ|∅|\bempty set", r"∈|∉|\bbelongs?\b", r"\bsure event", r"\bimpossible event"),
    "numline": _R(r"\binterval", r"number line", r"\binequalit", r"[<>≤≥]", r"\bmodulus\b", r"\|x", r"\bopen\b.*\bclosed\b", r"\[\s*-?\d",
                  r"\breal numbers?\b", r"\bdomain\b", r"\brange\b", r"\bwavy curve\b", r"sign scheme",
                  r"\bbounds?\b", r"between 0 and 1", r"\blies between\b"),
    "ptree": _R(r"\btree\b", r"\bconditional\b", r"P\(\s*\w+\s*\|", r"\bbayes", r"total probability", r"\bthen\b.*\bdraw", r"without replacement",
                r"\bsuccessive", r"\btwo stages?\b", r"\breplacement\b", r"\b\d+ (coin )?tosses\b", r"\bdraws?\b", r"\bindependent events?\b", r"\btoss(ed|es)?\b.*\btwice\b"),
    "tree": _R(r"\btree\b", r"\boutcomes?\b.*\b(toss|roll|draw)", r"sample space of (two|three)", r"\bbranch", r"multiplication principle",
               r"fundamental principle"),
    "perm": _R(r"\bpermutation", r"\barrange", r"nPr|ⁿPᵣ|P\(\s*n\s*,", r"\bseat", r"\bcircular", r"\bfactorial\b", r"\bwords? (formed|from)\b",
               r"\bcombination", r"nCr|ⁿCᵣ|C\(\s*n\s*,", r"\bselect", r"\bchoose\b", r"\bcommittee"),
    "stats": _R(r"\bmean\b", r"\bmedian\b", r"\bmode\b", r"\bvariance\b", r"standard deviation", r"σ", r"\bfrequency\b", r"\bhistogram",
                r"\bdistribution\b", r"\bdeviation\b", r"\bdata\b", r"\bbinomial\b", r"random variable", r"\bexpect"),
    "mapping": _R(r"\bfunction\b", r"\brelation\b", r"\bone.one\b", r"\bonto\b", r"\binjective", r"\bsurjective", r"\bbijective", r"\bmapping",
                  r"\bdomain\b", r"\bco-?domain", r"\bimage\b", r"\bpre-?image", r"\binverse\b", r"\bcomposite", r"f\s*:\s*\w+\s*→"),
    "pascal": _R(r"\bpascal", r"\bbinomial\b", r"\bcoefficients?\b", r"\(a\s*\+\s*b\)", r"nCr|ⁿCᵣ", r"general term", r"middle term"),
    "matrix": _R(r"\bmatri", r"\bdeterminant", r"\badjoint", r"\btranspose", r"\binverse of a\b", r"\bcofactor", r"\bminor\b", r"\bsymmetric\b",
                 r"\bsingular\b", r"\brow\b", r"\bcolumn\b", r"\|A\|", r"\bcramer"),
    "detarea": _R(r"\bdeterminant", r"\barea of (a )?triangle", r"\bcollinear"),
    "argand": _R(r"\bcomplex\b", r"\bargand", r"\biota\b", r"\bmodulus\b", r"\bargument\b", r"\bconjugate", r"\bz\s*=", r"\bi\s*²|\bi\^2", r"\bpolar form",
                 r"\beuler"),
    "seq": _R(r"\bsequence", r"\bseries\b", r"\bA\.?P\b", r"\bG\.?P\b", r"\barithmetic\b", r"\bgeometric\b", r"\bnth term", r"\bcommon (difference|ratio)",
              r"\bsum of (the )?(first )?n", r"\bS_?n\b", r"\bprogression"),
    "conic": _R(r"\bparabola", r"\bellipse", r"\bhyperbola", r"\bcircle\b", r"\bconic", r"\bfocus\b", r"\bfoci\b", r"\bdirectrix", r"\blatus rectum",
                r"\beccentricit", r"\bvertex\b", r"x²\s*/|y²\s*=", r"\baxis\b"),
    "unitcircle": _R(r"\bunit circle", r"\bradian", r"\bquadrant", r"\bASTC\b", r"\ball silver", r"\ballied angle", r"sin\s*\(\s*(90|180|π)",
                     r"\bsign of\b.*\b(sin|cos|tan)"),
    "trigplot": _R(r"\bgraph of (sin|cos|tan)", r"\bperiod", r"\bamplitude", r"\bsin\s*x\b", r"\bcos\s*x\b", r"\btan\s*x\b", r"\bperiodic"),
    "invtrig": _R(r"\binverse trig", r"sin⁻¹|cos⁻¹|tan⁻¹|arcsin|arccos|arctan", r"\bprincipal value", r"\bprincipal branch"),
    "fplot": _R(r"\bgraph\b", r"\bcurve\b", r"\bplot", r"\bf\(x\)", r"\by\s*=", r"\bparabola", r"\bmodulus function", r"\bgreatest integer",
                r"\bsignum", r"\bexponential", r"\blogarithm", r"\bpolynomial", r"\bshift", r"\btransform"),
    "piecewise": _R(r"\bpiecewise", r"\bcontinu", r"\bdiscontinu", r"\bjump\b", r"\bmodulus function", r"\bgreatest integer", r"\bsignum",
                    r"\bleft.hand\b", r"\bright.hand\b", r"\bdefined as\b", r"\bdifferentiab"),
    "limit": _R(r"\blimit", r"\blim\b", r"\bapproach", r"x\s*→", r"\bL'?H[oô]pital", r"\bindeterminate", r"0/0", r"∞/∞", r"\bsandwich", r"\bsqueeze"),
    "tangent": _R(r"\btangent", r"\bnormal\b", r"\bslope\b", r"\bderivative", r"dy/dx", r"\brate of change", r"\bgradient\b"),
    "extrema": _R(r"\bmaxim", r"\bminim", r"\bextrem", r"\bcritical point", r"\bstationary", r"\bincreasing", r"\bdecreasing", r"\bmonoton",
                  r"\bfirst derivative test", r"\bsecond derivative test", r"\binflection", r"\bconcav", r"\brolle", r"\bmean value"),
    "area": _R(r"\barea\b", r"\bdefinite integral", r"∫", r"\bbounded by", r"\bunder the curve", r"\bbetween (the )?curves", r"\bregion\b"),
    "slopefield": _R(r"\bdifferential equation", r"\bslope field", r"\bdirection field", r"\bdy/dx\s*=", r"\bsolution curve", r"\bfamily of curves",
                     r"\bgeneral solution"),
    "line2d": _R(r"\bstraight line", r"\bslope\b", r"\bintercept", r"\bdistance\b", r"\bsection formula", r"\bmidpoint", r"\bcollinear",
                 r"\bangle between (two )?lines", r"\bperpendicular", r"\bparallel", r"\bpoint.slope", r"\bline\b", r"\bcoordinate"),
    "vectors": _R(r"\bvector", r"\bdot product", r"\bcross product", r"\bscalar product", r"\bprojection", r"→|\bî|\bĵ|\bk̂", r"\bposition vector",
                  r"\bunit vector", r"\bdirection cosine", r"\btriangle law", r"\bparallelogram law"),
    "vec2d": _R(r"\bvector", r"\btriangle law", r"\bparallelogram law", r"\bresultant", r"\bcomponents?\b", r"\bposition vector", r"\bsection formula"),
    "vec3d": _R(r"\bvector", r"\bcross product", r"\bscalar triple", r"\bbox product", r"\bcoplanar", r"\b3d\b", r"\bthree.dimension", r"\bnormal\b",
                r"\bplane\b", r"\bdirection (cosine|ratio)"),
    "axes3d": _R(r"\b3d\b", r"\bthree.dimension", r"\bplane\b", r"\bline in space", r"\bdirection (cosine|ratio)", r"\bskew", r"\boctant",
                 r"\bdistance (of|from|between)", r"\bshortest distance", r"\bangle between (a )?(line|plane)", r"\(x,\s*y,\s*z\)"),
    "dirangles": _R(r"\bdirection (cosine|ratio|angle)", r"\bDCs?\b", r"\bDRs?\b", r"l²\s*\+\s*m²", r"\bα,\s*β,\s*γ", r"cos\s*α"),
    "dr2pt": _R(r"\bdirection ratios?\b.*\bjoin", r"\bjoining\b", r"\bsegment\b", r"\bP\(x₁", r"\bPQ\b", r"\bthrough (the )?(two )?points?\b"),
    "vecalg": _R(r"\bvector", r"\bcomponents?\b", r"\bmagnitude\b", r"\bzero vector", r"\bcollinear", r"\bequal vectors?", r"\badditive",
                 r"\btriangle (law|loop)", r"\bsubtract", r"\bscalar multipl", r"[îĵk̂]|\bi,\s*j,?\s*(and )?k\b", r"\bλa\b"),
    "incline": _R(r"\bslope\b", r"\binclination", r"\btan\s*θ", r"\bvertical line", r"\bhorizontal line", r"\bperpendicular", r"m₁\s*m₂|m1\s*m2",
                  r"\bparallel lines?", r"\bundefined\b.*\bslope|\bslope\b.*\bundefined"),
    "shiftorigin": _R(r"\bshift(ing)? (of )?(the )?origin", r"\btranslation of axes", r"X\s*=\s*x\s*[−-]\s*h"),
    "centroid": _R(r"\bcentroid", r"\bmedians?\b", r"\bincentre|\bincenter"),
    "rates": _R(r"\brate of change", r"\brelated rates?", r"d[AVSPr]/dt", r"\bdx/dt", r"\bw\.?r\.?t\.? time", r"\bper second\b", r"\bexpanding\b", r"\bincreasing at\b"),
    "graph": _R(r"\bgraph\b", r"\bcurve\b", r"\bplot", r"\bshaded", r"\bfeasible region", r"\blinear programming", r"\bconstraint", r"\bobjective function",
                r"\bcorner point", r"\bin n (tosses|rolls|trials)\b", r"\bas n\s*→"),
}


SUBJECT = [None]  # set by the rollout for the chapter in hand; the rules are Maths' (other subjects' families keep the strict judge only)


def fits(fam: str, idea: str) -> bool:
    if SUBJECT[0] != "maths":
        return True
    rule = ACCEPTS.get(fam)
    return True if rule is None else bool(rule.search(idea or ""))


def allowed(families, idea: str) -> list[str]:
    return [f for f in families if fits(f, idea)]
