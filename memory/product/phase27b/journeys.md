# Phase 27b journeys

Supersedes JRN-300 and JRN-301 (three depths and the Dark depth picker). JRN-302 to JRN-308 still apply with Maroon as the dark theme.

- **JRN-320**
  - steps: Open Me → Look; choose Dark; reload; open Home, a deck, Battles, Me, sign-in.
  - expected: Look offers only System / Light / Dark (no Dark depth row); dark is Deep Maroon everywhere; a browser that had "navy" or "graphite" saved opens in Maroon with no flash.
- **JRN-321**
  - steps: Measure Home first content on the production web export (CPU 4×, 10 tries) in light and Maroon.
  - expected: Median within 1 % of ≈ 249 ms; deck folders and crisp light text still present.
- **JRN-322**
  - steps: In Me, flip each switch; tap Class 11 / 12 on a subject; change Look.
  - expected: Toggle knob slides with a soft spring and the track tints; the segmented pill glides to the tapped segment with a small pop; no text glow in light.
- **JRN-323**
  - steps: On sign-in, type a phone and tap Continue; type a PIN; enter a wrong PIN, then the right one.
  - expected: Continue's arrow chip slides on press; the active PIN box breathes a soft glow; a light underline sweeps while checking; errors unchanged.
- **JRN-324**
  - steps: Create a new account.
  - expected: The button morphs "Creating…" → "Account ready ✓" with a small confetti burst (≤ 1 s), then continues as before.
- **JRN-325**
  - steps: Open Physics; look at chapter rows; pick a subtopic filter; open a chapter's deck; open the exam picker sheet.
  - expected: Each row shows a thin progress ring of seen cards; the filter chip's outline draws on select; opening the deck fans cards up from the bottom and settles on the first card; the sheet slides up and its rows tick.
- **JRN-326**
  - steps: Turn on Reduce Motion; repeat JRN-322 to JRN-325.
  - expected: Every effect shows its still end state; nothing moves decoratively.
- **JRN-327**
  - steps: View in-scope screens at 390×844 and 340×720 in light and Maroon; open Rapid Fire and Rank.
  - expected: Nothing cut or overlapping; Rapid Fire and Rank unchanged; backend suite alone passes.
