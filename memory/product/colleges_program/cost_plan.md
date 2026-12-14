# College content at low cost: deep plan (14 Dec 2026)

## ▶ OWNER DECISIONS (14 Dec 2026). These override sections 3–9 below wherever they differ
Owner answers, verbatim:
- Free facts: "Yess give your world best effort and find free relatabale content"
- Website crawl: "No. Just the famous bits. We need to provide a link to their website and some informations so that app looks beautiful"
- AI writing: "No AI needed" / "No AI writing at all"
- Truth-check machinery: "No check just content and beautiful"
- Background running: "Yes"
- Owner screenshot sheets: "Smjha nahi", so they are dropped. The owner just opens the app.
- Budget cap: "$0.50 per college"
- "Use AI only when deep logic and research doesnt work."

**The final approach, the FREE-FACTS ENGINE (no AI writing):**
- All content comes from free structured / official sources, turned into tabs by **code templates**. No model writes text.
  - NIRF, multi-year and every category, plus the data sheets: seats, median salary, % placed, PhD, research projects and amount, patents.
  - Wikidata: established, type, founder, motto, campus area, students, location, coordinates, website, **famous alumni** (by fame), fests and clubs where they are Wikidata items, and the one-line description.
  - Our Rank data: branches, seats and closing ranks.
  - MCC: seat matrix, closing ranks, and the official fee lists for central and deemed colleges.
  - Group-level official fee notices, e.g. IIT and NIT tuition from MoE / JoSAA documents.
  - Commons: photos auto-picked by code, with captions from the file titles and descriptions, and credited.
  - The shared official exam Updates feed.
- **"Just the famous bits" + links:** every section gets an "Official website" link, and each tab shows the few well-known facts. There is no 30-page crawl; at most the home page is used, for links.
- **AI only as a last resort**, when code and research can't resolve something essential, for example an ambiguous match or an odd table. It is never used to write prose. Claude Haiku via the Universal Key, **hard cap $0.50 per college**, logged in the cost ledger.
- **Checks:** the AI truth-check is dropped. The existing free code checks stay: format, one-screen fit, photo licence and official links. They cost nothing and keep the app from looking broken or using photos it isn't allowed to.
- **No owner QA sheets and no screenshots for agents.** Fit and contrast results are read as numbers only.
- Batches of 25 run in the background on the server; agents read only the short numeric report.
- Missing facts show "Not available" and the section's official-website link. A section with nothing real is hidden.

Owner: "First make a deep plan to make these content generation inexpensive. Don't rush."

## 1. Where the money goes today (if a builder agent writes every college)
Every token the agents read or write is billed: the orchestrator, the builder and the tester. For one college done by hand by the builder agent, the cost comes from:
- **Reading web pages into the agent's context.** Search results, official pages and PDFs are large blocks of text, and they are re-read on every later step because the context keeps growing.
- **Screenshots.** Each image an agent looks at costs a lot of tokens. QA sheets of 16–70 tabs × 4 views are the most expensive thing an agent can look at.
- **Long sessions.** Once the context passes ~200K tokens, the price rate goes up. 25 colleges in one session would sit at that rate.
- **Back-and-forth.** Fix → re-check → fix loops, and test-agent runs.

Rough rule: an agent-written college could cost **20–50× more** than the same college made by a script with a small model (estimate, to be measured in the pilot).

## 2. Principle: agents build the machine once; the machine makes the colleges
Agents (builder, tester, orchestrator) are expensive per token and are used for **code only**. The content is made by a **server-side pipeline**: plain code for facts that are free to get, and a **small, cheap model only for the writing**. The pipeline runs in the background on our server for hours without any agent watching. Agents only read a short numeric report at the end of each batch.

## 3. The content engine: four tiers, cheapest first
**Tier 0: free, pure code (no model at all).** It fills most of the numbers.
| Facts | Source (official / open, cited) |
|---|---|
| NIRF rank (2023–2025, each category: Engineering / Medical / Overall / Research) | nirfindia.org |
| Seats (sanctioned intake), median salary, students placed ÷ graduated = % placed, PhD | NIRF data sheet of that college |
| Established, type, city/state, coordinates, official website | Wikidata (CC0) |
| Closing ranks | our own Rank data (JoSAA / Adv / COMEDK / WBJEE / BITSAT); MCC PDFs for medical |
| Photos | Wikimedia Commons (free licences only, auto-filtered and ranked) |
| Phone, email, address | the college's own contact page (pattern match) + Wikidata |
| Exam updates | the shared official feed (JoSAA, NTA, MCC) |

This covers Rankings, quick facts, Admission, Placements numbers, Contact, Updates and most photos: **about half of all tabs, at zero model cost.**

**Tier 1: polite crawl of the college's own website (code).** It reads at most ~30 pages: sitemap and links whose words match fee / hostel / placement / club / fest / sports / scholarship / admission / research. It also reads fee PDFs. The text is cut down to short keyword windows (~20–50K tokens per college instead of whole pages). It follows robots.txt, uses an honest User-Agent and caches everything.

**Tier 2: one small model writes the remaining tabs, grounded.**
- **Model: Claude Haiku 5.5 through the Emergent Universal Key.** It is the cheapest strong writer the Universal Key supports. (Gemini text isn't available on the Universal Key.)
- **Writes:** About ("why special"), Campus Life, Hostel Life, Opportunities, the Courses list, the Fees rows from the fee PDF, Scholarships and photo captions. It fills the v3 tab JSON directly.
- **Iron rule:** it may only use the text we give it. Every fact must come with a **short exact quote** from that text and the source id.
- **One fixed instruction plus the IIT Bombay pilot as the example.** The fixed part is cached by the model provider, so it is cheap to repeat.
- **Hard cap per college** on tokens in and out. The run stops that college if the cap is hit.

**Tier 3: the verifier, code plus Jev (yes/no, cheaper than a model).**
- **Code check:** every quote must really appear in the cached page text, and every number in a tab must appear inside its quote. Anything that fails is dropped, and that field becomes "Not available". This makes a made-up number **mechanically impossible to publish**.
- **Jev yes/no:** "Does this quote support this sentence?" and "Is this teen-safe?"
- **Existing checks:** the v3 checker, the fit guard, the link checker, licence checks and banned AI-style phrases.

**Tier 4: rescue, rarely.** Only if a college ends with fewer than 8 publishable sections does a builder agent get a tightly scoped "rescue" pocket. We track how many colleges need this; the goal is under 5 %.

## 4. Running a batch (25 colleges = 25 pockets)
1. One command starts the batch in the background on the server: `engine run engineering_top200 1-25`.
2. Each college goes fetch → Tier 0 → crawl → Haiku → verifier → checker → import to preview → QA sheet (made as files for the owner, **never shown to an agent**).
3. A batch report in numbers only: per college, sections live, tabs filled, facts dropped by the verifier, photos, tokens used, ₹/$ cost, time.
4. The builder reads the report (a few KB) and fixes only what is flagged.
5. The tester re-runs its saved checks by name on 5 random colleges (cheap, scripted).
6. The owner skims the QA sheets on his phone and sends a screenshot if anything looks wrong.

## 5. Every rupee counted
- **Cost ledger:** tokens and cost per college and per batch, written by the engine. After the pilot, "cost of 1 college" becomes a measured number, not a guess.
- **Budget caps:** per college and per batch. The engine pauses instead of overspending.
- **Caches everywhere:** web pages are fetched once, and model answers are cached by input. Re-running a batch after a fix costs almost nothing. Only failed sections are re-done, never whole colleges.
- **Small sessions:** each builder session handles one sub-phase with a handoff file, so it never reaches the expensive long-context rate.
- **Cheaper orchestration:** I read only report summaries, never images, and send short briefs.

## 6. Estimated cost (to be confirmed by the pilot ledger)
| Item | Estimate |
|---|---|
| Model + verifier per college | ~$0.10–0.40 (Haiku, ~20–50K tokens in, ~10–20K out, plus Jev checks) |
| 400 colleges, model cost | ~$40–160 from the Universal Key balance |
| Agent work per 25-college batch (start, read report, small fixes, 5-college test) | a small fraction of one hand-made college |
| One-time cost to build the engine | about one normal phase of builder work |
These are estimates, not promises; the pilot measures the real figure.

## 7. Quality stays at golden-rule level
- **Truth:** a quote must be present and the number must match it, or the fact is not published. Sources and years appear on every tab.
- **Honesty online:** robots.txt, an honest User-Agent, 1 request/s per host. A refused site is marked refused, not worked around.
- **Copyright:** our own short wording; quotes are stored only for checking, never shown. Photos are free-licence only and credited.
- **Teen-safe:** banned-phrase lists, Jev yes/no and filtered photos.
- **Gaps are honest:** small colleges with thin websites will show more "Not available". That is correct, not a failure.

## 8. Order of work (fits the 20 × 25 plan)
1. Finish Phase 42c: QA sheet, exam updates feed, regression. The pocket runner becomes the engine's front door.
2. **Phase 43 becomes "Content engine + pilot + speed gate":**
   - the engine (crawl, Haiku writer, verifier, ledger, caps);
   - then a **5-college pilot**: IIT Bombay, NIT Trichy, a private top-50 (VIT), AIIMS New Delhi, a state government medical college. It measures cost per college, coverage, verifier drop rate and time;
   - the owner reviews the pilot sheets, then we tune the instruction once;
   - the speed gate and the production data path as planned.
3. **Overlap to save time:** while batches run on the server, the builder does Liquid Glass (38a–c), since the two don't touch each other.
4. Phases 44–59: 16 batches of 25. The schedule stays 100 engineering → 100 medical → 100 engineering → 100 medical.

## 9. Owner decisions needed (the only two)
1. **Use the Universal Key, with Claude Haiku 5.5, for the grounded college writing.** This changes the earlier rule "no Universal Key for bulk content". It is the cheapest truthful path. Alternatives: agents write the prose (much costlier), or facts-only tabs with no written campus-life text (cheapest, but plainer).
2. **Budget cap per college** (the engine pauses above it).
