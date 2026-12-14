# 07 · NEET Life colours: baby pink + blood red

Owner's choice (2026-12-01): "Keep it baby pink and blood red as primary. Sath me 3 colour design home ka dikha dena bas."
Three Home designs were painted over JEELIVE's real Home in the browser only (JEELIVE code untouched). All three at a glance:
![three designs](screens/neet/three_designs_phone.jpg)

| Design | Feel | Phone | Laptop |
|---|---|---|---|
| 1 · Blush | Baby pink page, white cards, deep blood-red featured card, baby-pink button, dark crimson bottom bar | ![](screens/neet/design-1-1-blush-phone.jpg) | [laptop](screens/neet/design-1-1-blush-laptop.jpg) |
| 2 · Blood Night | Dark wine-black page, blood-red featured card, baby-pink accents and button (a dark look) | ![](screens/neet/design-2-2-blood-night-phone.jpg) | [laptop](screens/neet/design-2-2-blood-night-laptop.jpg) |
| 3 · Pink Hero | White page, baby-pink featured card with dark words, blood-red button and blood-red bottom bar | ![](screens/neet/design-3-3-pink-hero-phone.jpg) | [laptop](screens/neet/design-3-3-pink-hero-laptop.jpg) |

Exact values (CSS variables, featured card, bottom bar, measured WCAG contrast; every pair is above 4.5:1): `07_theme_designs_final.json`.
`07_theme_designs.json` is the first proposal (three designs that looked almost the same); kept only for reference.
In the pictures "NEET Life" is a text stand-in for a logo, JEE words were swapped to NEET words, and the series card shows 180
questions. "STARTS 9 DEC" stays green (a JEELIVE accent outside the tokens). Design 2 also needs `extra_css` (header, practice cards,
header buttons) because those use fixed light colours; a real dark design needs the dark-theme pass (step 5 below).

## How to repaint the website in the NEET Life job (one pocket, no logic change)
1. Put the chosen design's `css_variables` into `:root.light` in `frontend/src/app-theme.css` (lines 2-15 today).
2. Put its `feature_dark.background` into `--feature-bg` of `.feature-dark` (app-theme.css from line 21), and its muted text colour.
   Design 3 (light featured card) also sets the card's text colours (`feature_dark.text`, `line`, `surface`).
3. Bottom bar: `.bottom-tabs` background and `.bottom-tab` colours (app-theme.css around line 73).
4. Hard-coded reds outside the tokens: `rg -n "#D90F23|#BD0C1E|#9C0A19|#8A1538|#FF8E98" frontend/src` (App.css, vibrant-ui.css,
   simple-navigation.css, master.css, choice.css …). Replace with the tokens, file by file, checking each page's screenshot.
5. Dark theme (`:root.dark` in index.css and the `.dark` rules) needs its own pass after light is approved.
6. Logo: new files in `frontend/public/brand/` (the header reads `jeelive-vector.svg` / `jeelive-vector-light.svg` in
   `components/Shared.js` `Logo`), page title and icons in `frontend/public/index.html` and `manifest.json`.
7. Prove it: rerun the screen atlas (`backend/tests/screens316.py`, world `neet` paints a design; other worlds take the pages)
   in the NEET Life job and compare page by page.
