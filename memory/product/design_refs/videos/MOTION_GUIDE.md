# Wit Cards motion and interaction guide (from the owner's 3 videos, 10–11 Dec 2026)

Owner: "Is sab ko use karo" (use all of these). The videos are in this folder:
- `v1_20261209_WA0008.mp4`: 6 glossy glass controls
- `v2_20261211_WA0003.mp4`: glass OTP / PIN, strength dots, biometric ring, tag chips, cylindrical picker, stepper
- `v3_20261211_WA0005.mp4`: a 36-interaction "UI/UX Studio" reel

Use these as the **one shared glass interaction kit** for every screen from now on.

**Rules:**
- They're built once as shared components and reused everywhere, so pockets stay isolated.
- Reanimated, on the UI thread only.
- Still under Reduce Motion and Smooth Mode.
- Never louder than Home.
- Home's passed layout never changes; only press feedback on existing controls may be refined.

## Kit components and where they go
| Kit component (video) | Look + motion | Use in Wit Cards |
| --- | --- | --- |
| Glossy toggle (v1) | Frosted track, glossy white knob with a specular dot. Spring slide about 250 ms with a small overshoot. Track tint fades in | Me settings (sound, haptics, Smooth Mode), owner switches |
| Segmented control with glossy lens (v1, v3) | The active pill is a glossy lens that springs about 200 ms to the tapped segment | Class 11 / 12 tabs, Look, Exam, picker tabs, Battles filters, Rank tool tabs |
| Liquid glow slider (v1) | Frosted track, a glowing accent fill that follows a glossy handle. Real-time | Card count, volume, marks / percentile scrubbing in Rank World |
| "Continue →" morphs to "✓ Done" (v1) | Two-part glass button; on success it morphs into a check with a soft green glow, about 300 ms | Start / finish sprint, save, create account |
| Glossy primary CTA (v1) | Pill with a deep gradient and a highlight sweep. Press scales to 0.95 and springs back about 150 ms | Primary buttons everywhere |
| Glass search bar with clear (v1) | Frosted, slightly inset. The "×" springs in when there's text, and the text fades out on clear about 200 ms | Chapter search, college search (Rank, Colleges), store search |
| OTP / PIN digit boxes (v2) | One glass box per digit. The active box glows in the accent and pops (scale 1.04); digits drop in | **PIN entry (4 boxes)** on Sign in, Create, Forgot, Change PIN, Delete |
| Strength dots / progress bar (v2) | Glowing dots fill in sequence and the bar animates | PIN filled state, sprint progress dots |
| Biometric ring pulse (v2, v3 "Face ID", "Radar") | Concentric rings breathe; a sweep line rotates | Waiting and loading states; **matchmaking "finding opponent" radar** (Phase 15) |
| Tag chips multi-select (v2) | Glass chips; selected ones glow in the accent with "×", others show "+". Spring scale on toggle | Scope picker selections, subtopic filter, Rank filters |
| Cylindrical date picker (v2) | Glass drum with a highlighted centre row and a 3D fade at the edges | Year / round / category pickers in Rank (Phases 22–32) |
| Glass stepper with a glowing number (v2) | Dark glass pill, "−" and "+" press-down, the number rolls | Marks input in Rank World / Target marks, card count |
| Skeleton shimmer (v3) | A soft light sweep over glass placeholders | Every loading list (chapters, cards, history, colleges) |
| Like / star bounce (v3) | The icon scales 1 → 1.25 → 1 with a spring and a tiny glow burst | Favourite star on Wit Cards and chapters, cheer (Phase 21) |
| Stories progress ring (v3) | A glass ring arc that advances smoothly | Stories viewer timer (Phase 34), CardClock style |
| Plan picker (v3) | Glass cards in a row; the selected one lifts and scales slightly | 30 / 50 / 100 card choice, store bundles |
| Toast (v3) | A frosted pill that slides up from the bottom and fades out | All notes ("Stories jald aa rahi hain", "Link copied", errors) |
| Step track (v3) | A glowing marker moves along a glass track | Sprint progress, Cup rounds, onboarding |
| Breath orb / arc breath (v3) | A glowing orb or arc slowly expands and fades | CardClock urgency (last 5 s), Phoenix idle |
| Cover flow (v3) | Glass cards slide and rotate into view | Store items, trophies, avatars (Phases 20–21) |
| Tilt card (v3) | A card tilts gently with drag (parallax highlight) | Wit Card in the viewer (subtle), result card |
| Swipe actions (v3) | A row slides to reveal glass actions | Battles rows (review / repeat), favourites (remove) |
| Badge pop (v3 "Cart badge", "Message") | A small accent badge pops in with a bounce | Friend requests, challenges, new trophies |
| Orbit / ring dots / pulse dots (v3) | Small dots orbit or pulse | Live indicators (online friends, live room) |
| Theme switch (v3) | Sun ↔ moon glass toggle | Me → Look (keep "System" as well) |
| Magnetic button (v3) | The button leans slightly toward the finger on press-in | The Phoenix key and big CTAs (subtle) |
| Wave bars / heartbeat (v3) | Animated bars or a line | Sound on/off icon; streak "pulse" in the arena |
