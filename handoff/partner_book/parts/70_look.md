# Part 7 — The look: colours, fonts, pictures, sounds, motion

## 7.1 Rapid Fire's colours: the Blood Red Arena

Rapid Fire is its own world; the academic colours of the app never recolour it. **Shining blood red is the stage, teal is only for things you press, gold is only for wins, rewards and special frames.** Copied from JEELIVE's `frontend/src/theme.ts`:

{{ARENA_COLOURS}}

## 7.2 Rank's look

"One text-only screen on pure black. The tool tiles are coloured metal cards; everything below stays quiet black." The tile colours and the metal faces are in `src/rank/tones.ts`, `accent.tsx`, `MetalCard.tsx`, `JewelFace.tsx` and `Medal.tsx` (Appendix A has their notes). The PDFs are white A4 with the two fonts of `rank_data`.

## 7.3 Fonts and icons

- **Figtree** 400, 500, 600, 700, 800 and **Roboto Mono** 400, 700, the files in `assets/app/website-2026-10-26/` with their licences (`figtree-LICENSE.txt`, `icons-LICENSE.txt`). `design-tokens.json` beside them is the design system both JEELIVE's website and app use.
- **Icons:** Material Design Icons, from the open package `@react-native-vector-icons/material-design-icons` (the names in Appendix A, such as `podium`, `school-outline`), and Rapid Fire's own painted icons (`assets/app/arena/…`).

## 7.4 Pictures

{{ASSET_KINDS_LINE}} Appendix E lists every file with its bytes, checksum and the code that names it.

- `assets/app/arena/`: the arena's stage, tiles, chests, trophies, crowns, gems, icons and the bar's pictures.
- `assets/app/avatars/`: the avatars of the `avatars` table (the picture's name is the avatar's id).
- `assets/app/squad/`: the Cheer Squad dancers.
- `assets/app/images/`: JEELIVE's app pictures, such as its icon and splash. **The new app replaces these with its own brand.**
- `rf_art/`: pictures JEELIVE's server sends (the card art and the Dream cheer sound).

## 7.5 Sounds

Short `.m4a` sounds in `assets/app/sfx/`: a right and a wrong answer, the tick, combo, coin, level up, win, lose, go and VS, every entry effect's own sound (`entry_*.m4a`) and the All India card's scenes (`scene_*.m4a`). Appendix E says which code plays each.

- The gear on the arena's top strip turns **card sounds** and **game sounds** on or off, kept on the phone.
- Some sounds play once a day only (JEELIVE remembers it on the phone).

## 7.6 Motion

- Presses squash and spring back (`Jelly` in `src/rapid/juice.tsx`); wins bring confetti, twinkles and counting numbers; gems breathe; the lobby's PCM picture has a gold light that breathes about every 2.2 seconds.
- **When the phone asks for reduced motion**, or while another screen is in front, every loop rests (the light rests half bright).
- On a slow phone JEELIVE calms its celebrations by itself (levels CALM and STILL); the new app does the same.
- The entry show's timing is in Part 2.4.

## 7.7 The brand

The new app's name, logo, icon and splash replace JEELIVE's: the {{BRAND_TEXTS}} texts at the start of Appendix A, the server's texts in Appendix B that name JEELIVE (such as the Rank PDFs' header and share lines), the pictures in `assets/app/images/`, and the app's store listing. Nothing else changes.

## 7.8 Stories' look

The ring's five colours, each story's world, lights and jewel, and every motion of the viewer are in Part 9.6, with their numbers.
