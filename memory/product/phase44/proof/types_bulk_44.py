"""Phase 44 pocket 1 (REQ-1095): official types for held colleges from UGC's official lists, one cached download per
list (research.net: robots, polite, cached). A college gets a type only when ONE line of the list names it AND its city
(the 43b name + city rule); the stored quote is that line, exactly as in the list's text. No line, two lines, or a
category our engineering types do not have (Central University) = still held, with the reason. Writes the entries
into data/colleges/types_official.json (existing entries kept) and prints the table.
    cd /app/backend && python3 /app/memory/product/phase44/proof/types_bulk_44.py"""
import json, re, sys
from pathlib import Path
sys.path.insert(0, "/app/backend")
from features.colleges.research import official as O, net, wikidata as W  # noqa: E402

LISTS = {"ugc_all": ("https://www.ugc.gov.in/oldpdf/Consolidated%20List%20of%20All%20Universities.pdf", "UGC consolidated list of universities"),
         "ugc_deemed": ("https://deemed.ugc.ac.in/Home/ListOfDeemedToBeUniversity", "UGC list of Deemed to be Universities")}
CATEGORY = {"(deemed university)": ("Deemed", "Deemed to be University"), "(state university)": ("State Govt", "State university"),
            "(private university)": ("Private", "Private university"), "(central university)": ("Central University", "Central University")}
# held colleges (engineering list position -> the name + city words the official line must have); the 1-25 / 26-50 batch reports
HELD = {14: ("s.r.m. institute of science and technology", "chennai|kattankulathur"), 20: ("anna university", "chennai"),
        22: ("siksha", "bhubaneswar"), 24: ("jamia mallia islamia", "delhi"), 29: ("thapar institute", "patiala"),
        33: ("kalasalingam", "krishnankoil|krishnan koil|virudhunagar"), 34: ("aligarh muslim university", "aligarh"),  # Phase 45: its batch position
        52: ("graphic era", "dehradun"), 67: ("sathyabama", "chennai"), 71: ("banasthali", "banasthali|tonk"),  # Phase 46
        69: ("international institute of information technology", "bangalore|bengaluru"),  # Phase 46 (settled: new)
        76: ("christ", "bangalore|bengaluru"), 84: ("jain", "bangalore|bengaluru"), 87: ("vel tech rangarajan", "chennai|avadi"), 89: ("chitkara", "rajpura|patiala"),  # Phase 47
        35: ("koneru lakshmaiah", "vaddeswaram|guntur"), 37: ("amity university", "gautam budh"),  # 37 Phase 45: the line prints Noida: matched through Wikidata P131 (same_place)
        38: ("international institute of information technology", "hyderabad"), 40: ("shanmugha arts", "thanjavur"),
        41: ("institute of chemical technology", "mumbai"), 45: ("saveetha institute", "chennai"), 46: ("symbiosis international", "pune"),
        47: ("sri sivasubramaniya nadar", "kalavakkam|chennai")}

# Phase 48: the medical list (python3 types_bulk_44.py medical); a state university's medical college -> "Govt Medical"
HELD_MED = {6: ("banaras hindu university", "varanasi"), 8: ("king george medical university", "lucknow"), 9: ("amrita vishwa vidyapeetham", "coimbatore"),
            12: ("d.y. patil vidyapeeth", "pune|pimpri"), 20: ("datta meghe", "wardha|nagpur"), 21: ("sri ramachandra", "chennai|porur"),
            24: ("kalinga institute of industrial technology", "bhubaneswar"), 11: ("saveetha institute", "chennai"),
            15: ("siksha", "bhubaneswar"), 18: ("s.r.m. institute of science and technology", "chennai|kattankulathur")}
MEDICAL = len(sys.argv) > 1 and sys.argv[1] == "medical"
if MEDICAL:
    HELD = HELD_MED
    CATEGORY = {**CATEGORY, "(state university)": ("Govt Medical", "State university")}


def entries(text: str) -> list:
    """The UGC consolidated list's entries: '<n>. <name, address> <year> (<category>)'."""
    return [m.group(0) for m in re.finditer(r"\d{1,4}\. (?:[^()]|\([a-z0-9\- ]{1,12}\)){5,300}?\((?:deemed|state|private|central)(?: \d{2}\.\d{2}\.\d{4})? university\)?", text)]  # Phase 45: "(private 24.03.2005 university"


def kind(row: str) -> str:
    m = re.search(r"\((deemed|state|private|central)\b", row)
    return f"({m.group(1)} university)"


def city_ok(row: str, city_re: str, list_city: str) -> bool:
    """The line prints the city, or (Phase 45, CTO) a place Wikidata puts in / around the list's city (P131 chain)."""
    if re.search(city_re, row):
        return True
    parts = [re.sub(r"[\d\-]+", " ", p).strip() for p in row.split(",")[1:]]
    return any(len(p) >= 4 and W.same_place(p, list_city) for p in parts)


def main():
    L = json.loads(Path(f"/app/backend/data/colleges/lists/{'medical' if MEDICAL else 'engineering'}_top200.json").read_text())["colleges"]
    ids = {k: L[k - 1]["id"] for k in HELD}
    texts = {}
    for k, (u, _) in LISTS.items():
        try:
            texts[k] = O.text_of(u)
        except net.Unreachable as e:
            texts[k] = ""
            print("list refused / unreachable:", u, e.reason)
    rows = entries(texts["ugc_all"])
    f = json.loads(O.TYPES.read_text())
    out = []
    for key, (name, city) in HELD.items():
        cid = ids[key]
        if not cid:
            continue
        if cid in f["colleges"]:
            out.append((cid, "already", f["colleges"][cid]["type"])); continue
        hit = [r for r in rows if name in r and city_ok(r, city, L[key - 1].get("city") or "")]
        dee = [m.start() for m in re.finditer(re.escape(name), texts["ugc_deemed"])]
        win = [texts["ugc_deemed"][i:i + 200] for i in dee if re.search(city, texts["ugc_deemed"][i:i + 200])]
        if not hit and len(win) == 1:  # UGC's own Deemed-to-be-University list: every row on it IS a deemed university
            q = win[0][:170]
            f["colleges"][cid] = {"type": "Deemed", "shown": "Deemed to be University", "source": LISTS["ugc_deemed"][0], "says": LISTS["ugc_deemed"][1],
                                  "quote": q, "matched_by": "name + city in one official row", "checked_on": net.today()}
            out.append((cid, "typed", f"Deemed: {q[:90]}")); continue
        if len(hit) != 1:
            out.append((cid, "held", f"{len(hit)} lines of the UGC list name it with its city (an affiliated college is not on UGC's university lists; AICTE's list is an online search, not a document)")); continue
        cat = kind(hit[0])
        typ, shown = CATEGORY[cat]
        if not typ:
            out.append((cid, "held", f"UGC: {shown}; the engineering types have no Central University (owner decision)")); continue
        f["colleges"][cid] = {"type": typ, "shown": shown, "source": LISTS["ugc_all"][0], "says": LISTS["ugc_all"][1], "quote": hit[0], "matched_by": "name + city in one official line" + ("" if re.search(city, hit[0]) else f" (the line's place is in {L[key - 1].get('city')}: Wikidata P131)"), "checked_on": net.today()}
        out.append((cid, "typed", f"{typ}: {hit[0][:90]}"))
    O.TYPES.write_text(json.dumps(f, indent=1, ensure_ascii=False) + "\n")
    for r in out:
        print(" | ".join(r))
    print({s: sum(1 for r in out if r[1] == s) for s in ("typed", "held", "already")})


main()
