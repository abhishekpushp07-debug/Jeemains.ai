"""Each state's own counselling codes -> the Rank tools' seat terms (used by build_neet.py).

A state's category counts only where it plainly is one of the tools' five (General / EWS / OBC / SC / ST) or its PwD or women's
seat: the state's own backward-class groups count as OBC and keep their own name ("EBC", "BC-B", "Ezhava"), so a card says
which list the seat belongs to. Sports, ex-servicemen, freedom fighters, NCC, regional, minority, management and NRI seats
are left out. A state quota seat needs that home state; a state's private "open" seats (UP's OPEN, MP non-domicile,
Uttarakhand open) are for every state.

Kerala, Tamil Nadu, Telangana, Jharkhand and J&K fill their seats on the state's own merit rank, not NEET AIR: those seats
are judged on the state rank the student types (no AIR -> state rank conversion is guessed).
Left out for now: Andaman and Nicobar (only its local categories), Meghalaya (its state-quota and central-pool lists are
mixed in one build), Puducherry (region-wise codes), Chandigarh / DNH and DD (no 2026 lists) and the states with no counselling data.
"""
import re

OBC = "OBC-NCL"


def C(cat, pwd=False, fem=False, lab=""):
    return cat, int(bool(pwd)), int(bool(fem)), lab


def table(t):
    return lambda code: t.get(code)


def ap(code):
    m = re.fullmatch(r"(OC|BC[A-E]|SC[1-3]|ST|EWS)(-PH)?-(G|F)", code)
    if not m:
        return None
    g, ph, sex = m.groups()
    if g.startswith("BC"):
        return C(OBC, ph, sex == "F", f"BC-{g[2]}")
    if g.startswith("SC"):
        return C("SC", ph, sex == "F", f"SC group {g[2]}")
    return C({"OC": "OPEN", "ST": "ST", "EWS": "EWS"}[g], ph, sex == "F")


def cg(code):
    m = re.fullmatch(r"(UR|OBC|SC|ST|EWS)-(NC|F|PH)", code)
    if not m:
        return None
    g, h = m.groups()
    return C({"UR": "OPEN", "OBC": OBC}.get(g, g), h == "PH", h == "F")


def two_letter(code, pat, names, labs=None):
    m = re.fullmatch(pat, code)
    if not m:
        return None
    g, h = m.group(1), m.group(2) or ""
    return C(names[g], "PH" in h, False, (labs or {}).get(g, ""))


def dl(code):
    return two_letter(code, r"(OP|BC|SC|ST|EW)(NO|PH)", {"OP": "OPEN", "BC": OBC, "SC": "SC", "ST": "ST", "EW": "EWS"})


def gj(code):
    return two_letter(code, r"(OP|SE|SC|ST|EW)(PH)?", {"OP": "OPEN", "SE": OBC, "SC": "SC", "ST": "ST", "EW": "EWS"}, {"SE": "SEBC"})


def od(code):
    return two_letter(code, r"(OP|EB|SC|ST|EW)(NO|PH)", {"OP": "OPEN", "EB": OBC, "SC": "SC", "ST": "ST", "EW": "EWS"}, {"EB": "SEBC"})


def hr(code):
    m = re.fullmatch(r"(UR|BC-A|BC-B|OSC|DSC|EWS)(-PH)?", code)
    if not m:
        return None
    g = m.group(1)
    base = {"UR": "OPEN", "BC-A": OBC, "BC-B": OBC, "OSC": "SC", "DSC": "SC", "EWS": "EWS"}[g]
    return C(base, m.group(2), False, {"BC-A": "BC-A", "BC-B": "BC-B", "OSC": "Other SC", "DSC": "Deprived SC"}.get(g, ""))


def mp(code):
    m = re.fullmatch(r"(UR|SC|ST|OBC|EWS)/(X|PH)/OP", code)
    if not m:
        return None
    g, h = m.groups()
    return C({"UR": "OPEN", "OBC": OBC}.get(g, g), h == "PH")


def mh(code):
    m = re.fullmatch(r"(OPEN|SC|ST|OBC|EWS)(\(W\))?", code)
    if m:
        return C({"OBC": OBC}.get(m.group(1), m.group(1)), False, m.group(2))
    m = re.fullmatch(r"PWD-(OPEN|SC|ST|OBC|EWS)", code)
    return C({"OBC": OBC}.get(m.group(1), m.group(1)), True) if m else None


def mn(code):
    c = code.upper().replace(" ", "")
    pwd = c.endswith("(PWD)")
    c = c.replace("(PWD)", "")
    base = {"GEN": "OPEN", "UR": "OPEN", "SC": "SC", "ST": "ST", "OBC-M": OBC, "OBC-MP": OBC, "OBC-TN": OBC}.get(c)
    return C(base, pwd, False, {"OBC-M": "OBC (Meitei)", "OBC-MP": "OBC (Meitei Pangal)", "OBC-TN": "OBC-TN"}.get(c, "")) if base else None


def rj(code):
    m = re.fullmatch(r"(UR|OB|EB|SC|ST|MB)(B|G)", code)
    if not m:
        return None
    g, sex = m.groups()
    return C({"UR": "OPEN", "OB": OBC, "EB": "EWS", "SC": "SC", "ST": "ST", "MB": OBC}[g], False, sex == "G", "MBC" if g == "MB" else "")


def tr(code):
    c = code.upper().replace(" ", "-")
    return {"UR": C("OPEN"), "SC": C("SC"), "ST": C("ST"), "OBC": C(OBC), "EWS": C("EWS"), "UR-PWD": C("OPEN", True)}.get(c)


def up(code):
    if code == "OPEN":
        return C("OPEN")
    m = re.fullmatch(r"(UR|BC|SC|ST|EW)(OP|GL|PH)", code)
    if not m:
        return None
    g, h = m.groups()
    return C({"UR": "OPEN", "BC": OBC, "EW": "EWS"}.get(g, g), h == "PH", h == "GL", "BC" if g == "BC" else "")


def uk(code):
    if code == "UR":
        return C("OPEN")
    m = re.fullmatch(r"(UR|OBC\(NCL\)|SC|ST|EWS)\((OPEN|WOMEN|PWD)\)", code)
    if not m:
        return None
    g, h = m.groups()
    return C({"UR": "OPEN", "OBC(NCL)": OBC}.get(g, g), h == "PWD", h == "WOMEN")


def wb(code):
    pwd = code.endswith(" PwD")
    c = code[:-4] if pwd else code
    base = {"UR": "OPEN", "SC": "SC", "ST": "ST", "OBC (Non-Creamy Layer)": OBC, "EWS": "EWS"}.get(c)
    return C(base, pwd) if base else None


def tn(code):
    pwd = False
    if " | " in code:
        code, h = code.split(" | ", 1)
        if h.upper() != "PWD":
            return None
        pwd = True
    m = {"OC": C("OPEN"), "BC": C(OBC, lab="BC"), "BCM": C(OBC, lab="BC (Muslim)"), "MBC&DNC": C(OBC, lab="MBC & DNC"), "SC": C("SC"),
         "SCA": C("SC", lab="SC (Arunthathiyar)"), "ST": C("ST")}.get(code)
    return (m[0], int(pwd), 0, m[3]) if m else None


def tg(code):
    m = re.fullmatch(r"(OPEN|BC[A-E]|SC[1-3]|ST|EWS)-(GEN|FEM)(-PHO)?", code)
    if not m:
        return None
    g, sex, ph = m.groups()
    if g.startswith("BC"):
        return C(OBC, ph, sex == "FEM", f"BC-{g[2]}")
    if g.startswith("SC"):
        return C("SC", ph, sex == "FEM", f"SC group {g[2]}")
    return C(g, ph, sex == "FEM")


def jh(code):
    m = re.fullmatch(r"(UR|BC-I|BC-II|SC|ST|EWS)(-PH)?", code)
    if not m:
        return None
    g = m.group(1)
    return C({"UR": "OPEN", "BC-I": OBC, "BC-II": OBC}.get(g, g), m.group(2), False, g if g.startswith("BC") else "")


def jk(code):
    m = re.fullmatch(r"(OM|SC|ST1|ST2|EWS|OBC)(-PWD\([A-Z]\))?", code.upper().replace(" ", ""))
    if not m:
        return None
    g = m.group(1)
    return C({"OM": "OPEN", "ST1": "ST", "ST2": "ST", "OBC": OBC}.get(g, g), m.group(2), False, {"ST1": "ST-1", "ST2": "ST-2"}.get(g, ""))


AS = {"UR": C("OPEN"), "OBC/MOBC(NCL)": C(OBC, lab="OBC/MOBC"), "SC": C("SC"), "ST(P)": C("ST", lab="ST (Plains)"),
      "ST(H)": C("ST", lab="ST (Hills)"), "EWS": C("EWS"), "PWD": C("OPEN", True)}
KL = {"SM": C("OPEN"), "EW": C("EWS"), "SC": C("SC"), "ST": C("ST"), "PD": C("OPEN", True), "EZ": C(OBC, lab="Ezhava"), "MU": C(OBC, lab="Muslim"),
      "LA": C(OBC, lab="Latin Catholic & Anglo Indian"), "BH": C(OBC, lab="OBC Hindu"), "BX": C(OBC, lab="OBC Christian"),
      "DV": C(OBC, lab="Dheevara"), "VK": C(OBC, lab="Viswakarma"), "KU": C(OBC, lab="Kudumbi"), "KN": C(OBC, lab="Kusavan")}


def home(label):
    return label, False


# state -> quotas (code -> (label, open to every state)), category rule, the rank its lists are on ("AIR" or the state's own)
# and, for a state's own merit rank, the short name on cards and what the rank box asks for.
RULES = {
    "Andhra Pradesh": {"quotas": {"CQ-UR": home("AP unreserved (state-wide)")}, "cat": ap},
    "Arunachal Pradesh": {"quotas": {"state": home("Arunachal state quota")}, "cat": table({"APST": C("ST", lab="APST"), "APST (PWD)": C("ST", True, lab="APST")})},
    "Assam": {"quotas": {k: home("Assam state quota") for k in AS}, "cat": table(AS)},
    "Bihar": {"quotas": {"UGMAC": home("Bihar state quota")},
              "cat": table({"UR": C("OPEN"), "EWS": C("EWS"), "BC": C(OBC, lab="BC"), "EBC": C(OBC, lab="EBC"), "SC": C("SC"), "ST": C("ST")})},
    "Chhattisgarh": {"quotas": {"GQ": home("Chhattisgarh govt quota")}, "cat": cg},
    "Delhi": {"quotas": {"HS": home("Delhi state quota (GGSIPU)")}, "cat": dl},
    "Gujarat": {"quotas": {"GQ": home("Gujarat state quota")}, "cat": gj},
    "Haryana": {"quotas": {"STATE": home("Haryana state quota")}, "cat": hr},
    "Himachal Pradesh": {"quotas": {"HP": home("Himachal state quota")},
                         "cat": table({"GEN": C("OPEN"), "SC": C("SC"), "ST": C("ST"), "OBC": C(OBC), "EWS": C("EWS")})},
    "Karnataka": {"quotas": {"G": home("Karnataka govt seat"), "P": home("Karnataka private (govt quota)")},
                  "cat": table({"GM": C("OPEN"), "1G": C(OBC, lab="Category 1"), "2AG": C(OBC, lab="2A"), "2BG": C(OBC, lab="2B"),
                                "3AG": C(OBC, lab="3A"), "3BG": C(OBC, lab="3B"), "SCG": C("SC"), "STG": C("ST")})},
    "Madhya Pradesh": {"quotas": {"MP-DOMICILE": home("MP domicile quota"), "NON-DOMICILE": ("MP non-domicile (sab states)", True)}, "cat": mp},
    "Maharashtra": {"quotas": {"STATE": home("Maharashtra state quota")}, "cat": mh},
    "Manipur": {"quotas": {"state": home("Manipur state quota")}, "cat": mn},
    "Odisha": {"quotas": {"State Quota": home("Odisha state quota")}, "cat": od},
    "Punjab": {"quotas": {"GOVT": home("Punjab govt quota")},
               "cat": table({"Open": C("OPEN"), "Scheduled Caste": C("SC"), "Backward Classes": C(OBC, lab="BC"), "EWS": C("EWS")})},
    "Rajasthan": {"quotas": {"Government": home("Rajasthan govt quota"), "General": home("Rajasthan general quota")}, "cat": rj},
    "Tripura": {"quotas": {"state": home("Tripura state quota")}, "cat": tr},
    "Uttar Pradesh": {"quotas": {"STATE": home("UP state quota")}, "cat": up, "open_cat": {"OPEN": "UP private open (sab states)"}},
    "Uttarakhand": {"quotas": {"UK-STATE": home("Uttarakhand state quota"), "UK-OPEN": ("Uttarakhand open (sab states)", True)}, "cat": uk},
    "West Bengal": {"quotas": {"State Quota": home("West Bengal state quota")}, "cat": wb},
    "Kerala": {"quotas": {"STATE": home("Kerala state quota")}, "cat": table(KL), "kind": "KEAM rank",
               "list": "Kerala rank", "ask": "Kerala medical rank (KEAM / CEE)"},
    "Tamil Nadu": {"quotas": {"GQ": home("Tamil Nadu govt quota"), "PWD": home("Tamil Nadu govt quota (PwD)")}, "cat": tn, "pwd_quotas": {"PWD"},
                   "kind": "TN GQ rank", "list": "TN rank", "ask": "Tamil Nadu merit rank (govt quota)"},
    "Telangana": {"quotas": {"CQ": home("Telangana state quota")}, "cat": tg, "kind": "KNRUHS merit rank",
                  "list": "Telangana rank", "ask": "Telangana state merit rank (KNRUHS)"},
    "Jharkhand": {"quotas": {"STATE": home("Jharkhand state quota")}, "cat": jh, "kind": "JCECEB State Merit List (CML) rank of the round",
                  "list": "Jharkhand rank", "ask": "Jharkhand state merit rank (JCECEB)"},
    "Jammu and Kashmir": {"quotas": {"state": home("J&K UT quota")}, "cat": jk, "kind": "J&K UT rank (JKBOPEE merit)",
                          "list": "J&K rank", "ask": "J&K UT merit rank (JKBOPEE)"},
}


def step(rnd):
    """A state's round -> the tools' four columns: R1, R2, R3 (mop-up), Stray (every later stray / spot / vacancy round).
    Special-category rounds (NCC, sports ...) are left out."""
    r = rnd.upper()
    if r in ("R1", "P1"):
        return 0
    if r in ("R2", "P2"):
        return 1
    if r in ("R3", "P3", "MOPUP"):
        return 2
    if r in ("NCC", "SPORTS", "JKM", "CAP", "PWD"):
        return None
    return 3
