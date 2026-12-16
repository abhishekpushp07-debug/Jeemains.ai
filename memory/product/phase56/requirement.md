# Phase 56: Engineering content v2: segmented design + rich facilities (pilot of 5)

Version: phase-56. Owner (16 Dec 2026): "Now fill them with content, but in a beautiful, segmented, sectionalised way. More powerful and relevant content from the websites and internet, especially about facilities. Start with engineering." This **unfreezes engineering** for content. Photos stay removed (Phase 55): beauty comes from layout, icons, colour and numbers.

Pilot first (new risky dependency: reading official websites at scale): **IIT Bombay, IIT Delhi, NIT Trichy, BITS Pilani, VIT Vellore.** Rollout to the rest of engineering 1–100 comes in Phases 57–58, after the pilot passes.

## CTO decisions (binding)
- **Where facts come from (in trust order):**
  1. NIRF, Wikidata, our Rank / JoSAA data and official notices, as today.
  2. **The college's own official website.** At most 10 pages per college: the home page, its sitemap or menu links, and pages for facilities, hostel, library, sports, health centre, departments, clubs / fests, placements, incubator. Pages are found through the site's own links, plus at most 1 web search per college for "facilities". Robots.txt, 1 request / s, cache, and refusals are never bypassed.
  3. **Wikipedia** (CC BY-SA): facts only, attributed with the article URL.
  
  Never Reddit, Quora, aggregator sites (Shiksha, Careers360, Collegedunia), news comments or social media.
- **AI only extracts and never writes.** A cheap model (Gemini Flash class, Emergent Universal Key) reads a fetched page and fills a **fixed fact schema** (for example `library.books`, `hostels.count`, `sports.facilities[]`). Each value needs an **exact quote** from that page.
  - A verifier keeps a fact only if its quote is found in the page text (whitespace / case normalised) and every number in the value appears in the quote. Otherwise the fact is dropped.
  - Values are short (≤ 40 characters). The app shows them through **code templates written once**: no AI sentences anywhere.
  - Budget: ≤ $0.05 per college target, hard cap $0.50, logged in the cost ledger.
- **College claims are labelled.** Marketing-type numbers from the college's own site (highest package, "state-of-the-art", rankings other than NIRF) appear only as "As stated by the college", with the page link. Adjectives are never copied; only facts are.
- **The segmented design (engineering), no photos:**
  - **Hero:** the brand gradient, monogram, type chip (IIT / NIT / IIIT / Deemed / Private / State / Central University / INI), and 3 stat chips (NIRF Engineering 2025, JoSAA Open closing rank of its most-wanted branch, median package from NIRF).
  - **Sections, each split into segments (glass cards with icon, title, 2–4 fact chips and a small source line):**
    - At a glance: established, type, campus area, students, faculty, city.
    - Rankings: NIRF trend with years.
    - Admission & Cut-offs: JoSAA closing ranks by branch and category. Tapping a row opens Rank → JEE Cut off for that college, branch and category (same number).
    - Courses & Departments.
    - Placements: NIRF % placed and median, plus "As stated by the college" highest / average and top recruiters from its official placement page.
    - **Facilities (the star section):** 10 segments, Hostels · Mess & food · Library · Labs & centres · Sports · Health · Wi-Fi & IT · Transport · Banks / ATM / shops · Innovation (incubator, makerspace). A segment shows only when it has verified facts. A small "facilities grid" of icon tiles shows which ones the college's official site mentions.
    - Campus life: clubs, technical and cultural fests by their official names.
    - Research & innovation: NIRF research numbers, incubator, centres of excellence.
    - Fees: official only.
    - Updates: JoSAA, CSAB, JEE Main, JEE Advanced, WBJEE links.
    - Contact + Official website.
  - **In-place reading for engineering** too (like medical in Phase 50), with the optional "▶ Stories" mode. Every tab fits one screen, and long lists page horizontally, never scroll.
- **Medical stays as it is** in this phase. The same engine can later fill medical facilities.

## Functional requirements
- REQ-1219 [always] The engine shall read at most 10 pages per college from its official website, found through the site's own links and at most 1 web search, respecting robots.txt at 1 request / s.
- REQ-1220 [always] The extractor shall fill only the fixed fact schema, each fact with an exact quote and its page URL.
- REQ-1221 [unwanted] If a fact's quote is not found in its page text, or a number in its value is not in the quote, then the verifier shall drop that fact.
- REQ-1222 [always] The app shall show extracted facts only through code templates, with no model-written sentences.
- REQ-1223 [always] A number that is a college's own claim shall be labelled "As stated by the college" with its page link.
- REQ-1224 [always] An engineering college page shall show the gradient hero with a type chip and 3 sourced stat chips.
- REQ-1225 [always] Each engineering section shall be split into segments (icon, title, 2–4 fact chips, source line).
- REQ-1226 [always] The Facilities section shall show its 10 segment types, each only when it has verified facts, plus a facilities grid of the ones the official site mentions.
- REQ-1227 [state] While an engineering college is shown, tapping a section shall open it in place, and "▶ Stories" shall open story mode.
- REQ-1228 [event] When a JoSAA closing-rank row is tapped, the system shall open Rank → JEE Cut off with that college, branch and category preselected, showing the same number.
- REQ-1229 [always] The cost ledger shall record each college's extraction calls and $, with a hard stop at $0.50.
- REQ-1230 [always] Only the 5 pilot colleges shall get v2 content in this phase. Other engineering colleges and all medical colleges keep their current content.
- REQ-1231 [always] Home, Rapid Fire, Rank (JEE and NEET), Chapter Stories, Dream and Compare shall work as before.

## Quality requirements
```
Q-534  Tag: Trust.VerifiedFacts (breaks: trust)
       Scale: shown website facts without a verified exact quote
       Meter: verifier + a hand check of 30 random facts against their pages
       Must: 0
       Plan: 0
Q-535  Tag: Content.Facilities (owner: "especially facilities")
       Scale: facility segments with verified facts per pilot college (of 10)
       Meter: count
       Must: >= 6 median
       Plan: >= 8
Q-536  Tag: Content.Coverage
       Scale: published sections per pilot college (of 11)
       Meter: count
       Must: >= 9 median
       Plan: >= 10
Q-537  Tag: Looks.Segmented (owner: "beautiful, segmented")
       Scale: tabs without segment cards / icons, with raw labels, placeholders or adjectives copied from the college site
       Meter: checklist script + independent visual check of all 5 pilots
       Must: 0
       Plan: 0
Q-538  Tag: Cost.PerCollege
       Scale: AI $ per college (extraction)
       Meter: ledger
       Must: <= 0.50
       Plan: <= 0.05
Q-539  Tag: Trust.Connected
       Scale: JoSAA rows whose Rank link opens a different college / branch / number
       Meter: browser check on all 5 pilots
       Must: 0
       Plan: 0
Q-540  Tag: Trust.Fit
       Scale: failing tabs, in place + story
       Meter: qa.py, 4 variants
       Must: 0
       Plan: 0
Q-541  Tag: Speed.InPlace
       Scale: tap → in-place section shown, p95; cold open tap → hero
       Meter: production export, 4× CPU + Fast 3G
       Must: <= 150 ms; <= 1000 ms
       Plan: <= 100 ms; <= 600 ms
Q-542  Tag: Looks.OwnerScore (human)
       Scale: owner's score for the 5 pilots on his phone
       Meter: owner
       Must: >= 80 / 100
       Plan: >= 90 / 100
```
