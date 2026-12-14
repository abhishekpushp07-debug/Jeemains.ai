# Phase 39: Colleges 2.0 — Story colleges for JEE + NEET (owner, 14 Dec 2026)

Runs **before** Liquid Glass (Phase 38). Order: 37c → 39a → 39b → 39c → 39d → 38a → 38b → 38c.

## Owner direction (verbatim, condensed)
- Data comes in batches: 100 JEE → 100 NEET → 100 JEE → 100 NEET. Batch lists follow **national ranking**.
- "You write it" (the ChatGPT prompt): "Give your best and as detailed prompt… My sections only for suggestions and inspiration, you can change it for the better."
- "At least 3 to 4 pictures per section are required. At least 3 types of ranking are required. If there is some announcement, like exam date, exam form, or result, those links are required."
- Owner's sections: About, Courses available, Campus life, Hostel life (if applicable), Placement news, Opportunities (part of campus life; "Campus life should be very elegantly made"), Fees, Contact us.
- "We will build just 2-3 screens… build 12 sections, but all 12 sections are in stories and scrollable. The first 2-3 stories should only be for campus life… write some focus on pictures."
- "The best way… you do IIT Bombay. I will see, I will guide you, and then we will [write] the prompt… Do IIT Bombay yourself."
- NEET medical college version now, before Liquid Glass. CTO decides everything else. Small isolated pockets; very sensitive to what is built.

## CTO decisions
**Format:** `college.v2` JSON, one schema with an `stream` switch: `engineering` (JEE) or `medical` (NEET). 10 colleges per ChatGPT file; a batch = 10 files, uploaded in chat or as a ZIP. `college.v1` files still import (mapped into v2).

**12 stories per college** (first 3 = campus life, picture-led):
| # | Story | Engineering (JEE) | Medical (NEET) |
|---|---|---|---|
| 1 | Campus | campus tour: gate, main building, landmarks | same |
| 2 | Campus Life | clubs, fests, sports, culture | same |
| 3 | Hostel Life | hostels, rooms, mess, life (skipped if none) | same |
| 4 | About | established, type, location, why it's special | same + attached hospital |
| 5 | Rankings | ≥ 3 types: NIRF Engineering, NIRF Overall, QS World, THE, India Today, Outlook-ICARE (with year) | ≥ 3 types: NIRF Medical, NIRF Overall, India Today Medical, Outlook-ICARE, The Week (with year) |
| 6 | Courses | B.Tech/BS/dual branches + seats + duration | MBBS seats (total / AIQ / state), BDS, nursing, PG |
| 7 | Admission & Cut offs | JoSAA/JAC/etc., closing ranks (Rank data first) | MCC AIQ 15 % / state 85 % / deemed / AIIMS / JIPMER / ESIC, NEET closing ranks by quota + category |
| 8 | Fees & Scholarships | tuition, hostel, mess, one-time; waivers & scholarships | fees by quota (govt / management / NRI), hostel, **bond** (years + penalty), internship stipend |
| 9 | Placements & News | median, highest, % placed, recruiters + 3–5 sourced news items | Clinical exposure: hospital beds, daily OPD, specialities + sourced news |
| 10 | Opportunities | research, internships, exchange, startups/incubator, alumni | research, electives, exchange, rural postings, alumni |
| 11 | Updates | official links: exam dates, forms, results, admission notices (with date) | same (NTA NEET, MCC, state counselling, college notices) |
| 12 | Contact | address, phone, email, website, admissions office, map pin | same |

**Pictures (the owner's 3–4 per section):** picture-led stories (1, 2, 3, 4, 9, 10) need **3–4 real photos each**. Data stories (5, 6, 7, 8, 11, 12) get **1–2 backdrop photos** (may reuse campus photos) and beautiful vector info cards, because there's no honest photo of a fee table. Photos come **only from free licences** (Wikimedia Commons CC0 / PD / CC BY / CC BY-SA, or an explicitly free official licence). They are checked by the existing Commons pipeline, resized to light webp, stored in object storage (never hotlinked) and credited. If a section has fewer than 3 valid photos, it uses the existing drawings / representative fallbacks.

**Truth rules (golden rules):** every section has source links and a year/date; anything unsourced stays "coming soon"; "Not found" shows as "Not available"; no guessed numbers; news headlines are in our own words with a link; Updates only use official domains (gov.in, nic.in, ac.in, edu.in, nta.ac.in, mcc.nic.in, josaa.nic.in, the college's own domain).

**Screens (owner: 2–3 screens):** (1) Colleges home stays as it is, now following the exam (JEE → engineering, NEET → medical). (2) The College page becomes a cover: hero photo, quick facts, the 12 story rings (the 36b StoryRing) and the existing Dream / Compare / Cut off / Rank actions. (3) The **College Story viewer**, the Chapter Stories engine re-used: tap / hold / swipe, cube turn between stories, each card scrolls vertically, photo cards advance after 6 s, info cards after 60 s (hidden timer), a pause button. The old section reader route redirects into the matching story.

**Gold samples:** IIT Bombay (engineering) and AIIMS New Delhi (medical) are researched by us from official sources with licensed photos. The owner reviews them with screenshots, and the prompts are finalised after that review.

**Batch lists:** JEE batch 1 is the NIRF 2025 Engineering top 100. NEET batch 1 is the NIRF 2025 Medical top 50, then the remaining AIIMS / JIPMER, then the government colleges with the lowest MCC AIQ closing ranks, up to 100 (sources recorded). Names are written exactly as our app spells them.

## Pockets
- **39a: format + checker + importer** (backend only): `college.v2` for both streams, medical types and fields, the picture slots, Updates and news items, ZIP/folder intake, v1 → v2 mapping, versioning kept.
- **39b: screens**: the College cover + College Story viewer + NEET (medical) mode in Colleges home. Dream / Compare / Cut off / Rank keep working.
- **39c: gold samples**: IIT Bombay + AIIMS New Delhi, real and sourced, with licensed photos, imported through the normal pipeline. Screenshot sheet for the owner.
- **39d: prompts + batch lists + kit page**: final JEE and NEET ChatGPT prompts (with a full example), JEE batch 1 and NEET batch 1 lists, and a hidden `/kit` page with Copy / Download buttons for the owner's phone.
