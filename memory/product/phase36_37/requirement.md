# Phase 36: UI beautification (3 phases) · Phase 37: Use everything without signing in (3 phases)

Owner (13 Dec 2026). Each phase is built in small isolated pockets (owner: "25 pockets each"), each pocket verified before the next; nothing outside the pocket changes.

## Phase 36a — Home: Diamond disc, coloured Rank cards, living story rings
1. **Quiz disc: rotating diamond replaces the phoenix** ("same as JEELIVE"): base it on JEELIVE's own gem art (`/app/jeelive_reference/frontend/src/components/RapidGem.tsx`, `src/rapid/Art.tsx` `PhoenixDiamond`, already partly ported in `src/jl/`). A faceted diamond inside the round disc **rotates clockwise** slowly (about 8 s per turn, smooth), the **circle rim has moving colours** (the 34g rotating colour boundary stays: ember → gold → rose → teal sweep), and **inside the diamond a very small fire burns** (2–3 tiny flame tongues flickering softly at the diamond's heart, glow through the facets) so it looks precious. UI-thread / CSS only; paused in background; still under Reduce Motion / Smooth Mode (static diamond with a still ember). The 34g phoenix code is retired from the disc (kept nowhere else).
2. **Home Rank cards in their own colours** (the three Rank cards on Home): **Cut off = light teal** glass, **Rank = blood red** glass (deep elegant crimson with white text), the third card a complementary **royal gold / amber** glass; water-glass finish, luminous rims, crisp text. Layout, sizes, words and positions unchanged ("leave the above as it is": the rest of Home stays pixel-identical).
3. **Home story rings with visible, complementary, moving colours**: each ring gets a vivid but premium gradient (complementary pairs per subject: Physics sky ↔ coral, Chemistry violet ↔ lime-gold, Maths amber ↔ indigo, Biology/Botany emerald ↔ rose, Zoology rose ↔ teal; Dream ring gold ↔ royal blue) that **slowly rotates around the ring** (about 6 s per turn); seen rings calm down to soft pearl-grey and stop moving. Same ring sizes and spacing.
- Quality: Home first content within +1 %; 0 frames > 50 ms added on Home scroll (CPU 4×); contrast ≥ 4.5:1; nothing cut at 340; light + navy.

## Phase 36b — One ring language everywhere
- The Home ring style from 36a (visible complementary moving gradient, calm seen state) becomes the single ring component for **every** story rail: chapter story rails (34f), the Stories viewer's ring row, Dream ring, Colleges' Dream, streak flame pill frame. Remove duplicate ring code.
- Same rules: UI thread, Reduce Motion still, seen = still.

## Phase 36c — Beautification sweep (remaining monotone spots)
- Pass over every Wit Cards screen not yet refined (Mission placeholder, sign-in / PIN, exam chooser, sheets, toasts, empty states, error states, loaders/skeletons): water-glass finish, exam tints, complementary accents, refined empty-state art, consistent 12-pt rhythm. Rapid Fire / Rank keep JEELIVE's look.

## Phase 37a — Every feature works without signing in (audit + fix)
- **Rule (owner): "For using any of the features, signing in must not be required. They can just download and use."**
- Audit every screen, button and API for a sign-in gate (Rapid Fire solo, revision, weak topic, practice rival, duels / rooms / code duels, friends, gangs, gang wars, cups, Cup Night, All India run, store, profile, trophies, Rank tools incl. PDF / share / Dream, Colleges Dream / Compare, Wit Cards favourites, Stories seen, streaks, Battles history).
- Each one must work for a **guest** (guest id on device, server-side guest records as today). Where a feature needs a stable public identity (friend requests, gang membership, leaderboards), guests get a guest handle ("Guest · 4F2K") and their records merge once on sign-up (existing merge).
- Only genuinely account-bound actions stay gated: restoring progress on a new phone, changing / resetting PIN. Report every gate found and what was done.

## Phase 37b — Gentle sign-in invitations (the benchmark system)
- **Never blocks anything.** A beautiful water-glass sheet: "Apni progress safe karo · Sign in / Sign up" + "Abhi nahi".
- **Moments that may show it** (value moments): a Rapid Fire game completed; the first favourite marked; a Dream college set; a Story-streak milestone; a Rank result saved to Meri details; a Colleges Compare made.
- **Frequency cap:** at most **1 per day by default, never more than 2 per day** (IST), at least 4 hours apart, never during the first 2 minutes of the very first session, never mid-game or mid-story. "Abhi nahi" → no invitation for the rest of that day. After 3 dismissals in a row, cap drops to 1 every 3 days.
- Replaces the old rule (prompt after games, "Not now" skips 3 games).
- Local, offline-first counter + server mirror for signed-in-later merge.

## Phase 37c — Proof & polish
- Fresh install → use every feature without an account (scripted journeys); invitations obey the cap across days (fake clock); sign-up from an invitation merges everything exactly once; offline guest use and later sync; analytics-free (no tracking added).
