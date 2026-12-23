// Pocket L1 (owner art, 22 Dec): the Wit Cards subject and Colleges logos, owner-made glass tiles referenced by their
// public URLs and used EXACTLY as made: no recolouring, no redrawing, nothing drawn on top, aspect kept. Only cropped.
// Phase 103 (owner art v3, 23 Dec): every tile is cropped to its glass SLAB alone (no studio margin, no glow, no base
// reflection) and clipped with the slab's own corner radius, so it reads as a real glass card on any background. Bounds
// measured per file (edge profile + background mask, in 1600-px source coordinates, 3 px inside the rim); one shared crop
// shape (903 : 1040) centred on each slab, so a row of tiles lines up. NOT for Match, Stories, Rapid Fire or Colleges viewers.
//   slab (left, top, right, bottom)   Physics 343,293,1247,1335 · Chemistry 342,292,1245,1335 · Maths 342,294,1241,1332
//   English 342,294,1243,1334 · LR 343,294,1250,1338 · College 342,294,1256,1338 · Botany, Zoology, Profile 344,294,1250,1336
//   · 22 Dec Biology (2000 px, same layout) 342,294,1248,1334 (of 1600). Corner radius: 90–100 px on a 910 px slab = 0.105 × width.
const BASE = "https://customer-assets-lqy194kg.emergentagent.net/job_witcards-jee--7dwx0gi8/artifacts/";

/** the crop box in fractions of the (square) source image (x, y = top-left); r = the slab's corner radius / crop width */
export type ArtCrop = { x: number; y: number; w: number; h: number; r: number };
const slab = (x: number, y: number): ArtCrop => ({ x, y, w: 0.5644, h: 0.65, r: 0.105 });
/** the tiles' shared shape, width / height */
export const TILE_ASPECT = 0.5644 / 0.65;
const OLD = slab(0.2147, 0.1837);

export type ArtId = "physics" | "chemistry" | "mathematics" | "biology" | "botany" | "zoology" | "colleges" | "english" | "lr" | "profile";
export const SUBJECT_ART: Record<ArtId, { uri: string; crop: ArtCrop; label: string }> = {
  // phase 103: the owner's v3 tiles (1600×1600 webp, ~0.2 MB each), JEE and NEET alike
  physics: { uri: `${BASE}691fcb07ee735fb1_IMG-20261223-WA0220.webp`, crop: slab(0.2147, 0.1837), label: "Physics" },
  chemistry: { uri: `${BASE}129d9dea594d4f84_IMG-20261223-WA0219.webp`, crop: slab(0.2137, 0.1834), label: "Chemistry" },
  mathematics: { uri: `${BASE}fb63ed09fb727611_IMG-20261223-WA0218.webp`, crop: slab(0.2125, 0.1831), label: "Mathematics" },
  english: { uri: `${BASE}6d0b7712892e72cc_IMG-20261223-WA0238.webp`, crop: slab(0.2131, 0.1837), label: "English" },
  lr: { uri: `${BASE}e8bfd12b8f7c3b41_IMG-20261223-WA0239.webp`, crop: slab(0.2156, 0.185), label: "LR" },
  colleges: { uri: `${BASE}f61251b523b8cb3c_IMG-20261223-WA0241.webp`, crop: slab(0.2172, 0.185), label: "Colleges" }, // the red-label College
  // phase 103 add-on 2 (owner v3, NEET): same slab, same crop rule (measured: 344,294 → 1250,1336 of 1600)
  botany: { uri: `${BASE}3cc64bdd8982aa44_IMG-20261223-WA0259.webp`, crop: slab(0.215, 0.184), label: "Botany" },
  zoology: { uri: `${BASE}7e8c0b1e4441d0ca_IMG-20261223-WA0258.webp`, crop: slab(0.215, 0.184), label: "Zoology" },
  profile: { uri: `${BASE}40ec73c20d431261_IMG-20261223-WA0264.webp`, crop: slab(0.215, 0.184), label: "Profile" }, // the generated Profile tile is retired
  // 22 Dec art (2000 px, same layout), shown nowhere on Home now (the Biology chooser only)
  biology: { uri: `${BASE}c8db86ef56200e6c_IMG-20261222-WA0451.webp`, crop: OLD, label: "Biology" },
};

export function artFor(id: string | undefined): (typeof SUBJECT_ART)[ArtId] | undefined {
  return id && id in SUBJECT_ART ? SUBJECT_ART[id as ArtId] : undefined;
}

// Pocket L2 (owner art, 22 Dec): the Stories / Match portal ring faces: round water bubbles, each with its own label (a
// pill at the bottom of the bubble; Zoology's word sits below it). Each image was measured on its own (they differ): the
// crop is a square centred on the bubble, just large enough that the whole bubble AND the whole label sit inside the round
// ring face (the small script caption under a pill is not kept whole). One entry per circle: add English / LR the same way.
export type BubbleId = "physics" | "chemistry" | "maths" | "college" | "botany" | "zoology" | "biology" | "english" | "lr";
export type BubbleCrop = { x: number; y: number; s: number }; // fractions of the (square) source, a square
export const BUBBLE_ART: Record<BubbleId, { uri: string; crop: BubbleCrop }> = {
  // phase 103 (owner v3, 1600×1600): the JEE set is complete. Each circle is the smallest one (plus a small margin) that
  // holds the whole sphere AND its whole name pill; the pill reaches past the sphere's lower edge, so the circle sits a
  // little lower than the sphere. Measured per file on an overlay (centre x, y and radius in source px): Atom 792,830 r640
  // · Flask 815,850 r595 · π 838,860 r574 · English 784,812 r615 · LR puzzle 800,865 r605 · College cap 792,870 r625. The
  // ring face clips it round, so no square corner (and none of LR's / College's leafy pastel corners) shows.
  physics: { uri: `${BASE}b2594f05809bf812_IMG-20261223-WA0215.webp`, crop: { x: 0.095, y: 0.1188, s: 0.8 } },
  chemistry: { uri: `${BASE}9316ad15bcca8008_IMG-20261223-WA0214.webp`, crop: { x: 0.1375, y: 0.1594, s: 0.7438 } },
  maths: { uri: `${BASE}dc2205407f871779_IMG-20261223-WA0246.webp`, crop: { x: 0.165, y: 0.1788, s: 0.7175 } },
  college: { uri: `${BASE}f43fbaeee2419544_IMG-20261223-WA0252.webp`, crop: { x: 0.1044, y: 0.1531, s: 0.7813 } }, // Dream, JEE and NEET
  // add-on 2 (owner v3): Botany's leaf sphere (centre 788,840 r 502; pill to y 1285) → circle centre 788,880 r 548; the
  // small sprig poking out at the top right is cut by the clean circle (allowed). Zoology's paw sphere has no pill: its
  // "Zoology" word sits under it (to y 1474), so the circle (centre 794,886 r 642) holds the sphere and the whole word.
  botany: { uri: `${BASE}6889fa0af1c13610_IMG-20261223-WA0253.webp`, crop: { x: 0.15, y: 0.2075, s: 0.685 } },
  zoology: { uri: `${BASE}85aae5a637c46e36_IMG-20261223-WA0250.webp`, crop: { x: 0.095, y: 0.1525, s: 0.8025 } },
  // kept in the map, shown nowhere (the owner removed Biology from NEET's Home)
  biology: { uri: `${BASE}9b2370e068ac1f08_IMG-20261222-WA0450.webp`, crop: { x: 0.134, y: 0.164, s: 0.732 } },
  english: { uri: `${BASE}69cf0f59cc853be1_IMG-20261223-WA0247.webp`, crop: { x: 0.1056, y: 0.1231, s: 0.7688 } },
  lr: { uri: `${BASE}492e42230abe32f1_IMG-20261223-WA0248.webp`, crop: { x: 0.1219, y: 0.1625, s: 0.7563 } },
};

// Pocket L2: the Home background, a still water-droplet world. Phase 103 (owner: "lighter, droplets to the sides, the
// middle clean"): generated in the same style, droplets only along the side edges and corners, the centre plain; a tall
// one (848×1264) for portrait screens and a wide one (1264×848) for landscape, so the droplets stay at the sides at
// every size (cover never crops the sides away). Light is the very pale sky blue; dark stays navy.
const IMG = "https://static.prod-images.emergentagent.com/jobs/85b19c14-2fc7-42c1-ba50-6c9a06467db9/images/";
export const HOME_BG = {
  light: { tall: `${IMG}62d93ebf2133601a8a50f3e077f6ec24df181eb0d7c1bc8b79967b099671da93.jpeg`, wide: `${IMG}d41afb7013c252f3271de1cf8583419bdb7968eb4b8f861689a0b99d296a0222.jpeg` },
  dark: { tall: `${IMG}ced2494aadb5c644c0651c25df4d50fa1747c5f7735c95817d8be80c012a33ea.jpeg`, wide: `${IMG}640269dddcd12daf4e22f7760559b1c848979ac75f3581cfd772262c19e30484.jpeg` },
} as const;
/** the background shape for a screen: wide on landscape (aspect > 1.1), tall otherwise */
export const bgShape = (w: number, h: number): "tall" | "wide" => (w / h > 1.1 ? "wide" : "tall");

/** What Home shows (and so warms at idle) for one exam: its 6 tiles and its ring bubbles. */
export function homeArt(exam: "JEE" | "NEET"): string[] {
  const tiles: ArtId[] = exam === "JEE" ? ["physics", "chemistry", "mathematics", "english", "lr", "colleges"] : ["botany", "zoology", "physics", "chemistry", "colleges", "profile"];
  const rings: BubbleId[] = exam === "JEE" ? ["college", "physics", "chemistry", "maths", "english", "lr"] : ["college", "physics", "chemistry", "botany", "zoology"];
  return [...tiles.map((t) => SUBJECT_ART[t].uri), ...rings.map((b) => BUBBLE_ART[b].uri)];
}
