---
name: "jeelive-seo-ops"
description: "Use for any SEO, Play Store ASO, exam-day page or growth work on jeelive.ai or its Android app: audits, new pages, keyword checks, weekly reviews, Emergent build prompts."
---

# jeelive.ai SEO operations

Master plan doc: https://claude.ai/artifact/VzwNV187Xvb5vzRkrZL8C4
Keyword map Sheet: https://claude.ai/artifact/7Jxf6JwgXDgujiTyGrgz8u
Play app id: com.emergent.jeelivemobile.kt2g15 (dev KKT 07 TECH PVT LTD). Site is built by the Emergent agent (React + FastAPI + MongoDB).

## Fixed facts (re-verify if older than 3 months)
- JEE Main 2027: Session 1 = 20, 21, 22, 23, 24, 28 Jan 2027 (NTA notice 24 Oct 2026); city slip 30 Dec 2026; admit card 13 Jan 2027. Session 2 = April 2027, exact dates NOT yet announced by NTA (some coaching sites say 2-7 Apr; do not state as fact).
- Site state (5 Dec 2026): seo2 built 13 public prerendered pages (src/seo/pages.json, scripts/prerender.js, build/sitemap.xml) in repo abhishekpushp07-debug/Jeemains.ai; read docs/seo/SEO_REPORT.md and PAGE_TEXT.md before new work. Real routes: /jee-main/free-mock-tests, /jee-main/pyq, /jee-main/chapter-wise/{physics|chemistry|mathematics}, /bitsat/free-mock-tests, /jee-main/2027, /series/all-india-jee, /rank, /about. Host (Emergent Cloudflare Worker over R2) cannot return HTTP 404. Next round = seo3.pdf packets S3-0 to S3-7.
- Live check method: WebFetch https://jeelive.ai/sitemap.xml (XML vs app shell tells if a publish is live); clone the repo with git (public) and read only text, never run its code.
- seo2 went live by 6 Dec 2026: sitemap.xml lists 14 URLs (the 13 pages + /contact). Next rounds for Emergent: seo3.pdf (S3-0 to S3-7: dates, 30 paper pages, chapter PYQ pages, weightage, exam-day pages, test pages, llms.txt) and seo4.pdf (L1-L4: citable weightage page, score calculator, press section, money-page links).
- The web All India series page shows score, analysis and solutions but no All India rank: never claim rank for the web series in pitches.
- Google retired FAQ rich results (7 May 2026), HowTo (2023) and practice-problem markup (Jan 2026). Use only Organization, WebSite, BreadcrumbList, LearningResource, MobileApplication.
- Play metadata policy: no "free", "best", "#1", "top", emojis or price words in title, icon, feature graphic or screenshots. Title max 30, short desc max 80, full desc max 4000.
- Head terms ("jee main mock test") are owned by Careers360, PW, Vedantu, SATHEE; win via long tail, exam-day speed, tools, Play Store and AI answers.

## Page rules (every new public page)
1. Title <= 60 chars, description <= 155, unique; canonical to itself; text present in raw HTML (check with curl / WebFetch).
2. Index rule: chapter PYQ page needs >= 8 questions, important-questions page >= 15; below that noindex,follow and out of the sitemap.
3. First 40 words answer the search with a number and a date. Counts come from the user's master 20-param sheet, never invented.
4. Never copy solutions from Shiksha, Careers360 or coaching sites.
5. Link up (hub), across (3-5 related chapters), and to action (timed test).

## Emergent packets
Start every prompt with: "Small, isolated change. Do not modify, rename or restyle any existing feature, route, database field or API. Add only what this packet asks. Keep the bundle light. When done, list every file you changed." Each packet has a CHECK that must pass before the next.

## Exam-day protocol (each shift, T = shift end)
T-48h skeleton page live -> T+1h difficulty poll of own students (publish n) -> T+2-3h memory-based questions labelled as such -> T+4-6h chapter analysis with 20-param scores vs 2026 averages -> T+24h Matched Admin counts (measured counts only, never a prediction %) -> swap to NTA official text when released. After each update: visible Updated-at, sitemap lastmod, IndexNow ping, GSC indexing request, post to Telegram/YouTube/Instagram.

## Link earning (use the backlink-playbook skill)
- Link Tracker Sheet: https://claude.ai/artifact/Md8Wtv5CdZtrnhHc9PbmUb (Targets, Pitches, Link log, Weekly routine).
- 6 Dec 2026 baseline: no website mentioned jeelive.ai; 23 targets found (21 listicles, 2 competitor-link pages), 7 pitches drafted (66-95 words). Strongest authors: Sarvgyan (Shivani) and Gaurav Tiwari.
- Own links first: the Play listing Website field pointed to /home (sign-in screen); it should be https://jeelive.ai/, and the privacy URL https://jeelive.ai/privacy.
- Linkable assets: chapter weightage page (S3-4 + L1), score calculator (L2), /rank predictor, the free All India series (9 Dec 2026 to 27 Jan 2027).
- iTechGuides' JEE Prep Apps directory is paid ($49/month): a sponsored link, owner's call.

## Weekly review (Mondays, 30 min)
Search Console: queries up/down, pages not indexed and why, soft 404s. Play Console: installs by source (UTM), reviews. Monthly: same 5 questions in ChatGPT, Perplexity, Gemini, Google AI Mode; log if jeelive.ai is named.

## Research method
- Demand: Google autocomplete (hl=en, gl=in) via the cloud browser at suggestqueries.google.com/complete/search?client=firefox; shell cannot reach Google. No volumes without a paid tool: say so.
- SERP checks: a cheap subagent logs results to CSV; compute counts in code; verify any subagent count before quoting it.
- Open-source skills worth reading (text only, never run their scripts): AgriciDaniel/claude-seo (seo-audit, seo-technical, seo-programmatic, seo-geo), coreyhaines31/marketingskills (programmatic-seo, schema, ai-seo, free-tools), appeeky/aso-skills (android-aso), addyosmani/web-quality-skills.

## Finish every job with
What changed, how it was checked (script, curl, screenshot), and each claim labelled measured / inferred / guessed. Targets are goals, not forecasts.