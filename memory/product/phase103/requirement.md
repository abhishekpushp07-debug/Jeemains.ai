# Phase 103: Home art v3 and wide screens (fold and tablet)

Version: phase-103 (a design pocket, slotted before W11/100 Match polish)

## Goal
Use the owner's new glass art on Home. Make Home look intentional and beautiful on every screen: phone, fold (open and closed) and tablet, in portrait and landscape. The owner's complaint: on a fold or tablet the tile buttons look oddly "stuck" on a white screen.

See [overview](../overview.md), "Owner art v3 (23 Dec)". The six-tile layout and the routes stay as they are.

## Tile art v4: small words (owner, 23 Dec, later the same day)
Owner feedback on v3: "looking good, but it hurt the eyes; the words were written too big". The v4 tiles have small labels. They supersede the v3 tiles for these slots (JEE and NEET wherever the subject appears):
| Slot | File |
|---|---|
| Tile Physics | `b74c7f3c5f700157_IMG-20261223-WA0312.webp` |
| Tile Chemistry | `75ad986fae89d747_IMG-20261223-WA0313.webp` |
| Tile Maths | `790486d87f456903_IMG-20261223-WA0314.webp` |
| Tile LR | `c5b2ad973485a898_IMG-20261223-WA0315.webp` |
| Tile English | `c22c9608fd06139e_IMG-20261223-WA0317.webp` |
| Tile College (JEE and NEET) | `f9fcdcc09885fc66_IMG-20261223-WA0318.webp` |
| Tile Profile (NEET) | `7f331bd54d8e98bd_IMG-20261223-WA0319.webp` |
| Tile Zoology (NEET) | `40ea710ab9a9ddd0_IMG-20261223-WA0320.webp` |
| Tile Botany (NEET) | `d6f2a44891f68413_IMG-20261223-WA0321.webp` |

All 9 tiles are now v4, and v3 tiles are retired.

Droplets (owner, 23 Dec): "far too many droplets; keep only 15%, remove 85%".
- REQ-10317 [always] The system shall show about 15% of the current droplet count on the Home background, light and dark, every variant. The droplets stay at the sides and the centre stays clean (interpreted: count about 0.15× the current visible droplets per variant).

The owner says more are coming, expected to be College, Botany, Zoology and Profile. Until they arrive, those slots keep their v3 tiles. The v4 glass slab is a portrait rectangle, so all tiles must still render at one equal size in the grid. Bubbles are unchanged.

- REQ-10315 [always] The system shall use the v4 small-word tiles for Physics, Chemistry, Maths, LR and English, and v3 for any slot without a v4 file yet.
- REQ-10316 [always] The system shall render every Home tile at the same outer size, whatever the source slab's aspect ratio (interpreted).

## Owner art (public URLs, use exactly; cropping is allowed, no redrawing or recolouring)
Prefix: `https://customer-assets-lqy194kg.emergentagent.net/job_witcards-jee--7dwx0gi8/artifacts/`

| Slot | File |
|---|---|
| Tile Physics (JEE and NEET) | `691fcb07ee735fb1_IMG-20261223-WA0220.webp` |
| Tile Chemistry (JEE and NEET) | `129d9dea594d4f84_IMG-20261223-WA0219.webp` |
| Tile Maths | `fb63ed09fb727611_IMG-20261223-WA0218.webp` |
| Tile College (JEE and NEET), red label | `f61251b523b8cb3c_IMG-20261223-WA0241.webp` |
| Tile English | `6d0b7712892e72cc_IMG-20261223-WA0238.webp` |
| Tile LR | `e8bfd12b8f7c3b41_IMG-20261223-WA0239.webp` |
| Stories bubble Chemistry (Flask) | `9316ad15bcca8008_IMG-20261223-WA0214.webp` |
| Stories bubble Physics (Atom) | `b2594f05809bf812_IMG-20261223-WA0215.webp` |
| Stories bubble Maths (π) | `dc2205407f871779_IMG-20261223-WA0246.webp` |
| Stories bubble English | `69cf0f59cc853be1_IMG-20261223-WA0247.webp` |
| Stories bubble LR (Puzzle) | `492e42230abe32f1_IMG-20261223-WA0248.webp` |
| Stories bubble College / Dream (Graduation Cap), JEE and NEET | `f43fbaeee2419544_IMG-20261223-WA0252.webp` |

With these, the JEE art set is complete: 6 tiles and 6 bubbles. LR and College bubbles have leafy backgrounds; the circular crop removes them.

NEET set (owner, 23 Dec, "Done"), which completes all art:
| Slot | File |
|---|---|
| Tile Profile (NEET) | `40ec73c20d431261_IMG-20261223-WA0264.webp` |
| Tile Botany (NEET) | `3cc64bdd8982aa44_IMG-20261223-WA0259.webp` |
| Tile Zoology (NEET) | `7e8c0b1e4441d0ca_IMG-20261223-WA0258.webp` |
| Stories bubble Botany (Leaf) | `6889fa0af1c13610_IMG-20261223-WA0253.webp` |
| Stories bubble Zoology (Paw) | `85aae5a637c46e36_IMG-20261223-WA0250.webp` |

Notes: the Botany bubble has a sprig poking out of the sphere's top-right; keep it inside the crop if it fits, otherwise a clean circle is fine. The Zoology bubble has its "Zoology" label under the sphere instead of a pill; the crop must keep that label readable.

Superseded and not used: the pink College tile `456512374d3b2332_IMG-20261223-WA0221.webp`.
All files are 1600×1600 with a near-white studio background. The glass slab sits inside a large empty margin.

## Functional requirements
- REQ-10301 [always] The system shall show the new tile art for JEE Physics, Chemistry, Maths, English, LR and College.
- REQ-10302 [always] The system shall show the same new Physics, Chemistry and College tiles on the NEET Home.
- REQ-10303 [always] The system shall show the new tile art for NEET Botany, Zoology and Profile.
- REQ-10304 [always] The system shall show the new Physics, Chemistry, Maths, English, LR and College (Dream) bubbles in the JEE Stories row.
- REQ-10314 [always] The system shall show the new Physics, Chemistry and College (Dream) bubbles in the NEET Stories row.
- REQ-10305 [always] The system shall show the new Botany and Zoology bubbles in the NEET Stories row.
- REQ-10306 [always] The system shall crop each tile to its glass slab, so that the image's white studio background never shows as a square (interpreted).
- REQ-10307 [always] The system shall show the light Home background lighter than the 22 Dec version, with the droplets moved to the sides and the area behind the tiles clean.
- REQ-10308 [always] The system shall fill the whole screen with the Home background on phone, fold and tablet, in portrait and landscape.
- REQ-10309 [state] While the screen is wider than a phone, the system shall lay the tiles out with a size cap and centred spacing, so they never stretch, never hug one edge and never float on a bare white area (interpreted).
- REQ-10310 [event] When a fold is opened or closed, or the device is rotated, the system shall re-lay Home within one frame, with no white flash and no clipped tile.
- REQ-10311 [always] The system shall keep the "Soon" badges on English and LR clear of the art's printed label.
- REQ-10312 [always] The system shall keep every tile's tap target and route unchanged.
- REQ-10313 [always] The system shall keep dark mode on the navy droplet background, with the same new art and layout rules.

## Quality requirements
```
Q-10301  Tag: Look.WideScreen
         Scale: owner verdict on fold/tablet screenshots ("not stuck, looks designed")
         Meter: human (owner) plus builder screenshots at 360×800, 412×915, 673×841 (fold open), 884×1104, 800×1280, 1280×800, 1024×1366
         Must: no white square edge and no empty white area at any of the listed sizes
         Plan: owner approves on the first showing
Q-10302  Tag: Look.ArtFidelity
         Scale: changes to the owner art other than crop and scale
         Meter: visual diff against the source file, per tile
         Must: 0 recolours, 0 redraws, 0 stretches (aspect kept)
         Plan: 0
Q-10303  Tag: Speed.HomeFirstPaint
         Scale: ms to first Home paint at 4× CPU slowdown; scroll FPS median
         Meter: the same method as phase99/l1_logos.md, 3 runs
         Must: no worse than the 22 Dec numbers (JEE 2,598 ms, NEET 2,702 ms; 58.5 FPS)
         Plan: better than 22 Dec, using smaller cropped variants that look the same
Q-10304  Tag: Look.Contrast
         Scale: WCAG contrast of the greeting and other Home text over the new background
         Meter: computed per theme
         Must: ≥ 4.5:1
         Plan: ≥ 4.7:1
```
