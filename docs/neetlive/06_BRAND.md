# 06. NeetLive brand: logo, colours, and how they replace JeeLive's red

**The owner's brief:**
- Baby pink and royal blue are the two main colours.
- Orange and royal red are used where needed.
- The logo is the one the owner sent (the orange-red hexagon with the rising pulse, "Neetlive.ai").

**The look itself stays JeeLive's:** same layouts, same spacing, same type, same shapes, same motion. Only the colours and the logo change. The Super Admin must not look a bit less than JeeLive's (owner's words).

![NeetLive colour board](brand/colour_board.png)

---

> **Owner change, 9 Dec 2026 (Phase 16.1, memory/product/phase16/addendum_16_1.md): baby pink is replaced by the lightest faded teal with a glass look.** Teal 25 #F4FBFA · Teal 50 #E9F7F5 · Teal 100 #D3EFEB · Teal 200 #A9E0D9 · Teal 300 #7FCDC4 · Teal Ink 700 #0D6B66 (the only teal for text on light grounds). Wherever this guide says Baby Pink 50 / 100 / 200 or Pink Ink 700 (warmth, grouping, soft grounds, decoration on dark, dark-mode brand text), read the teal step instead; token names do not change. Zoology stays #A3164F. Glass only on the header, the bottom bar, featured cards, dialogs / sheets and toasts, with a solid fallback.

## 1. The logo

The owner sent three pictures on 9 Dec 2026. They are public at:
- Full logo (square, mark above the name): https://customer-assets-lxgj4vgw.emergentagent.net/job_jee-mock-tests-9--2smdd7gg/artifacts/ac780f4d57ba044c_IMG-20261209-WA9678.webp
- Wide logo (mark beside the name): https://customer-assets-lxgj4vgw.emergentagent.net/job_jee-mock-tests-9--2smdd7gg/artifacts/0c92aa6a553b8365_IMG-20261209-WA6496.webp
- App icon (mark on a rounded navy square): https://customer-assets-lxgj4vgw.emergentagent.net/job_jee-mock-tests-9--2smdd7gg/artifacts/78651c6233c53d88_IMG-20261209-WA3566.jpg

All three are drawn on navy `#0B122B`. The mark runs from orange `#FA8616` (top) to `#F04E12` (bottom); the pulse is royal red `#85070B`; the name is orange `#FA771E`.

### Files made from them (`brand/`, by `tools/make_brand.py`)

| File | Use |
|---|---|
| `logo_wide_transparent.png` | Header on light pages (white or baby pink). The navy ground is removed |
| `logo_wide_on_navy.png` | Header on dark pages, dark hero bands |
| `logo_full_on_navy.png` | Splash, about page, print |
| `mark_transparent.png` | The mark alone: loaders, empty states, small badges |
| `app_icon_rounded.png` | Store listing, "Add to home screen" pictures |
| `favicon.ico`, `icon_16.png`, `icon_32.png`, `icon_48.png` | Browser tab |
| `icon_180.png` | Apple touch icon |
| `icon_192.png`, `icon_512.png`, `icon_maskable_512.png` | A web app manifest, if NeetLive adds one (JeeLive has none today) |
| `social_card_1200x630.png` | Open Graph and WhatsApp share picture for public pages |

**Where JeeLive keeps its own brand files** (replace each, keep the idea): `frontend/public/brand/` holds `jeelive-crimson-icon.png` (favicon and apple-touch icon in `public/index.html`), `jeelive-logo.webp`, `jeelive-vector.svg` and `jeelive-vector-light.svg` (header), `og-jeelive-1200x630.png` (share picture), `google-play-badge.png`, `rapid-fire.png` / `.webp`. The `<title>` in `public/index.html` is "JEELIVE.AI — 100% Free Exam Practice"; the SEO pages set their own titles in `frontend/src/seo/`. Search the code for each file name before renaming it.

![The transparent logo on white and on baby pink](brand/logo_wide_transparent.png)

### Logo rules
- **Never recolour the mark or the name.** They stay orange and royal red on every ground. They are the brand; the pink and blue are the room around them.
- **Clear space:** at least the height of the "N" on every side.
- **Smallest size:** wide logo 120 px wide; mark 24 px. Below that use the favicon.
- **On a baby pink or white header** use `logo_wide_transparent.png`. **On navy** use the navy versions.
- **Never put the logo on royal blue.** Orange on blue vibrates and reads poorly. Put a navy or white band behind it.
- JeeLive's header shows a strapline under the name ("SCORE 200+ WITH AI"). NeetLive's strapline: **OWNER DECIDES**. Until then, none.
- **OWNER DECIDES:** a vector (SVG) logo from the designer. The PNGs here are cut from the pictures sent and have a faint dark edge when greatly enlarged. Replace them when the SVG arrives; the file names stay.

---

## 2. The palette

Contrast is the WCAG ratio. 4.5 : 1 is the minimum for body text, 3 : 1 for large text and icons.

| Name | Hex | Role | Text rule |
|---|---|---|---|
| **Royal Blue 600** | `#2350D9` | Primary buttons, active tab, selected state, focus ring, links | White on it 6.5 : 1. Fine as text on white |
| Royal Blue 700 | `#1C3FB7` | Hover, link text, heading accents | 8.6 : 1 on white; 5.4 : 1 on Baby Pink 100 |
| Royal Blue 800 | `#16318C` | Pressed, dark accents | 11.3 : 1 on white |
| **Baby Pink 200** | `#F8C8DC` | Brand bands, badges, selected chips, the "soft" button | Never text. Navy or ink on it (12.1 : 1) |
| Baby Pink 100 | `#FCE4EE` | Soft cards, brand-soft surfaces, highlighted rows | Ink 14.8 : 1, muted 4.9 : 1 on it |
| Baby Pink 50 | `#FFF4F8` | Page tint behind cards (where JeeLive uses its grey alt surface) | Muted text 5.5 : 1 on it |
| Pink Ink 700 | `#A3164F` | The only pink that may be text (labels, eyebrows) | 7.5 : 1 on white |
| **Orange 500** (logo) | `#FA771E` | LIVE NOW, streak flame, highlights, the "today" marker | **Dark text only** (navy 6.8 : 1). White on orange fails (2.7 : 1) |
| Orange 700 | `#C2410C` | Orange text, warnings | 5.2 : 1 on white |
| **Royal Red 900** (logo) | `#85070B` | Wrong answers, danger, destructive confirmations | White on it 10.3 : 1 |
| Royal Red 600 | `#B0121B` | Danger buttons, "Delete" | White on it 7.1 : 1 |
| Navy (logo ground) | `#0B122B` | Dark mode ground, featured dark cards, hero bands | White 18.5 : 1, pink 12.6 : 1, orange 6.8 : 1 on it |
| Success | `#0E7C45` | Correct answers (kept from JeeLive: students read green as right) | 5.3 : 1 on white |
| Ink | `#111827` | Body text | 17.7 : 1 on white |
| Muted | `#5B6478` | Secondary text | 5.9 : 1 on white |

### What each colour means (so the screens stay readable)
- **Royal blue = do something.** Every primary action, every active tab, every link, the focus ring.
- **Baby pink = warmth and grouping.** Surfaces, bands, chips, selected-but-not-acting. Pink is never text, except Pink Ink 700.
- **Orange = now.** Live, today, streak, a fresh number. Sparingly: one orange thing per screen area.
- **Royal red = wrong or dangerous.** Wrong answers, failed checks, destructive buttons. Never decoration.
- **Green = right.** Correct answers and "Ho gaya" states, as in JeeLive.
- **Navy = the stage.** Dark mode and JeeLive's featured dark cards (the series hero, the score card).

JeeLive's red today plays three roles at once (brand, action and danger). In NeetLive they split: **brand and action become royal blue, danger stays royal red.** This is the most important colour decision. It means every JeeLive red must be looked at once and given one of the two meanings (§5).

---

## 3. The tokens: exact replacements

### `frontend/src/app-theme.css`, light (`:root.light` / `:root`)

| Token | JeeLive | NeetLive |
|---|---|---|
| `--primary` (HSL) | `355 87% 45%` | `225 72% 49%` (Royal Blue 600) |
| `--ring` | `355 87% 45%` | `225 72% 49%` |
| `--accent` | `352 70% 97%` | `335 80% 94%` (Baby Pink 100) |
| `--destructive` | `352 85% 42%` | `357 81% 38%` (Royal Red 600) |
| `--blue` (the brand colour, despite its name) | `#D90F23` | `#2350D9` |
| `--brand-text` | `#8A1538` | `#1C3FB7` |
| `--brand-hover` | `#BD0C1E` | `#1C3FB7` |
| `--brand-active` | `#9C0A19` | `#16318C` |
| `--brand-soft` | `#FCEFF1` | `#FCE4EE` (Baby Pink 100) |
| `--brand-line` | `#F1CDD4` | `#F3C4D8` |
| `--focus-ring` | `#D90F23` | `#2350D9` |
| `--on-brand` | `#FFFFFF` | `#FFFFFF` |
| `--hero-dark` | `#120709` | `#0B122B` (Navy) |
| `--surface-alt` | `#F5F5F7` | `#FFF4F8` (Baby Pink 50) |
| `--line` | `#E6E6EB` | `#EEE4EA` (a pink-grey line) |
| `--ink`, `--text` | `#0B0B0F` | `#111827` |
| `--text-muted` | `#5E5E69` | `#5B6478` |
| `--danger` | `#C2102C` | `#B0121B` |
| `--danger-soft` | `#FFF0F2` | `#FFF0F1` |
| `--danger-line` | `#F4C5CE` | `#F2C4C7` |
| `--warning` | `#9A5A06` | `#C2410C` (Orange 700) |
| `--warning-soft` | `#FFF5E3` | `#FFF1E8` |
| `--success*` | green | unchanged |
| `--review*` | violet `#6B2BC9` ("marked for review" in the player) | **keep violet**. It is a state students know from NTA's own screen |
| `--ui-blue`, `--ui-red`, `--ui-cyan`, `--ui-green`, `--ui-amber` | all `#D90F23` today | `--ui-blue #2350D9`, `--ui-red #B0121B`, `--ui-cyan #2350D9`, `--ui-green #0E7C45`, `--ui-amber #FA771E` |
| `--learn-maroon`, `--learn-blue` | `#8A1538` | `#1C3FB7` |
| `--shadow-tint` | warm black | `rgb(11 18 43 / .06)` (navy) |

### `frontend/src/index.css` (the shadcn base)

| Token | JeeLive | NeetLive |
|---|---|---|
| `--primary` | `338 100% 18%` (maroon) | `226 73% 32%` (Royal Blue 800) |
| `--ring` | `345 65% 33%` | `225 72% 49%` |
| `--accent` | `340 25% 95%` | `335 80% 94%` |
| `--secondary` | `204 100% 97%` | `338 100% 98%` (Baby Pink 50) |
| `--destructive` | `354 68% 42%` | `357 81% 38%` |
| Fonts | Figtree, Roboto Mono | **unchanged** (same look) |
| Radius, spacing, type scale, z-index, motion | as is | **unchanged** |

### Dark mode (`html.dark` / `:root.dark`)

| Role | NeetLive dark | Contrast |
|---|---|---|
| Page ground | Navy `#0B122B` (`227 59% 11%`) | |
| Card | `#121A38` (`227 51% 15%`) | |
| Raised card, hover | `#1A2550` | |
| Body text | `#E8EAF2` | 15.4 : 1 on navy |
| Muted text | `#A9B1C9` | 8.6 : 1 on navy, 8.0 : 1 on card |
| Brand text, active tab text | Baby Pink 200 `#F8C8DC` | 12.6 : 1 |
| Links | `#9DB4FF` (light royal blue) | 9.2 : 1 |
| Primary button | Royal Blue 600 with white text (the button carries its own contrast) | 6.5 : 1 inside |
| Wrong / danger text | `#FF7A85` | 7.4 : 1 |
| Correct | `#34D399` | 9.6 : 1 |
| Orange (live, streak) | `#FA771E` as text or fill with navy text | 6.3 : 1 on card |

JeeLive's dark primary button is a red gradient (`.dark .btn-primary`, `linear-gradient(180deg,#E5162A,#CC0D20)`). NeetLive: `linear-gradient(180deg,#2F5FE6,#1F48C9)`, border `#1F48C9`, the same inset light and a navy-blue glow `0 10px 22px -12px rgb(35 80 217 / .55)`.

### Featured dark cards (`.feature-dark`, the series hero, the score card)
JeeLive draws them dark red-black with a red glow (see the student pictures in 04). NeetLive:
- ground Navy `#0B122B`,
- a royal blue glow from the top right (`radial-gradient` at `rgb(35 80 217 / .45)`),
- a baby pink glow from the bottom left (`rgb(248 200 220 / .22)`),
- orange only for the one "live" or "today" mark.

### Exam colour
`master.css`: `.exam-color-jee-main{--exam-colour:#2F5BD3}` and the BITSAT and COMEDK ones. NeetLive: `.exam-color-neet-ug{--exam-colour:#2350D9}`. Remove the BITSAT and COMEDK classes from use (they never render once those exams are not seeded).

---

## 4. Applying it to the JeeLive screens

What changes on the screens in 03 and 04:
- **Header:** NeetLive logo; nav pill and its active item in royal blue (JeeLive: black active pill). The QUIZ / Rapid Fire button: orange ring instead of blue.
- **Super Admin:** the tab row's active tab in royal blue; "Lagao", "Save", "Upload PDF" in royal blue; "Delete all" and "Delete for good" in royal red; state chips: Live green, Draft grey, Scheduled royal blue, Off muted, Library pink.
- **Toggles:** On = royal blue (JeeLive: red). Off = grey, unchanged.
- **Student Home and series:** the series hero becomes the navy featured card; "Start" in royal blue; the streak, "LIVE NOW" and the "today" day in orange.
- **Player:** answered = green, not answered = royal red, marked for review = violet, the current question = royal blue ring. These are NTA-like colours students know; keep their meaning.
- **Result:** score card navy; Correct green, Incorrect royal red, Skipped orange tint (Baby Pink 100 is not used here: skipped must not look like "brand").
- **Charts:** subject colours (4 subjects now): Physics royal blue `#2350D9`, Chemistry orange `#FA771E`, Botany green `#0E7C45`, Zoology pink ink `#A3164F`. Each is used with its label; colour is never the only signal.

---

## 5. The hard-coded colours (the real work of this gate)

The tokens alone change about half of what a student sees. The rest is hex written straight into the 43 CSS files and a few components. The commonest today:

| Hex (count in CSS) | What it is | NeetLive |
|---|---|---|
| `#FFFFFF` (99) | white | keep |
| `#0B0B0F` (39) | near-black ink | `#111827` |
| `#5C0025` (27) | deep maroon (headings, dark cards) | `#16318C` (text) or Navy `#0B122B` (grounds) |
| `#D91222` (19), `#D90F23` (17), `#C2102C` (16), `#C1121F` (11), `#D10F2A` (10), `#D3263F` (10) | JeeLive red | decide per use: **brand or action → `#2350D9`**; **danger or wrong → `#B0121B`** |
| `#8A1538` (14) | maroon text | `#1C3FB7` |
| `#FBBF24` (17), `#FCD34D` (10) | amber | `#FA771E` (orange family) where it marks "live" or "today"; keep amber where it is a medal (gold) |
| `#94A3B8` (17) | slate | keep |
| `#B5F23D` (16), `#7CF2FF` (13), `#6EE7B7` (13) | neon accents on dark cards | keep only where they are data (charts); else Baby Pink 200 |
| `#141414`, `#14141C` | dark grounds | Navy family |
| `#2459D8` (12), `#0284C7` (12) | blues | `#2350D9` |
| `#6B2BC9` (10) | review violet | keep |

**The method:**
1. In the NeetLive copy, list every hex in `frontend/src/**/*.css` and `*.js` (one command; A1 and A5 point at the files).
2. Give every red one of the two meanings. Write the map (hex → token) in the project's memory, so the next screen uses the same answer.
3. Replace the hex with the token (`var(--blue)`, `var(--danger)`, ...). Don't replace it with another hex: the tokens are what keep JeeLive and NeetLive one machine (10_KEEPING_IN_STEP.md).
4. Re-take every picture in `screens/` at the same size (the walk script is `backend/tests/ui_neet_guide_shots1209.py` in JeeLive; copy it) and put them beside the JeeLive ones.

---

## 6. Proof for gate G2

1. A search shows no JeeLive red (`#D90F23`, `#D91222`, `#C2102C`, `#C1121F`, `#D10F2A`, `#D3263F`, `#5C0025`, `#8A1538`) on any NeetLive screen file, except where the project memory records why.
2. Pictures of every screen in 03 and 04, NeetLive beside JeeLive, at **340 px, 390 px and laptop**, in **light and dark**.
3. A contrast check (the browser walk measures text colour against its ground) shows nothing under 4.5 : 1 for body text.
4. The favicon, the apple-touch icon, the share picture and the `<title>` / meta tags all say NeetLive.
5. The header logo is crisp at 1x and 2x, on light and dark.
6. **The owner looks at the colour board and the pictures and says yes.**
