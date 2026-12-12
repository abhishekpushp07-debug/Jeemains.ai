# G10 in plain words: NeetLive on Google (for the owner)

## What is ready
- **Free question pages for every NEET UG previous year paper:** a page for each year and a page for each question, with the four options and the paper's current answer key.
  - Your own solution shows only while "Sirf mera hal" is On.
  - Questions with no key, dropped, bonus or broken, and any you hold back on "Roke gaye sawaal", never get a page.
- **NEET Guides:** articles you upload (.md, .txt or Word .docx, with pictures, tables and Hindi) or paste. Each becomes a page at neetlive.ai/guides/….
- **Search basics:**
  - Google's page list (sitemap.xml) holds only public NeetLive pages.
  - robots.txt keeps Super Admin and the app's internals out of search.
  - Every page has its own title, description and share preview.
  - The home page tells Google the site is "neetlive.ai — Crack NEET with Live Power".
  - Old JeeLive addresses (for example /exams/jee-main or /score-200) move visitors to the NEET page.
  - Bing (IndexNow) is told about new pages once an hour, from the live site only.
- **Everything is still Off:** the two switches ("PYQ pages" and "Google pages") wait for you, so nothing goes to Google until you decide.

## What you do (in this order)

### 1. Link the neetlive.ai domain to the app (Emergent + your domain registrar)
1. Open the app in Emergent, go to **Deploy → Domain**, and add `neetlive.ai` (and `www.neetlive.ai` if offered). Emergent shows the DNS records to use: usually one or two **A** records (an IP address) and sometimes a **CNAME** for www.
2. Sign in at the company where you bought neetlive.ai (the registrar) and open the domain's **DNS** settings.
3. Delete the registrar's parking records. Today neetlive.ai points to **3.33.130.190** and **15.197.148.33**; those are the registrar's "parked page" addresses, not the app.
4. Add exactly the records Emergent showed, and save.
5. Wait. DNS can take from a few minutes up to a day or two. Emergent then issues the secure certificate (https) by itself.
6. **Check:** https://neetlive.ai opens NeetLive with the padlock, and https://neetlive.ai/robots.txt shows "Sitemap: https://neetlive.ai/sitemap.xml".
7. **Then, in the secure Secrets screen:**
   - Set `FRONTEND_URL` to `https://neetlive.ai`, so sign-in and saves work on the domain.
   - Make sure `INDEXNOW_KEY` is set (it already is on the preview).
   - Redeploy once. That redeploy also writes the IndexNow key file, which must open at https://neetlive.ai/<key>.txt.

### 2. Verify the site in Google Search Console
1. Go to https://search.google.com/search-console and sign in with the Google account that should own the site.
2. Click **Add property**, choose **Domain** and type `neetlive.ai`.
3. Google shows a **TXT record** (it starts with `google-site-verification=`). Add it in your registrar's DNS, just like the A records above, and click **Verify**. It can take a few minutes. This way needs no change to the app; the app's own verification slot stays empty.
4. In Search Console, open **Sitemaps**, type `sitemap.xml` and press **Submit**.
5. Optionally, do the same in **Bing Webmaster Tools** (https://www.bing.com/webmasters): it can import the site from Search Console in one click.

### 3. Turn the pages on, when the content is ready
1. Publish the real NEET UG PYQ papers (one a year) with their official keys, in Master › NEET UG › PYQ and its Answer key tab.
2. In Super Admin › Master, open the **"Google pages: NEET UG PYQ"** card:
   - Read the ready count and "Roke gaye sawaal" (held questions and why).
   - Open the **10 sample pages** and check the key on each.
3. Turn **"PYQ pages"** On. The pages open but Google is still told "do not list" (noindex). Look at a few as a visitor.
4. Turn **"Google pages"** On, then redeploy once. The pages are now in sitemap.xml, so Google and Bing can find them.
5. Guides: upload or paste your articles in Super Admin › Guides. "Save karte hi publish karo" publishes at once; otherwise they stay drafts.

## Good to know
- **Preview never talks to Google or Bing.** IndexNow sends only from the live site, only with the key set, and only on neetlive.ai.
- **Old addresses on the hosting platform:** the static host cannot answer a true "301" or "404" itself. Old JEE addresses move visitors instantly with a redirect page Google treats as a move, and unknown addresses show NeetLive's "This page isn’t here" (noindex). A true HTTP 301 / 404 would need a platform setting.
- **TEST pages:** the TEST paper and TEST guides on the preview are never shown to Google (noindex, never in the sitemap) and never exist on production.

## The 10 sample pages (today: the TEST paper, until your real papers are in)
The card lists these 10 pages in rotation across Physics, Chemistry, Botany and Zoology. The Phase 90 check (`scripts/neetlive/p89_pyq_sample.py`) matched every key with the ledger and found no JEE word, phone or id.
1. /neet-ug/pyq/2025/q1 · Physics · key A
2. /neet-ug/pyq/2025/q46 · Chemistry · key B
3. /neet-ug/pyq/2025/q91 · Botany · key C
4. /neet-ug/pyq/2025/q136 · Zoology · key D
5. /neet-ug/pyq/2025/q2 · Physics · key B
6. /neet-ug/pyq/2025/q47 · Chemistry · key C
7. /neet-ug/pyq/2025/q92 · Botany · key D
8. /neet-ug/pyq/2025/q137 · Zoology · key A
9. /neet-ug/pyq/2025/q3 · Physics · key C
10. /neet-ug/pyq/2025/q48 · Chemistry · key D

Once your real papers are published, the card shows ten of their pages instead. Checking those is your step 3.2 above (pending, allowed).
