# Phase 51: Medical photos, official fees, updates, campus and hostel life

Version: phase-51. Medical only (engineering frozen). It covers the live medical colleges (1–25) and becomes the standard for medical 26–100 (Phases 52–54) through batch_workflow.md "Standing rules". This phase takes over the medical parts of the retired 48q ([48q requirement](../phase48q/requirement.md), CTO decisions there still apply to medical).

## Why (owner, 15 Dec 2026)
"Main buildings, the real academic section, hostel section, amenities, mess are not available in the pictures. Focus on that, only for medical." Earlier owner asks: fees (what students care about most), and Campus life / Hostel life / Updates for every college.

## CTO decisions (binding)
- **Photo slots for medical:** Main building · Academic block / college · Hospital · Hostel · Mess / canteen · Library · Sports / grounds · Auditorium / events hall. The vision check (Phase 48) assigns each kept photo to a slot (one label from that list, or "reject"). The Campus story shows the filled slots in that order, at most 1–2 per slot.
- **More free sources:**
  - Wikimedia Commons, the college's own Commons category (Wikidata P373) and P18, as today.
  - **Openverse** (openverse.org API): CC-licensed photos, mostly Flickr, filtered to `license_type=commercial`, searched by the college's name. Its licence and author are re-checked on the source page before use (Openverse does not verify them), and every photo is credited. Use a registered Openverse client if possible (10,000 requests a day); otherwise stay within the anonymous 200 a day, cached.
  - Same rules as always: own campus only, the vision check, outage-safe, never hot-linked, stored in object storage.
- **Never another college's real photo, never a scraped copyrighted photo** from college websites, Google Maps, Instagram and the like.
- **Representative images (from 48q) fill the empty Hostel / Mess / Campus-life slots only.** A one-time set of about 6 medical images (hostel room, hostel corridor, mess, late-night study, hospital corridor, white-coat ceremony), in two flavours: government and private / deemed. Each carries a visible "Representative image" badge. Never in the Campus story, never mixed so that it looks like the college's own. Teen-safe, no gore, no text or logos, no real identifiable people.
- **Fees (official only):** search to find, official to quote.
  - Sources: MCC "College Information" fee entries (fees the colleges submit to MCC) from MCC's official CDN; the college's own fee notice or prospectus; and state counselling brochures for government colleges (one document covers many).
  - At most 1 search + 2 official reads per college.
  - Shown: tuition per year, hostel + mess, one-time fees, the academic year and the source URL.
  - Not found → the Fees section stays hidden (as in Phase 50), and the official site is on Contact.
  - Never Reddit, Quora or aggregator sites.
- **Updates:** the official NEET / MCC feed, plus the state counselling site when an official one is known, with checked dates.
- **Hostel life:**
  - The college's own facts first (hostel count or capacity when its official site, NIRF or MCC information states it).
  - Then the fixed cards written once: "Hostel: questions to ask" and "What to pack".
  - Then representative images where no own photo exists.
- **Campus life:** fests and clubs from Wikidata, plus own photos, then representative images with the badge.
- **Held medical colleges, retried once with official sources:**
  - CMC Vellore, SGPGI, Sree Chitra, IPGMER: their type (NMC list, own home page line, INI Act).
  - PGIMER, KMC, KIIT: they re-qualify if the new fees, updates and photo slots take them to ≥ 6 sections with real facts.
- **Phase 50 fixes:**
  - The no-photo hero monogram and its type caption overlap the eyebrow and the name at 340×720 (KGMU, DY Patil). Fix the layout.
  - The name shows "King George`s" with a backtick. Normalise typographic apostrophes in names.
- **Speed re-measure:** the Phase 49 budgets measured in ONE environment, with the Phase 50 colleges path and this phase. Report all numbers side by side.

## Functional requirements
- REQ-1177 [always] The vision check shall assign every kept medical photo to one slot: main building, academic, hospital, hostel, mess, library, sports or auditorium.
- REQ-1178 [always] A medical college's Campus story shall show its filled photo slots in slot order.
- REQ-1179 [always] The picker shall also search Openverse for commercial-use CC photos, and re-check each one's licence and author on its source page before use.
- REQ-1180 [unwanted] If a photo's licence cannot be confirmed on its source page, then the picker shall not use it.
- REQ-1181 [state] While a medical college has no own photo for Hostel, Mess or Campus life, that section shall show representative images with a visible "Representative image" badge.
- REQ-1182 [unwanted] If a story is the college's Campus story, then the system shall show no representative image in it.
- REQ-1183 [always] A medical college's Fees tab shall quote only an official document, showing tuition per year, hostel + mess and one-time fees when stated, with the academic year and source URL.
- REQ-1184 [always] Every live medical college shall have an Updates section from the official NEET / MCC feed, plus the state counselling site when known.
- REQ-1185 [always] Every live medical college shall have a Hostel life section with the college's own facts first, then the fixed cards "Hostel: questions to ask" and "What to pack".
- REQ-1186 [always] The no-photo hero shall keep the monogram, type caption, eyebrow and name apart at 340×720 and 390×844.
- REQ-1187 [always] College names shall show typographic apostrophes, never backticks.
- REQ-1188 [always] Engineering colleges and screens shall stay unchanged.

## Quality requirements
```
Q-495  Tag: Looks.PhotoSlots (owner: main building, academic, hostel, mess, amenities)
       Scale: live medical colleges with an own photo in at least 3 slots, one of them Main building or Academic
       Meter: slot report over the live medical colleges
       Must: >= 50 %
       Plan: >= 75 % (estimate)
Q-496  Tag: Looks.Photos
       Scale: live photos not of the college's own campus, wrong slot, unlicensed, or breaking any photo rule
       Meter: independent visual check on 6 colleges, all slots
       Must: 0
       Plan: 0
Q-497  Tag: Content.Fees
       Scale: live medical colleges with an official tuition amount + year
       Meter: count
       Must: >= 60 %
       Plan: >= 85 %
Q-498  Tag: Trust.FeeSource
       Scale: fee amounts not found verbatim in their official document, or from a non-official site
       Meter: fee verifier + domain check
       Must: 0
       Plan: 0
Q-499  Tag: Content.Coverage
       Scale: published sections per live medical college
       Meter: count
       Must: >= 10 median
       Plan: 11–12
Q-500  Tag: Trust.Representative
       Scale: representative images without the badge, inside a Campus story, or another college's real photo used
       Meter: script + visual check
       Must: 0
       Plan: 0
Q-501  Tag: Cost.PerCollege
       Scale: AI $ per college (vision + share of the one-time image set) + search
       Meter: ledger
       Must: <= 0.50
       Plan: <= 0.05
Q-502  Tag: Speed.Budgets
       Scale: cold open / cached open / first photo cold / in-place p95, ms, in ONE environment
       Meter: production export, 4× CPU + Fast 3G
       Must: <= 1000 / 300 / 1200 / 150
       Plan: <= 800 / 200 / 900 / 100
```
