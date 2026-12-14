# Phase 36c — Beautification sweep (remaining plain spots)

Version: phase-36c. Parent plan: [phase36_37/requirement.md](../phase36_37/requirement.md) · product: [overview.md](../overview.md).

## Goal
Every Wit Cards surface that still looks plain gets the same elegant Water Glass finish the study screens, Battles and Me already have. Restrained, lucent and glassy. Owner rule: "when in doubt, less colour and more glass." Looks change. Words, flows and behaviour do not.

## Fixed boundaries (do not touch)
- The approved light Home (layout, words, colours). The 36a/36b disc, Rank cards and rings stay as tested in iteration_41.
- Rapid Fire and Rank screens keep JEELIVE's own look.
- Royal Navy dark palette and Water Glass tokens (`src/tint/water.tsx`, `theme.ts`) are reused. No new palette.
- No new features, no new data, no copy rewrites, no new network calls, no new permissions.

## Functional requirements
- REQ-835 [always] Before styling anything, the system shall have a written inventory in `phase36c/report.md` of every surface in scope with its "before" shot, light and navy. (interpreted)
- REQ-836 [always] The sign-in, sign-up, PIN entry and Forgot PIN screens shall use the Water Glass finish (pearl-aqua base in light, Royal Navy in dark, glass panels, luminous hairline rims).
- REQ-837 [always] The exam chooser (JEE / NEET) shall show each exam as a glass card in its own exam tint (JEE pale teal water, NEET baby-pink + light-teal water).
- REQ-838 [always] The Mission tab placeholder shall use the Water Glass finish with a refined vector illustration.
- REQ-839 [always] Every bottom sheet and pop-up in Wit Cards screens shall use one shared glass sheet style (frosted panel, soft rim, grabber).
- REQ-840 [always] Every toast in Wit Cards screens shall use one shared glass toast style.
- REQ-841 [always] Every empty state in Wit Cards screens shall show a refined, lightweight vector illustration above its existing words.
- REQ-842 [always] Every error state in Wit Cards screens shall show the shared glass error style with its existing words and existing retry action.
- REQ-843 [always] Every loading state in Wit Cards screens shall show a glass shimmer skeleton shaped like the content it replaces, instead of a bare spinner. (interpreted)
- REQ-844 [always] The refined surfaces shall follow a 12-pt spacing rhythm (paddings and gaps in multiples of 4, section gaps 12/24).
- REQ-845 [always] On-screen words, button labels, navigation and actions on every swept surface shall stay exactly as before.
- REQ-846 [state] While Reduce Motion or Smooth Mode is on, the system shall show skeleton shimmers as still glass blocks.
- REQ-847 [unwanted] If a swept surface would put black text on a navy background, then the system shall use the white text shades (#FFFFFF, #DFE4FF, #C4C9E5).
- REQ-848 [unwanted] If a surface belongs to Rapid Fire or Rank, then the system shall leave it unchanged.
- REQ-849 [always] Illustrations shall be code/vector art in the app (no bitmaps, no private upload URLs, no AI-generated images, nothing fetched from JEELIVE).

## Quality requirements
```
Q-354  Tag: Look.Contrast
       Scale: text elements on swept surfaces below 4.5:1 (body) / 3:1 (large)
       Meter: builder's contrast script, light + navy, 340 and 390 widths
       Must: 0
       Plan: 0
Q-355  Tag: Look.Clipping
       Scale: texts cut or overlapping on swept surfaces
       Meter: cut-text script at 340x720 and 390x844, JEE + NEET, light + navy
       Must: 0
       Plan: 0
Q-356  Tag: Look.Restraint (owner taste: elegant, not colourful)
       Scale: owner verdict on before/after sheet
       Meter: human (side-by-side sheet in report)
       Must: owner does not call it "too colourful" or "plain"
       Plan: owner says it looks premium
Q-357  Tag: Speed.Bundle
       Scale: KB added to the JS bundle by 36c
       Meter: export size diff vs iteration_41 build
       Must: <= 30 KB (estimate)
       Plan: <= 15 KB
Q-358  Tag: Speed.Frames
       Scale: frames > 50 ms added on swept screens and Home (CPU 4x)
       Meter: builder perf script, 3 runs
       Must: 0
       Plan: 0
Q-359  Tag: Trust.NoRegression
       Scale: broken flows on swept surfaces (sign-in, guest continue, PIN, Forgot PIN, exam switch, sheets open/close)
       Meter: e2e browser checks + backend suite
       Must: 0 broken, backend suite all green
       Plan: 0
Q-360  Tag: Device.Android
       Scale: visual faults on a real Android phone
       Meter: human (later real-device pass)
       Must: 0 blocking
       Plan: 0
```

## Build method
Isolated pockets, one surface family per pocket (auth → exam chooser → Mission → sheets → toasts → empty states → error states → loaders). Each pocket: before shot → change → after shot → contrast + 340 check → next. Nothing outside the pocket changes.
