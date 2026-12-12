# Motion guide 2: owner's reference videos, Dec 2026 (second set)

Owner: "Some more for your help. Use them." CTO decisions below. Raw videos are kept outside the repo (/tmp/refs2, /tmp/refs3) because of size. Two of the five uploads (VID-20261211-WA0005, VID-20261209-WA0008) are the same files already covered in `MOTION_GUIDE.md`.

## Where these apply
Only the **Wit Cards theme** areas: Home, subject / chapter / Wit Card decks, Favourites, Battles, Me, sign-in / PIN / reset, Stories viewer, Mission. **Never** inside Rapid Fire or Rank / Colleges; those stay JEELIVE's exact look (owner's rule).

## Catalogue → placement
| Reference element (video) | Wit Cards placement | Pocket |
|---|---|---|
| Glossy toggle knob that slides with a soft spring, track tints on (n2) | Me toggles (Sound, Reduce motion, Smooth mode, Save progress prompts) | 27b |
| Segmented control where the raised "pill" glides to the tapped segment with a small pop (n2) | Class 11 / 12 tabs, Look, Exam, Dark depth row | 27b |
| Glossy slider: capsule knob, filled gradient track (n2) | (kept in kit; first use: Mission daily-minutes goal) | Mission |
| "Continue" pill whose arrow chip slides out on press (n2) | Primary buttons: sign-in Continue, Save details, Start deck | 27b |
| Glowing gradient CTA "Get Started" with a soft breathing glow on press (n2) | One per screen at most: first-launch "Shuru karo", Mission "Start today" | 27b / Mission |
| Search field: focus deepens, clear-icon fades in, text slides out on clear (n2) | Subject / chapter search, Colleges search (Wit Cards side only) | 27b |
| 4 PIN boxes: active box breathes a blue glow; underline "detecting" sweep while checking (n3) | Polish of existing PIN boxes on sign-in / create / change / forgot PIN | 27b |
| Filter chips: selection outline draws around the chip with a spring (n3) | Subtopic filters in a chapter; Favourites filter | 27b |
| Date picker card: months slide, selected day pulses (n3) | Mission: exam date and target dates | Mission |
| Number roller with − / + : digits roll vertically with a spring (n3) | Mission targets (cards per day, mock score goal) | Mission |
| Circular progress ring inside a glass card, arc fills with ease-out (n1) | Chapter progress on subject list rows; deck "seen" ring; Mission day ring | 27b / Mission |
| Task list rows whose check draws in with a tick (n1) | Mission daily tasks | Mission |
| Stacked card drawer that fans out from the bottom with an elastic settle (n1) | Wit Card deck open moment (chapter → first card) | 27b |
| Horizontal swatch scroller with momentum and edge bounce (n1) | Me → Dark depth swatches | 27b |
| Bottom sheet that slides up, rows check with a tick (n1) | Exam picker, Look sheet, report-a-card sheet | 27b |
| Timeline with a sliding glass range bar (n1) | Mission weekly plan | Mission |
| "Signing up → Signed up ✓" button morph with a small confetti burst (n1) | Account created, Mission completed (vector confetti, ≤ 1 s, off under Reduce Motion) | 27b / Mission |

## Rejected (lightness rule: no WebGL / 3D / particle systems)
3D rotating carousel, particle / fuzzy orb, 3D flower object, layered 3D circle stack, biometric scanner rings (no biometrics in scope), awesmos WebGL gallery.

## Rules for every effect
- Transform + opacity only, on the UI thread; no layout animation; 150–300 ms; springs gentle (no big overshoot).
- Off or still under Reduce Motion and Smooth Mode; Android uses the solid-glass fallback (no live blur).
- Text never gets shadow / glow in light theme (Phase 26 rule); glows only on non-text layers.
- Each effect lives in `src/kit/` and is reused; screens only switch to the kit part.
