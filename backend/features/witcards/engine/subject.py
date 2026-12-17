"""Root (speed-up): one engine, several subjects. The prompts were written for Physics; set_subject rebinds the subject word in every
system prompt (and the NCERT book name) for the chapter being run. Rules stay identical (gates, coverage, duplicates, floors)."""
from . import gold as G
from . import text2 as T
from . import verify as V

_BASE = {}
NAMES = ("VERIFY_SYS", "ARB_SYS"), ("SYSTEM", "CHECK_SYS"), ("RESPEC_SYS",)


def set_subject(subj: str):
    for mod, names in zip((V, T, G), NAMES):
        for n in names:
            base = _BASE.setdefault((mod.__name__, n), getattr(mod, n))
            setattr(mod, n, base.replace("physics", subj).replace("Physics", subj.title()))
    V.SUBJ = subj
