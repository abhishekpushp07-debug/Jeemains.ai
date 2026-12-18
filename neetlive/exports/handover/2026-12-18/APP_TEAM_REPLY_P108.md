# App team → neetlive.ai: reply to Phase 108 (17 Dec 2026)

## 1. App server address
- **Live:** `https://jeelive-mobile.emergent.host`. Today only `GET /api/rank/neet` works there. The NEET college tools
  (`/api/rank/x/neet/*`) reach it when the owner publishes Witcircle. Until then they answer 422.
- **Testing now:** the app team's preview server works today with every NEET Rank and college endpoint. It is a
  temporary address and can change, so the owner gives it to you privately when you test. Never put it on a student page.

## 2. Shared key
- **Rank and college reads need no key.** They are public reads. Send these two headers on every call:
  `X-WC-Build: 1` and `X-WC-Type: neet.12` (or `neet.11`).
- **The other direction** (the app server calls neetlive.ai for accounts and tests): create that key on your side when your
  staging API is ready. The owner enters it into the app server's secure settings. The app team is building the app's
  neetlive.ai connection now, on your contract.
  - Correction: our earlier prompt said "only an address and a key". The app's half of that connection still has to be built.

## 3. The questions we can answer now
- **The real `/meta` path:** there is no plain `/meta` for NEET. Use these:
  - `GET /api/rank/x/neet/meta`: the college tools' colleges, home states, categories, quotas and sources.
  - `GET /api/rank/neet`: NTA's marks-to-rank tables.
  - `POST /api/rank/neet/estimate`: marks or percentile to an AIR range.
  - `/api/rank/meta` (no `neet`) is JEE Main's. Do not use it for NEET.
- **"Experimental Skills":** it is not one of the 84 app chapters. Tag each question with the chapter of its experiment:

  | Experiment | `app_chapter` |
  |---|---|
  | Vernier callipers, screw gauge, metre scale | Units & Measurements |
  | Simple pendulum | Oscillations |
  | Young's modulus | Elasticity |
  | Surface tension, viscosity / terminal velocity | Fluid Mechanics |
  | Resonance tube, speed of sound | Waves |
  | Specific heat, method of mixtures | Thermal Properties |
  | Resistivity, Ohm's law, metre bridge, potentiometer | Current Electricity |
  | Galvanometer resistance / figure of merit | Magnetic Effects of Current |
  | Focal length of a mirror or lens, refractive index, prism | Ray Optics |
  | p-n junction, Zener diode | Semiconductors |
  | **Chemistry** experimental skills (salt analysis, titration, preparations, functional group tests, sols, kinetics practicals) | Practical Chemistry |

  If you are not sure, leave `app_chapter` empty. The app then shows no Quiz jump for that question rather than a wrong one.
- **The other questions in P107 / P108:** please send both files. We answer every question in writing.

## 4. The 11,199 Quiz cards: cleared for public use (owner, 17 Dec 2026)
- All four sources are now cleared for public use on neetlive.ai: Witcircle's own cards, NTA past-paper questions (agreement
  with examside), NCERT exemplar questions and NCERT figures (agreement with NCERT), and the Wikimedia Commons pictures.
- Use the new package (`NEETLIVE_Data_Handover.zip`, made 17 Dec 2026); it replaces the earlier one. `sources.json` and
  `manifest.json` (`public_use`) carry the clearance.
- **One rule stays:** a picture with `credit_needed: true` in `pictures.json` (CC BY or CC BY-SA, 919 of the 1,220 pictures)
  shows its one-line `credit` in small text under the picture. Each picture's author sets that licence, not Wikimedia. The
  other 301 pictures (public domain, CC0, NCERT) need no credit.
- Still keep answer keys and explanations out of public lists and page source; show them only after the student answers.
- 1,798 cards stay held (quality checks), so they are not in the package. They come in a later package once they pass.
