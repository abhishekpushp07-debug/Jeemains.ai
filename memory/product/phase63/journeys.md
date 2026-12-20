# Phase 63 journeys: Liquid Glass UI

All earlier journeys stay valid. This phase changes visuals only, so nothing is superseded.

## 63a: foundation
- JRN-6301
  - steps: open the app, look at the bottom tab bar on Home, scroll the home content under it
  - expected: the tab bar floats as a glossy translucent glass pill; content is visibly blurred through it; a bright specular edge highlight is visible; the selected tab sits inside a water-droplet lens
- JRN-6302
  - steps: tap each bottom tab in turn (home, rank, quiz, battles, mission)
  - expected: the droplet lens slides to each tab with a liquid stretch-and-settle in under 350 ms; the right screen opens each time; the Phoenix quiz button keeps its raised style, now glossy
- JRN-6303
  - steps: on any screen with a segmented control (e.g. Wit Cards subject tabs), switch between options quickly 10 times
  - expected: the lens follows every tap without lag, glitches or getting stuck between options; the selected label stays legible
- JRN-6304
  - steps: press and hold a glass button or chip, then release
  - expected: it squishes slightly and glows under the finger, then springs back; the action fires once
- JRN-6305
  - steps: turn on Reduce Motion, then switch tabs and press buttons
  - expected: selections and presses use simple fades, with no stretching or bouncing
- JRN-6306
  - steps: turn on Reduce Transparency (or the emulation), then open Home, Wit Cards and Rapid Fire
  - expected: glass surfaces become solid tinted surfaces; all text is readable; nothing is blank or grey
- JRN-6307
  - steps: open the app with real blur unavailable (blur-off flag / older Android emulation)
  - expected: translucent tinted glass with highlights renders everywhere; no opaque grey blocks; no invisible text
- JRN-6308
  - steps: switch the look between light, dark and system; visit Home, Rank, Rapid Fire and Wit Cards
  - expected: glass looks right in every palette; text contrast is at least 4.5:1 on glass

## 63b: Wit Cards
- JRN-6309
  - steps: open Physics in Wit Cards; look at the subject tabs and the Important entry
  - expected: the tabs are liquid glass with a droplet selection; the Important tab is blood-red liquid glass with white text and star, and its diagonal ray still animates
- JRN-6310
  - steps: open Important cards; switch subject tabs; swipe right and left; open the Power sheet
  - expected: the subject tabs are glass with the red selected-tab line; swipe right = next and left = previous, as before; the Power sheet slides up as a glossy glass sheet with More/Shortcut/Insight/Example/Trap/Source readable on a solid inner panel
- JRN-6311
  - steps: open a chapter from the grid; tap through 20 story cards; open the power button; close
  - expected: the original tap-tap Stories still open; card pages look exactly as before; only the controls (close, progress, power) are glossier; no tap stalls (p95 under 300 ms)
- JRN-6312
  - steps: star a card, then check the Important count
  - expected: the star toggles with a droplet press; the count updates as before

## 63d: living liquid
- JRN-6319
  - steps: open Home and watch the centre Quiz button for 10 s
  - expected: a glass orb holds glowing red liquid about half full; its surface sloshes gently up and down with two layered waves; small bubbles rise; an occasional splash droplet appears; it looks like a magical portal
- JRN-6320
  - steps: press and release the Quiz orb
  - expected: the liquid surges up and settles, and Quiz opens exactly as before
- JRN-6321
  - steps: look at the four Explore tiles for 10 s
  - expected: each icon orb has its own living liquid colour (Physics cyan/blue, Chemistry emerald, Mathematics violet, Colleges gold), each moving at a different rhythm; icons and labels stay crisp
- JRN-6322
  - steps: turn on Reduce Motion; then also leave Home for another tab and come back
  - expected: with Reduce Motion the liquids are still and glossy; when Home isn't focused no animation runs; on return the liquids resume (if motion is allowed)
- JRN-6323
  - steps: scroll Home up and down while the liquids animate
  - expected: scrolling stays smooth (≥50 fps); no jank when the tab bar lens moves

## 63c: everywhere else
- JRN-6313
  - steps: open Rapid Fire, start a 30-card sprint, answer 5 questions, open a picture question
  - expected: Rapid Fire keeps JEELIVE's exact look (arena tokens, art, layout), unchanged by phase 63; answering behaves exactly as before; the picture credit is visible
- JRN-6314
  - steps: open Rank, use its selectors, open a shortlist sheet
  - expected: Rank keeps JEELIVE's exact look, unchanged by phase 63; ranks and cut-offs read exactly as before
- JRN-6315
  - steps: open Colleges, open a college, switch its tabs, open Compare
  - expected: the tabs and controls are glass; college facts and source links are unchanged and readable; no college images appear (still disabled)
- JRN-6316
  - steps: open Me and the sign-in/PIN screens
  - expected: inputs, toggles and buttons use the glass style; sign-in, PIN entry and errors behave as before
- JRN-6317
  - steps: scroll a long chapter grid and the Rapid Fire list on a mid-range Android profile
  - expected: scrolling stays smooth (≥50 fps); no visible blur flicker
- JRN-6318
  - steps: re-run all saved browser checks for Wit Cards, Important, Stories, Rapid Fire and Colleges
  - expected: every previously passing check still passes
