"""Part 1.1 pocket 1 (plan v10): who can apply in each state, from its 2026 information bulletin.

Each state's rule is written in plain words from the printed clause and rests on the bulletin's own words:
- a text page: every quoted phrase must be printed on its page (free reader, PyMuPDF);
- a scanned page (no text layer; Hindi scans the free OCR here cannot read): Claude is asked once whether each stated
  fact is printed on that page (owner: Claude reads only where the free reader fails). Every fact must come back yes;
  the agent's own reading of the page wrote the facts, so two reads agree before a rule is used. The answer is cached
  by the page's fingerprint and the facts: a re-run never pays twice.
Bulletins are kept like every list (states_register.keep, kind "bulletin": object storage + fingerprint).
A state or UT without a bulletin found gets a note saying what was tried, never a guessed rule.
-> wc_college_rules {_id "<state>:2026:domicile", state, year, kind, status, words[], source{doc, name, url, page},
   quotes[] | facts[], check}; old values kept in "before" (rules.put)
Run: python3 domicile.py [dry]
"""
import datetime as dt
import hashlib
import json
import re
import sys
from pathlib import Path

import pymupdf

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "mcc"))
sys.path.insert(0, str(HERE.parent / "states"))
from docs import db  # noqa: E402
from rules import put  # noqa: E402
from states_register import keep  # noqa: E402
import claude  # noqa: E402

DATA = HERE / "data"
CHECKS = DATA / "fact_checks.json"  # Claude's answers, by page fingerprint + facts
YEAR = 2026

RULES = [
    {"state": "Maharashtra", "doc": "mh_2026_bulletin", "file": "mh_2026_bulletin.pdf", "page": 16,
     "name": "State CET Cell, Maharashtra: NEET UG 2026 Information Brochure (Health Science courses)",
     "url": "https://statecetcell.s3.ap-south-1.amazonaws.com/2026/UG26/UG-26_IB.pdf",
     "words": [
         "State quota seats: you must be domiciled in Maharashtra and have passed both 10th (SSC) and 12th (HSC) "
         "from schools or colleges in Maharashtra.",
         "Passed 10th outside Maharashtra in 2017 or earlier: eligible if your 12th is from Maharashtra and you hold a "
         "Maharashtra domicile certificate.",
         "Exceptions to the 10th / 12th rule: children of Maharashtra government employees posted outside the state, "
         "defence families domiciled in Maharashtra, and the other cases in rules 4.7, 4.8 and Annexures C and E.",
         "Institutional quota seats (MBBS, BDS) in private colleges: open to any NEET-qualified candidate from all India, "
         "including NRI, OCI and outside-Maharashtra candidates, on merit, through the State CET Cell's rounds.",
         "OCI candidates (OCI status on or before 04/03/2021) may take state seats only with 10th and 12th from "
         "Maharashtra and Maharashtra domicile or 10 years' stay in the state.",
     ],
     "quotes": [
         (16, "The Candidates must be Domicile of Maharashtra"),
         (16, "must have passed the SSC or equivalent examination from an Institution situated in the state of Maharashtra"),
         (16, "Candidate who has passed SSC or equivalent examination in 2017 or prior to that, from an institute outside "
              "the State of Maharashtra is also eligible to seek admission"),
         (16, "Higher Secondary Certificate (HSC/12th Standard) or equivalent examination, from an Institution situated in "
              "the State of Maharashtra"),
         (15, "Any eligible candidate on All India basis can be admitted including Non-Resident Indians (NRI) and Overseas "
              "Citizens of India (OCI), as well as Outside Maharashtra candidate (OMS)"),
         (15, "obtained the OCI status on or before 04/03/2021"),
         (17, "Children of employees of the Government of Maharashtra or its Undertaking posted on deputation or transfer "
              "to a place outside the State of Maharashtra"),
     ]},
    {"state": "Uttar Pradesh", "doc": "up_2026_bulletin", "file": "up_2026_bulletin.pdf", "page": 4,
     "name": "DGME Uttar Pradesh: UP NEET UG 2026 counselling brochure (UGBrochure.pdf), chapter 2 (eligibility)",
     "url": "https://upneet.gov.in/pdffile/UGBrochure.pdf",
     "words": [
         "Government medical and dental colleges: you must be a domicile (mool niwasi) of Uttar Pradesh.",
         "Passed both High School (10th) and Intermediate (12th) in UP: no domicile certificate needed.",
         "Passed one or both outside UP but a UP domicile: a domicile / general residence certificate from a UP competent "
         "authority, in the government's format, is required.",
         "Private medical and dental colleges, private universities and minority institutions: UP domicile is not "
         "needed; students from other states who passed 10th and 12th may also take part.",
         "Reserved-category students from other states: only the general (unreserved) NEET cut-off applies to them in "
         "UP's counselling.",
         "A seat allotted in UP's 2025 stray or special stray round and not taken: not eligible for 2026 counselling.",
     ],
     "facts": [
         "Admission to the state's government medical and dental colleges requires the candidate to be a domicile "
         "(mool niwasi) of Uttar Pradesh.",
         "Candidates who passed both High School and Intermediate (or equivalent) from Uttar Pradesh do not need a "
         "domicile / general residence certificate.",
         "Candidates who passed one or both of these outside Uttar Pradesh and are domiciles of Uttar Pradesh must submit "
         "a domicile / general residence certificate issued by a competent authority of Uttar Pradesh in the prescribed format.",
         "For private medical and dental colleges, universities and minority institutions, being a domicile of Uttar "
         "Pradesh is not required, and candidates from other states are also eligible to take part.",
         "Reserved-category candidates of other states are eligible only under the unreserved category cut-off and do "
         "not get the benefit of the reserved-category cut-off.",
         "Candidates allotted a seat in the UP NEET UG 2025 stray or special stray vacancy round who did not take "
         "admission are not eligible for the 2026 counselling.",
     ]},
]

# states and UTs with no bulletin found yet: what was tried (a note, never a guessed rule)
NOTES = {}


def norm(s):
    s = s.replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"')
    return re.sub(r"\s+", " ", s).strip().lower()


def check_quotes(doc, quotes):
    return [f"p{p}: {q[:60]}" for p, q in quotes if norm(q) not in norm(doc[p - 1].get_text())]


def check_facts(data, page, facts):
    key = f"{hashlib.sha256(data).hexdigest()}:{page}:{hashlib.sha256(json.dumps(facts).encode()).hexdigest()[:16]}"
    cache = json.loads(CHECKS.read_text()) if CHECKS.exists() else {}
    if key not in cache:
        ask = (f"This is page {page} of an official state admission bulletin for NEET UG 2026 counselling. For each "
               "numbered statement, say whether this page itself prints it (the same meaning, in any language). "
               'Return a JSON array [{"n": int, "printed": true | false, "words": "the printed sentence it rests on, '
               'copied as printed, or empty"}].\n' + "\n".join(f"{i + 1}. {f}" for i, f in enumerate(facts)))
        cache[key] = claude.as_json(claude.ask(ask, [claude.page_image(data, page)], kind="rule_check", max_tokens=4000))
        CHECKS.write_text(json.dumps(cache, ensure_ascii=False, indent=1))
    ans = cache[key]
    bad = [f"fact {i + 1} not printed" for i, a in enumerate(ans) if not a.get("printed")]
    if len(ans) != len(facts):
        bad.append(f"{len(ans)} answers for {len(facts)} facts")
    return bad, ans


def main():
    dry = "dry" in sys.argv[1:]
    d = db()
    now = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    states = sorted(a["_id"] for a in d.wc_college_authorities.find({}, {"_id": 1}))
    done = {}
    for r in RULES:
        data = (DATA / r["file"]).read_bytes()
        doc = pymupdf.open(stream=data)
        if "quotes" in r:
            bad, check = check_quotes(doc, r["quotes"]), {"how": "every quote printed on its page (free text read)", "quotes": len(r["quotes"])}
        else:
            bad, ans = check_facts(data, r["page"], r["facts"])
            check = {"how": "scanned page: the agent's reading wrote the facts; Claude, asked separately, found each printed",
                     "answers": ans}
        status = "held" if bad else "checked"
        print(f"{r['state']:28} {status:8} {bad or ''}")
        done[r["state"]] = status
        if dry:
            continue
        ref = {"name": r["name"], "url": r["url"], **({"via": r["via"]} if r.get("via") else {})}
        keep(d, r["doc"], ref, "bulletin", YEAR, r["state"], data)
        put(d.wc_college_rules, f"{r['state']}:{YEAR}:domicile",
            {"state": r["state"], "year": YEAR, "kind": "domicile", "status": status, "words": r["words"],
             "source": {"doc": r["doc"], "name": r["name"], "url": r["url"], "page": r["page"]},
             **({"quotes": [{"page": p, "text": q} for p, q in r["quotes"]]} if "quotes" in r else {"facts": r["facts"]}),
             "check": {**check, **({"failed": bad} if bad else {})}}, now)
    for st, why in NOTES.items():
        done[st] = "note"
        if not dry:
            put(d.wc_college_rules, f"{st}:{YEAR}:domicile", {"state": st, "year": YEAR, "kind": "domicile", "status": "note",
                                                              "note": why}, now)
    left = [s for s in states if s not in done]
    print(f"{len(states)} states / UTs: {sum(v == 'checked' for v in done.values())} checked, "
          f"{sum(v == 'held' for v in done.values())} held, {sum(v == 'note' for v in done.values())} notes, {len(left)} left: {left}")


if __name__ == "__main__":
    main()
