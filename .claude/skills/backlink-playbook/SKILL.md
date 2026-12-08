---
name: "backlink-playbook"
description: "Use when earning links or brand mentions for a site: lost-link recovery, unlinked mentions, free tools, resource pages, listicles, competitor links, stats pages, reporter and podcast outreach, pitch drafting and link tracking."
---

# Backlink playbook

Use this to earn links and mentions with the tools this harness has: WebSearch, WebFetch, the cloud browser, code in the sandbox, and the user's own connectors. There is no Ahrefs or Semrush here unless the user connects one. When a step needs one, say so and use the free substitute listed.

## Ground rules
- Pick the tactics that fit. Nobody needs all 14.
- Start with links and pages the user already has. Only start outreach once there is a page worth linking to.
- Every pitch points to the page that matches the sentence it would sit in, never the homepage by default.
- Mentions count as well as links. Ahrefs reported, from a study of 75,000 brands, that web mentions track appearances in Google AI Overviews about three times more closely than backlinks do (about 0.66 vs 0.22). That is a correlation, not proof that one causes the other.
- Claude drafts and the user sends. Never send email, DMs or forms for the user unless they approve that exact message in chat. Never collect email addresses in bulk. Record the author's name and the page's contact or about URL instead.
- Never invent credentials, quotes, data or testimonials. Never trade content for a link. If someone asks for money or an affiliate deal, that is a paid placement: it needs rel="sponsored" and the user's decision.
- Before a pitch states a product fact (free, number of tests, a rank feature), check it on the live page. Drop any claim the page does not show.

## Tactics

1. **Recover lost links.** Find old URLs that still have links but now break. Free sources: the Search Console Links report, Bing Webmaster Tools backlinks, and links the user controls (app-store listing, social bios, PDFs, Telegram). Open each linking page to check the link is still there. Restore the page or redirect it to the closest equivalent, never to the homepage by default (Google can treat that as a soft 404). Click the old link afterwards. Count recovered links separately from new ones. If the host cannot send a 301, update the links at their source.
2. **Unlinked mentions.** Search `"brand" -site:domain` and open every result, because snippets don't show whether a link is there. Look for the name, quotes or charts used without a link. Send the editor the exact paragraph and the source URL, and ask for credit so readers can check the data. A mention without a link still helps AI search.
3. **Free tools.** Pick a task the audience repeats (a calculator, checker or converter). First find articles about that task, then build the simplest version that works. Keep it in the browser, with no paid API on every click. If it does call a paid API, set usage limits. Test good input, bad input and mobile. Give it a permanent HTTPS URL and explain on the page what it does. Then pitch authors the exact spot in their article where the tool helps.
4. **Resource pages.** Search `inurl:resources "topic"` and `"helpful tools" "topic"`. Pitch only pages on the topic, with the tool or stats page. Name the section of their list where it belongs and give one line on why their readers need it.
5. **Listicles.** Ask AI search tools and web search for the best tools in the category, and note which articles they cite. Target lists that keep reappearing, that name at least two competitors and that leave the user out. Pitch a short addition with proof. Paid placement goes under the rules above.
6. **Competitor links.** With a link tool, use Link Intersect (sites linking to several competitors but not to the user). Free substitute: search pages that name or link two or more competitors. Work out why each site linked (a tool, data, an expert quote) and pitch only when the user has something that does the same job. Skip sponsorships and partnerships.
7. **Broken link building.** Find competitor pages that return 404 or 410, check an archived copy (web.archive.org) to see what they did, find who still links to them, and offer an existing page of the user's that does the same job. Check first that the article hasn't already been fixed.
8. **Outdated guides ("moving man").** Find guides that still recommend a tool that has shut down. Confirm the shutdown from the company's own dated announcement. A company being acquired does not mean its tool is dead. Show the editor which instruction fails and offer a current replacement.
9. **Statistics page.** Answer a question writers need a number for, with the user's own data. Say what was counted, how the sample was chosen, and what the data cannot show. Keep the raw data and a CSV. Link every borrowed number to its source and update the page when the data changes.
10. **Reporter outreach.** Featured revived HARO in April 2025 and relaunched Connectively in June 2026; Qwoted is another option. In India, pitch education desks directly. Answer only requests the user is qualified for. Put the answer in the first sentence, then add one concrete example a reporter could quote. Check each service's rules on AI-written answers: HARO runs AI detection.
11. **Podcasts and YouTube interviews.** Find shows that interview guests and check their last few episodes. Pitch one specific story or result. Ask for the show-notes link to point at the tool or guide.
12. **Infographics.** Ask the author first, and use their exact headings and facts. Give it away with no link required.
13. **Article-to-video.** Offer a 60-second demo for one section of an article. Record only after they say yes. Show the product only where it fits, and say it is yours.
14. **Link exchanges.** Avoid them as a habit. Google treats heavy swapping and automated link networks as spam. Any one-off exchange must help the reader of that paragraph.

## How to pitch
- Write to a real person (the author or editor), not info@.
- Keep it under 100 words: what is missing or wrong, where on their page, what is being offered, and why their readers gain. Lead with the reader, and disclose that the user runs the site.
- Send one follow-up after about a week, then stop.
- Keep every pitch as a draft for the user to read. Check the word count in code.

## Research method in this harness
- Hand bulk target-finding to a cheap subagent: it opens every page before logging it, writes a CSV, and returns a short summary. Verify any count it reports before quoting it.
- Grade targets 1 to 5: recent page, on topic, names several competitors, real person to contact.
- Put targets, pitches, a link log and a weekly routine in a Sheet with status dropdowns.

## Keep 1 and 2 running
Weekly: search for new brand mentions, check every sitemap URL and key old URL for breakage, and draft fixes and requests for the user to review. Suggest Google Alerts for the brand name. If the user asks, set this up as a weekly scheduled task.

## Pass value to money pages
Links usually land on tools, stats pages and guides. From those pages, link to the pages that should rank, with clear descriptive anchor text.

## Tracking
Keep a log with: source page, destination, anchor text, date, link type (follow/nofollow/sponsored/mention), and tactic. Count recovered links apart from new ones. Count linking sites as well as total links, and track unlinked mentions too. Re-check that each link is still live every month. Never credit a ranking jump to one link without evidence.

## Where to start
Fix your own broken links and claim unlinked mentions first (tactics 1 and 2), and set up alerts. Then pick the tactic that matches a page you have actually looked at and something real you can offer.