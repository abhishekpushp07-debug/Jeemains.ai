"""Phase 42b (REQ-1017): free-licence photo candidates for a college from Wikimedia Commons (CLI only), for the
researcher to pick one per photo tab.

    python -m features.colleges.research.commons iit-bombay [--limit 20] [--out FILE]
    python -m features.colleges.research.commons --name "All India Institute of Medical Sciences, New Delhi" --short "AIIMS New Delhi" --city "New Delhi"

The same finder the picture pipeline uses (pictures._candidates: the college's own category and its sub-categories, then
search hits that clearly name the college; licence via pictures.licence: CC0 / PD / CC BY / CC BY-SA only, no NC / ND),
with the research rules on top: at least 1200 px wide; no logos, maps, plans, documents, scans, screenshots or posters,
no portraits / people / events (pictures.SKIP); teen-safe (nothing about nudity, violence, weapons, alcohol, smoking,
accidents or protests). Ranked best first: in the college's category, names the college, a campus word, wide, landscape.
Each candidate: file page, licence + licence URL, author, size. Picking and importing stays a separate, human step."""
import re
import sys

from features.colleges import pictures as pp
from features.colleges.research import net

MIN_W = 1200
UNSAFE = re.compile(r"nud(e|ity)|naked|topless|erotic|sex|porn|lingerie|blood|gore|injur|wound|corpse|dead body|weapon|gun|rifle|pistol|knife|"
                    r"alcohol|beer|wine|liquor|whisk(e)?y|vodka|cigarette|smok(e|ing)|tobacco|drug|accident|crash|riot|protest|violence|fire\b|burning", re.I)
# Phase 44 (CTO bug 2): events / people / wildlife / close-ups are not campus photos (title + categories)
EVENT = re.compile(r"celebrat|anniversar|\bsprint\b|workshop|conference|meet-?up|seminar|audience|backdrop|vox ?pop|\bfever\b|screening|selfie|"
                   r"group (photo|picture|pic)|wikipedia|wikimedia|wikiconference|edit-?a-?thon|debian|open[- ]?source|open software|foss\b|hackathon|"
                   r"\b(nilgai|deer|peacocks?|peafowl|peahen|birds?|monkeys?|langur|dogs?|cats?|cows?|snakes?|butterfl(y|ies)|insects?|antelopes?|blackbuck|owls?|squirrels?|parrots?|kingfisher)\b|"
                   r"\b(flowers?|lil(y|ies)|lotus|blossoms?|ponds?|food|meals?|thali|dish(es)?|breakfast|lunch|dinner)\b|"
                   r"pro ?show|\bfest\b|festival|techfest|techkriti|tathva|saarang|shaastra|kshitij|mood indigo|racing|exhibitions?|concert|temp(orary)? ?campus|live show|\bdj\b|['’]\d{2}\b|\b(19|20)\d{2} (edition|batch)\b", re.I)
PREFER = re.compile(r"building|campus|main building|library|aerial|academic|block|department|gate|hall|auditorium|bhavan|bhawan|lecture", re.I)
SCAN = re.compile(r"\bscan(ned)?\b|scanned|photocopy|page \d+|\bpdf\b|form\b|admit card|notice|prospectus|brochure|timetable", re.I)


def _credit(a: str) -> str:
    """The author's name only: "This Photo was taken by Timothy A. Gonsalves.  Feel free to use ..." -> "Timothy A. Gonsalves"."""
    m = re.match(r"\s*(?i:this (photo|picture|image) (was )?taken by)\s+(.+?\w{2,})(\.(\s|$)|$)", a or "")
    return m.group(3).strip() if m else a


def candidates(c: dict, limit: int = 20) -> dict:
    found = pp._candidates(c, set(), min_width=MIN_W)
    keep, dropped = [], {"unsafe": 0, "scan": 0, "portrait_shape": 0, "panorama_or_low": 0, "event_people_animal": 0}
    for x in found:
        text = f"{x['title']} {x['caption']} {x.get('categories', '')}"
        if UNSAFE.search(text):
            dropped["unsafe"] += 1
            continue
        if SCAN.search(text):
            dropped["scan"] += 1
            continue
        if not x.get("height") or x["height"] < 700 or x["width"] > 2 * x["height"]:  # Phase 44: an extreme panorama / a thin strip blurs full screen
            dropped["panorama_or_low"] += 1
            continue
        if EVENT.search(text):
            dropped["event_people_animal"] += 1
            continue
        if x.get("height") and x["height"] > x["width"] * 1.25 and x["height"] < 1080:  # Phase 45 (CTO): a tall campus photo suits a phone
            dropped["portrait_shape"] += 1  # screen; only a small one (< 1080 px tall: blurs full screen) is dropped. People / events stay out (rules above / below)
            continue
        keep.append({"rank": len(keep) + 1, "file_page": x["page"], "title": x["title"], "license": x["license"], "license_url": x["license_url"],
                     "author": _credit(x["author"]), "width": x["width"], "height": x.get("height"), "found_in": x.get("found_in"), "in_category": x.get("in_category"), "score": round(x["score"], 2),
                     "preview": x["url"], "caption_from_file_name": x["caption"], "categories": x.get("categories", ""), **({"trusted": x["trusted"]} if x.get("trusted") else {})})
    return {"college": {k: c[k] for k in ("name", "short", "city")}, "fetched_on": net.today(), "rules": f"free licence, >= {MIN_W} px wide, teen-safe, no logos / maps / documents / portraits",
            "candidates": keep[:limit], "more": max(0, len(keep) - limit), "dropped_by_research_rules": dropped}


# ---------- Phase 43a pocket e (REQ-1046 / 1047, Q-414): the variety picker ----------
PLACE_WORDS = re.compile(r"research park|hostel|library|gate|lake|temple|auditorium|hospital|stadium|convocation|lecture hall|academic (block|zone)|"
                         r"main building|administrative|guest house|open air theatre|oat|garden|mosque|church|clock tower|workshop|department", re.I)


def _subject_words(c: dict) -> set:
    t = re.sub(r"\.(jpe?g|png|tiff?|webp)$", "", c.get("title", "").replace("File:", ""), flags=re.I).replace("_", " ")
    return {w for w in re.findall(r"[a-z]{3,}", t.lower()) if not re.search(r"\d", w)} - {"the", "and", "view", "img", "dsc", "jpg", "photo", "from", "with"}


def sub_place(c: dict, college_key: set, subcats: set) -> str:
    """The sub-place a photo shows: the college's own sub-category it sits in (also when only listed in its categories),
    else a place word of its title (hostel, library, research park ...), else the whole college (the main campus)."""
    cat = c.get("in_category") or ""
    if cat and pp._full_key(cat.removeprefix("Category:")) not in college_key:
        return cat.removeprefix("Category:")
    cats = c.get("categories", "") or ""
    hit = next((s for s in sorted(subcats) if s and s in cats), None)
    if hit:
        return hit
    m = PLACE_WORDS.search(c.get("title", ""))
    return m.group(0).lower() if m else ""


# Phase 44: places that are other campuses of one brand (BITS Goa / Dubai / Hyderabad, VIT Bhopal / AP, Amrita Amritapuri ...)
BRANCH_PLACES = {"goa", "dubai", "hyderabad", "bhopal", "amaravati", "amritapuri", "bengaluru", "bangalore", "mysuru", "mysore", "kochi",
                 "chennai", "sonipat", "mauritius", "malaysia", "singapore", "sharjah", "doha", "muscat", "london", "tashkent", "uzbekistan", "zanzibar", "abu dhabi"}
# Phase 45: words of the lists' city fields that are not a city (categories carry them: "Himachal Pradesh", "North Campus")
GENERIC_PLACE = {"north", "south", "east", "west", "central", "pradesh", "institute", "nagar", "district", "greater", "city",
                 "technology", "university", "college", "campus", "india", "national", "science", "sciences", "engineering"}
# Phase 45 (CTO): landscapes and other places are not the campus, unless the title names a campus building
LANDSCAPE = re.compile(r"\b(forests?|woods?|jungle|rivers?|streams?|rivulet|nala|nullah|hills?|hillock|mountains?|peaks?|valley|lakes?|ponds?|"
                       r"waterfalls?|falls|sunsets?|sunrise|sky|skies|clouds?|roads?|highway|village|gaon|panorama of|landscape|meadow|trek|trail)\b", re.I)
BUILDING = re.compile(r"building|block|hall|library|department|dept|hostel|gate|campus|auditorium|lecture|academic|admin|"
                      r"bhavan|bhawan|centre|center|complex|tower|mess|canteen|stadium|lab", re.I)
_TITLE_STOP = {"view", "from", "near", "with", "inside", "outside", "front", "back", "main", "night", "evening", "morning", "photo",
               "image", "picture", "panorama", "aerial", "winter", "summer", "monsoon", "snow", "rain", "burnt", "pine", "green", "beautiful", "below", "above",
               "dsc", "img", "jpg", "jpeg", "png", "file", "the", "and", "india", "indian"}


def other_place(bare: str, college: dict, own_all: set) -> bool:
    """A title word that Wikidata knows as a place (label = the word, has P131) and that is not the college's city or in it
    (same_place, P131): "Salgi", "Uhl". Cached; only words of >= 3 letters that are not the college's own words."""
    from features.colleges.research import wikidata as W
    city = college.get("city") or ""
    for w in dict.fromkeys(re.findall(r"\b[A-Z][a-z]{2,}\b", bare)):
        lw = w.lower()
        if lw in own_all or lw in _TITLE_STOP or lw in GENERIC_PLACE:
            continue
        try:
            if W.is_place(w) and not W.same_place(w, city):
                return True
        except Exception:  # noqa: BLE001 - Wikidata unreachable: the word is not judged
            continue
    return False


# Phase 46 (CTO): a photo is kept only when its title or its own file category names a campus subject
# Phase 47: "institute" is not a subject (it matched the college's own name in its category)
SUBJECT = re.compile(r"building|block|\bhall\b|main building|\bgate\b|gateway|entrance|library|department|\bdept\b|hostel|auditorium|"
                     r"lecture|academic|campus view|view of (the )?campus|aerial|convocation|central facility|tower|bhavan|bhawan|complex|"
                     r"school of|centre|center|laborator|\blab\b|admin|mensa|canteen|stadium|sports", re.I)
SUBJECT_TITLE = re.compile(r"campus (view|aerial|panorama)|(main|central|academic) campus|view of (the )?campus|campus from above", re.I)  # Phase 47: a bare "campus" ("evenings at campus") is no subject
BINOMIAL = re.compile(r"\b[A-Z][a-z]{3,} (indica|[a-z]{3,}(us|um|is|ae|ii|ensis|ica|ata|ifolia|iflora|oides|ana|ella))\b")
PLANT = re.compile(r"\b(trees?|plants?|gardens?|flora|shrubs?|bamboo|banyan|neem|palms?|grass|lawn|foliage|blooms?|botanical)\b", re.I)
PEOPLE = re.compile(r"\b(award(s|ee)?|prize|ceremony|felicitat\w*|people|students?|professor|prof|dr|director|visit|"
                    r"inaugurat\w*|guests?|speech|talk|team|group|members?|delegat\w*|chief guest)\b", re.I)
NOTICE = re.compile(r"notice|poster|banner|plaque|hoarding|sign ?board|name ?board|\bboard\b", re.I)
DARK = 85  # mean luminance (0-255) of the 160 px thumb; calibrated: the known-bad dim room "HCU Campus View" = 80, the weakest good photo 98


def _luma(url: str) -> float | None:
    import io
    from PIL import Image, ImageStat
    try:
        b = net.fetch(url)
        im = Image.open(io.BytesIO(b[0] if isinstance(b, tuple) else b)).convert("L")
        im.thumbnail((160, 160))
        return ImageStat.Stat(im).mean[0]
    except Exception:  # noqa: BLE001 - not fetched: not judged dark
        return None


def weak(c: dict, bare: str, college: dict, board_used: list) -> str | None:
    """Phase 46 (CTO): why a candidate is not a campus photo (None = keep): plants / people / events / boards / no named
    campus subject (the POSITIVE rule) / too dark. Every older reject rule still runs too."""
    own = {w for w in re.findall(r"\b[A-Z]{2,6}\b", f"{college.get('short', '')} {college.get('name', '')}")}
    own |= {"".join(m.split(".")).replace(" ", "") for m in re.findall(r"\b(?:[A-Z]\. ?){2,4}", college.get("name", ""))}  # "R. V." -> RV
    subj = SUBJECT.search(bare) or SUBJECT_TITLE.search(bare)
    if not subj and re.search(r"\bcampus\b", bare, re.I):  # "IIT Guwahati Campus": a campus view named after the college itself
        names = [x for x in (college.get('short'), college.get('name'), re.split(r"\s+(?:of|for)\s+", college.get('name') or '')[0]) if x and len(x.split()) >= 2 or x == college.get('short')]  # + "R. V. College"
        subj = any(re.sub(r"[^a-z]", "", x.lower()) in re.sub(r"[^a-z]", "", bare.lower()) for x in names)
    if BINOMIAL.search(bare) or PLANT.search(bare):
        return "plant_tree_garden"
    acronyms = {w for w in re.findall(r"\b[A-Z]{2,5}\b", bare)} - own - {"IIT", "NIT", "IIIT", "IIM", "IISER", "AIIMS", "DSC", "IMG", "JPG"}
    if PEOPLE.search(bare) or (acronyms and not subj and not c.get("trusted")):  # P18: a curated image may carry the college's own initials
        return "people_award_event"
    if NOTICE.search(bare) and (board_used or not re.search(r"gate|entrance|main|name ?board|\bboard\b", bare, re.I) or re.search(r"notice|poster|banner|hoarding", bare, re.I)):
        return "notice_board"
    cat = re.sub(r"(?i)category:", "", c.get("in_category", "") or "").replace(college.get("name", ""), "")
    if not (subj or SUBJECT.search(cat) or c.get("trusted")):  # Phase 47: Wikidata P18 (the item's curated image) needs no subject word
        return "no_campus_subject"
    if c.get("preview") and (lum := _luma(c["preview"])) is not None and lum < DARK:
        return "too_dark"
    return None


THING = re.compile(r"\b(circuits?|robots?|racing|car|bike|workshops?|exhibitions?|volunteers?|concerts?|performances?|delegates|conference|seminar|"
                   r"graffiti|posters?|logo|portrait|selfie|crowd|queue|team)\b", re.I)  # Phase 43b (Q-424)


def pick(cands: list, college: dict, n: int = 4, other_cities: set = frozenset(), vision: bool = False) -> dict:
    """Up to n photos of DIFFERENT subjects: own-category files first (then search hits, each best score first), at
    most 1 photo per sub-place, no near-duplicates (same author + overlapping title words, or titles that are the same
    without numbers). -> {picked [...with sub_place], skipped {same_sub_place, near_duplicate}}."""
    key = {pp._full_key(college["name"]), pp._full_key(college.get("short") or college["name"])}
    subcats = {x["in_category"].removeprefix("Category:") for x in cands if x.get("in_category") and pp._full_key(x["in_category"].removeprefix("Category:")) not in key}
    own = lambda x: x.get("found_in") == "category" and pp._full_key((x.get("in_category") or "").removeprefix("Category:")) in key
    rank = lambda x: (not own(x), x.get("found_in") != "category", not PREFER.search(f"{x.get('title', '')} {x.get('categories', '')}"), -(x.get("score") or 0))  # Phase 44: campus subjects first
    order = sorted(cands, key=rank)  # own category, its sub-categories, search
    picked, places, skipped, main_used = [], set(), {"same_sub_place": 0, "near_duplicate": 0, "not_a_place": 0, "another_city": 0, "search_not_named": 0}, 0
    # Phase 43b (Q-424): a search hit (not in the college's own Commons category) must NAME the college in its own title:
    # the full name, or its acronym together with its city ("AIIMS New Delhi's Ward Block"); never a nearby station
    acr = {w.lower() for w in re.findall(r"\b[A-Z]{3,}\b", college.get("short") or "")}
    city_w = set(re.findall(r"[a-z]{4,}", (college.get("city") or "").lower()))
    def named(x):
        t = re.sub(r"[_\-]", " ", x.get("title", "")).lower()
        tw = set(re.findall(r"[a-z]+", t))
        short = college.get("short") or ""
        return (pp._full_key(college["name"]) in pp._full_key(t) or (len(short.split()) >= 2 and pp._full_key(short) in pp._full_key(t))
                or bool(acr & tw and city_w & tw))
    # Hostels are one sub-place (REQ-1046 follow-up): a "hostel" title or sub-category, or a title naming a hostel that has
    # its own "<Name> hostel" sub-category (IIT Madras: "Mandakini Mahanadi Tamiraparani IITM" = 3 hostels).
    hostel_names = ({w for s in subcats if re.search(r"hostel", s, re.I) for w in re.findall(r"[a-z]{4,}", s.lower())} - {"hostel", "hostels", "campus", "india"}
                    - set(re.findall(r"[a-z]{4,}", f"{college['name']} {college.get('short', '')}".lower())))
    own_city = {w for w in re.findall(r"[a-z]{4,}", (college.get("city") or "").lower())}
    elsewhere = {c for c in other_cities if len(c) >= 5 and c not in own_city and c not in GENERIC_PLACE}
    own_all = own_city | set(re.findall(r"[a-z]{3,}", f"{college['name']} {college.get('short', '')} {college.get('state', '')}".lower()))
    words_of = lambda x: set(re.findall(r"[a-z]{3,}", x.lower()))
    college_words = words_of(f"{college['name']} {college.get('short', '')}") - {"the", "and", "institute", "college", "university", "technology", "medical", "sciences"}
    board_used: list = []  # Phase 46: at most 1 name board (at the main gate)
    while order and len(picked) < n:
        # equal quality (same rank key): a not-yet-used author first
        authors = {o.get("author") for o in picked}
        c = next((x for x in order if rank(x) == rank(order[0]) and x.get("author") not in authors), order[0])
        order.remove(c)
        bare = re.sub(r"\.(jpe?g|png|tiff?|webp)$", "", c.get("title", "").replace("File:", ""), flags=re.I).strip()
        if re.fullmatch(r"[A-Z]{2,8}\d*", bare):  # Phase 43b: a title that is only a code ("UCES"): no campus subject named (an event photo)
            skipped["no_subject"] = skipped.get("no_subject", 0) + 1
            continue
        if not BUILDING.search(f"{bare} {c.get('in_category', '')}") and (LANDSCAPE.search(f"{bare} {c.get('categories', '')}") or other_place(bare, college, own_all)):  # Phase 45 (CTO): a forest /
            skipped["landscape_other_place"] = skipped.get("landscape_other_place", 0) + 1  # a river / a village, not the campus
            continue
        if re.search(r"church|cathedral|temple|mosque|masjid|gurudwara", bare, re.I) and not named(c):
            skipped["not_a_place"] += 1  # Phase 44: a town's church / temple ("St. John's Church Roorkee"), not the college's own
            continue
        if THING.search(bare):  # an object or an event ("Huge circuit", "Technoholics ... workshop"): not a campus place
            skipped["not_a_place"] += 1
            continue
        if c.get("found_in") == "search" and not named(c):
            skipped["search_not_named"] += 1
            continue
        bk = pp._full_key(bare)
        if not (PREFER.search(bare) or PLACE_WORDS.search(bare) or any(k and k in bk for k in key | acr | {pp._full_key(w) for w in city_w})
                or re.search(r"tree|forest|mensa|canteen|road|view|lawn|ground|tower|centre|center|school|park|entrance", bare, re.I)):
            skipped["no_subject"] = skipped.get("no_subject", 0) + 1  # Phase 44: a bare name ("Thomas smith"): no campus subject named
            continue
        tc = re.sub(r"[_\-]", " ", f"{c.get('title', '')} {c.get('categories', '')}").lower()
        branch = {m for m in re.findall(r"\b([a-z]{3,}) campus\b", tc) if m not in own_all} & (elsewhere | BRANCH_PLACES)
        if branch or (elsewhere and set(re.findall(r"[a-z]{5,}", tc)) & (elsewhere - own_all)) or (set(re.findall(r"[a-z]{3,}", tc)) & (BRANCH_PLACES - own_all)):
            skipped["another_city"] += 1  # another campus of the same name ("VIT Bhopal" in VIT Vellore's category)
            continue
        place = sub_place(c, key, subcats)
        hostel_title = set(re.findall(r"[a-z]{4,}", re.sub(r"[_\-]", " ", c.get("title", "")).lower())) & hostel_names
        if re.search(r"hostel", place, re.I) or hostel_title:
            place = "hostel"
        if place and place in subcats and not (PLACE_WORDS.search(place) or re.search(r"building|block|campus|hall|park|centre|center|school", place, re.I) or words_of(place) & college_words):
            skipped["not_a_place"] += 1  # a sub-category named after a person or an event ("Lakshmi Sahgal"): not a campus subject
            continue
        words = _subject_words(c)
        dup = any((words and (len(words & o["_w"]) / max(1, len(words | o["_w"])) >= 0.6)) or
                  (c.get("author") and c.get("author") == o["author"] and len(words & o["_w"]) >= max(2, len(words) // 2)) for o in picked)
        why = weak(c, bare, college, board_used)  # Phase 46 (CTO): the POSITIVE rule + plants / people / boards / dark
        dark = why == "too_dark"
        if why and not (dark and vision):  # Phase 48: a dark photo the vision check calls "building" may stay
            skipped[why] = skipped.get(why, 0) + 1
            continue
        if NOTICE.search(bare):
            board_used.append(c["file_page"])
        if dup:
            skipped["near_duplicate"] += 1
            continue
        if place and place in places:
            skipped["same_sub_place"] += 1
            continue
        if vision:  # Phase 48 (CTO): the one AI use, a yes/no vision check; unchecked (outage / cap) -> not added
            from features.colleges.research import vision as V
            from features.colleges.research import net
            v = V.check(c["title"], None, college.get("id") or college["name"], fetch=lambda u=c.get("preview"): net.fetch(u)[0])
            if v is None:
                skipped["vision_unchecked"] = skipped.get("vision_unchecked", 0) + 1
                continue
            if not v["keep"] or (dark and v["label"] != "building"):
                skipped[f"vision_{v['label']}"] = skipped.get(f"vision_{v['label']}", 0) + 1
                continue
        if not place:  # the main campus: different buildings, so more than one is fine while titles differ
            main_used += 1
        places.add(place) if place else None
        picked.append({**c, "sub_place": place or "main campus", "_w": words})
    return {"picked": [{k: v for k, v in x.items() if k != "_w"} for x in picked], "skipped": skipped}


async def _college(cid: str) -> dict | None:
    from core.db import get_db
    return await get_db()["colleges"].find_one({"id": cid}, {"_id": 0, "name": 1, "short": 1, "city": 1})


def main(argv: list) -> int:
    if not argv or "-h" in argv or "--help" in argv:
        print(__doc__)
        return 0 if argv else 2
    opt = lambda k: argv[argv.index(k) + 1] if k in argv else None
    if opt("--name"):
        c = {"name": opt("--name"), "short": opt("--short") or opt("--name"), "city": opt("--city") or ""}
    else:
        import asyncio
        c = asyncio.run(_college(argv[0]))
        if not c:
            print(f"'{argv[0]}' hamari list mein nahi. --name / --short / --city do.")
            return 2
    res = candidates(c, int(opt("--limit") or 20))
    net.out(res, opt("--out"))
    return 0 if res["candidates"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
