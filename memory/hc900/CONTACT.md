# Contact page (2026-12-06, preview; the owner publishes)

Owner (6 Dec): "Contact Us kyon nahi daale ho? ... ek badhiya sa card." Name Abhishek Pushp (owner, jeelive.ai), company KKT 07 Tech
Private Limited, email witcircle07@gmail.com; first also a phone number, then "Mobile number hta do": NO phone anywhere (page, HTML for
search engines, structured data). Choices: a separate Contact page + footer link; (phone) call + email only, later phone removed.

## Built
- src/seo/pages.json: /contact (component "contact", title "Contact JEELIVE.AI | Email Us", `contact` {person, role, company, email},
  sections for the crawler text). From it: the prerendered contact.html + contact/index.html (plain text, canonical, og), sitemap, the
  index.html guard's known list, RouteHead (indexable).
- scripts/prerender.js structured(): only when a page has `contact`: ContactPage + Organization (legalName, email, ContactPoint email).
- features/Contact.js (lazy, 1.9 KB gzip) + features/contact.css (ct-* only): crumbs, CONTACT US, h1, card: AP initials, name, role,
  company, Email (mailto:) with Copy (toast); the email wraps only before its @ (<wbr/>), 15 px under 400 px.
- App.js: route /contact. components/Shared.js Footer: "Contact us" (footer-contact) before Privacy. components/AccountMenu.js:
  "Contact us" (nav-contact) before Privacy (phones with the bottom tabs hide the footer: body.has-tabs .simple-footer, unchanged).
- components/AppFirst.js ALWAYS: + contact (Android with the switch On keeps /contact; it is not sent to Home).
- Android phone, signed out, switch On (glimpse): footer hidden behind the tabs as before, so the link is not visible there (same as
  Privacy); /contact itself opens. Changing that = a separate pocket, owner decides.

## Proof
- tests/ui_contact.py 385/385 (via tests/runners/signin_ui.sh ui_contact; 9 devices + Android / iPhone switch On + signed in + copy +
  dark): card text, mailto, copy, no phone text / tel: link, title / canonical / indexable, no sideways scroll, email never broken
  inside a word. Production-build copy: 14 pages, contact.html title + ContactPoint email, phone in build: 0 files; main JS +64 B gzip.
- Gotcha: the preview's dev build wraps text in its own <span x-file-name ...>: walk text checks must walk all text nodes.
- Mistake (no harm): `node -e "require('./scripts/prerender.js')"` RUNS prerender's main(); it stopped at the missing
  /app/frontend/build/index.html and wrote nothing. Only build in the /root/p2/rffe copy.
