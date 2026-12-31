# Phase 141: Simple, clean glass UI: background and Wit Cards (CRED-like, bigger, cleaner)

Version: phase-141 (31 Dec 2026). Owner: "Yaar simple glass UI chahiye, background aur Wit Cards ka. Abhi wala over the top hai, achha nahi lag raha, cluttered hai."

Reference: a CRED screenshot the owner sent ("Something aisa, but thoda bada and better, and ekdum clean transparent glass"). It shows:
- a plain white background with a lot of empty space;
- large soft circular buttons: off-white, a hairline light rim and one soft drop shadow, with no gradient, glow or sheen;
- simple monochrome line icons;
- one small accent (a red dot, a black "INSTANT" pill);
- a quiet grey, letter-spaced section label ("FOR YOU");
- a rounded card with a thin border and a soft shadow;
- big, plain, black labels.

This replaces the P133b "static liquid glass" decoration (tint, sheen, rim, art) with a calmer system. It is still static, with no live blur and no decorative motion. Both light and dark modes stay.

## Functional requirements
- REQ-14101 [always] The system shall use a plain background on every screen: light = white / near-white (#FFFFFF–#F7F8FA); dark = one deep near-black navy. No background art, patterns, blobs or multi-colour gradients (interpreted from the reference).
- REQ-14102 [always] The system shall render "glass" surfaces (cards, tiles, sheets, chips, the dock) as clean transparent glass: a translucent white (light) or white-on-dark (dark) fill, ONE hairline rim, and ONE soft shadow. No sheen, glow, inner highlight, coloured tint, stacked layers (glass on glass) or gradient borders.
- REQ-14103 [always] The system shall make Wit Cards and the Wit Cards viewer cleaner and bigger. The card becomes one large clean glass panel with more padding and larger, plain type. Visible extras are cut to what the student needs: the subject/chapter line, the card text and the figure, the primary actions, and at most one small accent tag. Secondary extras go behind the existing "Open card" or a "…" (interpreted).
- REQ-14104 [always] The system shall make the Home / feature entry tiles (the round buttons and tiles) larger, CRED-like, soft circles or rounded squares with monochrome line icons, plain labels below, and at most one small badge or dot.
- REQ-14105 [always] The system shall use section labels in quiet grey, uppercase and letter-spaced, as in the reference.
- REQ-14106 [always] The system shall use one accent colour per screen for state (the red dot, the red "Select chapter" button, Beyond NCERT pills, errors), keep subject colours only as small markers, and never as full backgrounds.
- REQ-14107 [always] The system shall apply this through the shared theme / glass tokens and components, so every screen inherits it. Screen layouts and flows do not change, and nothing is removed from a screen without a way to reach it (interpreted).
- REQ-14108 [always] The system shall keep everything readable: text contrast ≥ 4.5:1 on the new surfaces in both modes, touch targets ≥ 44 px, and nothing hidden behind the dock.
- REQ-14109 [always] The system shall stay as fast or faster: no live blur, no new images or fonts, no decorative animation, and fewer layered views per glass surface.
- REQ-14110 [always] The system shall keep the Match board, Rapid Fire arena, Rank screens and Stories working and readable with the new tokens (they inherit the look). The game rules and the Phase 137/138/140 fixes stay unchanged.

## Quality requirements
```
Q-14101  Tag: Look.Clutter
         Scale: decorative layers per glass surface (sheen, glow, tint, extra borders, art)
         Meter: code review + pixel review of 12 screens in light + dark
         Must: 0 decorative layers (only fill + 1 rim + 1 shadow)
         Plan: same
Q-14102  Tag: Look.Readability
         Scale: text elements under 4.5:1 contrast on the new surfaces
         Meter: contrast check on the 12 screens, both modes
         Must: 0
         Plan: 0
Q-14103  Tag: Speed.NoRegression
         Scale: median ms of Home repeat open and Wit Cards open, same lab profile as P135
         Meter: lab harness, 5 runs each side
         Must: not slower beyond noise
         Plan: faster (fewer views)
```

## Revision 2 (owner, 31 Dec 23:28): Apple-style clean glass, original colours kept

Owner, with a phone screenshot of the OLD Home (2-column colourful art tiles): "Colour design sab sahi hai tiles ka, bas clean transparent ho tiles, side se bas halka border. Mera pehle wala attachment bhul jao. Ekdum Apple UI."
So the CRED reference is dropped. The REQ-14104, REQ-14105 and REQ-14106 parts that came from it (monochrome line icons, 3-per-row circles, a single red accent, grey caps labels) are superseded by the lines below. REQ-14101, 14102, 14107, 14108, 14109 and 14110 stay.

- REQ-14111 [always] The system shall show the Home "Explore" tiles in the original 2-column large rounded-square layout with the original colourful subject art and the original coloured labels (Physics, Chemistry, Maths, English, LR, College).
- REQ-14112 [always] The system shall draw each Home tile as clean transparent glass: a clear, near-transparent fill, a thin light hairline border and at most one very soft shadow. There is no thick bevel, frosted/sparkle texture, coloured wash, inner shading or glow (interpreted from "clean transparent, side se bas halka border").
- REQ-14113 [always] The system shall restore the original colour design wherever Phase 141 made it monochrome: story-ring art, Rank card objects, the red Quiz key and the brand-coloured headings. Each is drawn static, with no running animation or glow (interpreted).
- REQ-14114 [always] The system shall follow an Apple (iOS) visual style: clear glass panels with hairline borders, generous spacing, large clean type and a calm plain background in both modes (interpreted).
- REQ-14115 [unwanted] If a restored original colour is under 4.5:1 contrast on its new surface, then the system shall use a darker shade of the same hue (interpreted).
