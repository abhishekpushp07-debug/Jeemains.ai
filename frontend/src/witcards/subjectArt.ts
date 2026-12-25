// Pocket L1 (owner art, 22 Dec): the Wit Cards subject and Colleges logos, owner-made glass tiles referenced by their
// public URLs and used EXACTLY as made: no recolouring, no redrawing, nothing drawn on top, aspect kept. Only cropped.
// Phase 103 / 103b (owner art v4 "small words", 23 Dec): every tile is cropped to its glass SLAB alone (no studio
// margin, no base reflection) and clipped with the slab's own corner radius, so it reads as a real glass card on any
// background. Bounds measured per file (outer-rim edge profile in 1600-px source coordinates, checked on zoomed overlays);
// one shared crop shape (900 : 1018, ~3 px inside every rim) centred on each slab, so every tile has the same outer size.
// A swap is one line: the URL plus slab(x, y). NOT for Match, Stories, Rapid Fire or Colleges viewers.
//   rim (left, top, right, bottom) of 1600: Physics WA0312 341,291,1246,1316 · Chemistry WA0313 340,290,1246,1316 ·
//   Maths WA0314 339,291,1243,1315 · LR WA0315 340,292,1252,1316 · English WA0317 339,291,1246,1315 ·
//   College WA0318 339,291,1259,1314 · Profile WA0319 340,291,1248,1316 · Zoology WA0320 340,291,1249,1321 ·
//   Botany WA0321 339,292,1248,1316. Corner radius: ~95 px on a 905 px slab = 0.105 × width.
const BASE = "https://customer-assets-lqy194kg.emergentagent.net/job_witcards-jee--7dwx0gi8/artifacts/";
// the generated images' public hosts (Home backgrounds, the phase 104 Formula / Dream / Match bubbles)
const IMG = "https://static.prod-images.emergentagent.com/jobs/85b19c14-2fc7-42c1-ba50-6c9a06467db9/images/";
const GEN = "https://static.prod-images.emergentagent.com/jobs/e040b72a-f0e4-4d3b-bdb9-c67176298512/images/"; // phase 104 art

/** the crop box in fractions of the (square) source image (x, y = top-left); r = the slab's corner radius / crop width */
export type ArtCrop = { x: number; y: number; w: number; h: number; r: number };
const slab = (x: number, y: number): ArtCrop => ({ x, y, w: 0.5625, h: 0.63625, r: 0.105 });
/** the tiles' shared shape, width / height */
export const TILE_ASPECT = 0.5625 / 0.63625;
const OLD = slab(0.2147, 0.1841); // the 22 Dec layout (Biology chooser only)

export type ArtId = "physics" | "chemistry" | "mathematics" | "biology" | "botany" | "zoology" | "colleges" | "english" | "lr" | "profile";
export const SUBJECT_ART: Record<ArtId, { uri: string; crop: ArtCrop; label: string }> = {
  // phase 103b: the owner's v4 small-word tiles (1600×1600 webp, ~0.15–0.2 MB each), JEE and NEET alike
  physics: { uri: `${BASE}b74c7f3c5f700157_IMG-20261223-WA0312.webp`, crop: slab(0.2147, 0.1841), label: "Physics" },
  chemistry: { uri: `${BASE}75ad986fae89d747_IMG-20261223-WA0313.webp`, crop: slab(0.2144, 0.1837), label: "Chemistry" },
  mathematics: { uri: `${BASE}790486d87f456903_IMG-20261223-WA0314.webp`, crop: slab(0.2131, 0.1837), label: "Mathematics" },
  english: { uri: `${BASE}c22c9608fd06139e_IMG-20261223-WA0317.webp`, crop: slab(0.2141, 0.1837), label: "English" },
  lr: { uri: `${BASE}c5b2ad973485a898_IMG-20261223-WA0315.webp`, crop: slab(0.2162, 0.1844), label: "LR" },
  colleges: { uri: `${BASE}f9fcdcc09885fc66_IMG-20261223-WA0318.webp`, crop: slab(0.2181, 0.1834), label: "Colleges" },
  botany: { uri: `${BASE}d6f2a44891f68413_IMG-20261223-WA0321.webp`, crop: slab(0.2147, 0.1844), label: "Botany" },
  zoology: { uri: `${BASE}40ea710ab9a9ddd0_IMG-20261223-WA0320.webp`, crop: slab(0.2153, 0.1856), label: "Zoology" },
  profile: { uri: `${BASE}7f331bd54d8e98bd_IMG-20261223-WA0319.webp`, crop: slab(0.215, 0.1841), label: "Profile" },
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
export type BubbleId = "physics" | "chemistry" | "maths" | "college" | "botany" | "zoology" | "biology" | "english" | "lr" | "formula" | "dream" | "match" | "matchBase";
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
  // Phase 104 (root-generated in the owner-bubble style, 1024×1024 jpeg; crop only). Measured on a 50-px grid overlay
  // (centre x, y and radius of the circle that holds the whole sphere AND its whole pill, in source px):
  // Formula star 512,515 r370 · Dream target 512,545 r400 · Match still / base 513,520 r380 (the two share one layout).
  formula: { uri: `${GEN}71a44e0b59d3f11e8c3a91532c11a096bb383605da1dd809829859087d4fb811.jpeg`, crop: { x: 0.1387, y: 0.1416, s: 0.7227 } },
  // the 3D arrow-in-target. One-line swap to the pink alternate (pill under the sphere, circle 512,560 r440):
  //   { uri: `${IMG}2ea6bb79219903e08027613bd15396d8fdeb02544312d49123c28702854da469.jpeg`, crop: { x: 0.0703, y: 0.1172, s: 0.8594 } }
  dream: { uri: `${IMG}3a1d35d9a6b8f94fc17d4d10eac415de7aea4bc83803342ca8bbc68cd89195c7.jpeg`, crop: { x: 0.1094, y: 0.1416, s: 0.7813 } },
  // the ∞ Match bubble: the still full art (reduced motion, low-end, offline, not animating) and the empty sphere + MATCH
  // pill that carries the turning infinity layer (assets/images/match_infinity.webp, see MATCH_SPIN)
  match: { uri: `${GEN}72da3e87de47fb82db083f028c3d4d69311c70dd0d071e081c956514709a6e22.jpeg`, crop: { x: 0.1299, y: 0.1367, s: 0.7422 } },
  matchBase: { uri: `${GEN}8cf875641ba3c548d921e483dd565f4633b5c4f44899f4928c42b84f6afbe25c.jpeg`, crop: { x: 0.1299, y: 0.1367, s: 0.7422 } },
};
/** Phase 104: where the transparent infinity layer sits on the Match base art (fractions of the 1024 source): centred on
 *  the still art's infinity (511, 509.5), as wide as it (478 px of coloured tube = 491 px with the soft edge). */
export const MATCH_SPIN = { cx: 511 / 1024, cy: 509.5 / 1024, w: 491 / 1024, aspect: 480 / 232 };

// Pocket L2: the Home background, a still water-droplet world. Phase 103: lighter, droplets only at the side edges and
// corners, the centre plain; a tall (848×1264) and a wide (1264×848) variant so the droplets stay at the sides at every
// size. Phase 103b (owner: "far too many droplets"): regenerated in the same style and colour with ~0.1× the droplets
// (measured ~13 / 12 / 18 / 17 against 196 / 153 / 141 / 165), a mostly clean glass.
export const HOME_BG = {
  light: { tall: `${IMG}34295d754bdd06735f135b6428ec687c717a777534d6c26f2c1fee0ccb205f81.jpeg`, wide: `${IMG}21293628624f5af04595b69cb567d9c8067eb79ea32c9b4835b76f072c7cea04.jpeg` },
  dark: { tall: `${IMG}3303612db2ccaffe410feb147931b2453d7c597b30b9427d6f42ee3b2c87afed.jpeg`, wide: `${IMG}b6fd2d46ff39ce363d4217235434424d43ea8a160bd1f85b40be2cbffb54b59d.jpeg` },
} as const;
/** the background shape for a screen: wide on landscape (aspect > 1.1), tall otherwise */
export const bgShape = (w: number, h: number): "tall" | "wide" => (w / h > 1.1 ? "wide" : "tall");

/** What Home shows (and so warms at idle) for one exam: its 6 tiles and its ring bubbles. */
/** Phase 102: the same art, smaller. The backend derives a webp of the WHOLE image (uniform resize, same crop fractions,
 *  visually identical at display size: PSNR 40–45 dB measured) and caches it with a one-year immutable header. The
 *  public original stays the source of truth and the fallback (the components switch to it on any load error).
 *  Widths: 1024 for tiles, 384 for bubbles, 0 (native size, re-encoded only) for the backgrounds. */
const ART_API = `${process.env.EXPO_PUBLIC_BACKEND_URL}/api/art/v1`;
export function small(uri: string, w: 0 | 384 | 1024): string {
  const host = uri.startsWith(BASE) ? "ca" : uri.startsWith(IMG) ? "pi" : uri.startsWith(GEN) ? "pf" : null;
  return host ? `${ART_API}/${host}/${w}/${uri.slice(uri.lastIndexOf("/") + 1)}` : uri;
}

export function homeArt(exam: "JEE" | "NEET"): string[] {
  const tiles: ArtId[] = exam === "JEE" ? ["physics", "chemistry", "mathematics", "english", "lr", "colleges"] : ["botany", "zoology", "physics", "chemistry", "colleges", "profile"];
  // phase 104: Formula and the Dream target lead both rows; JEE adds the ∞ Match bubble (still art; its spin layers load on use)
  const rings: BubbleId[] = exam === "JEE" ? ["formula", "dream", "match", "english", "lr", "physics", "chemistry", "maths"] : ["formula", "dream", "physics", "chemistry", "botany", "zoology"];
  return [...tiles.map((t) => small(SUBJECT_ART[t].uri, 1024)), ...rings.map((b) => small(BUBBLE_ART[b].uri, 384))];
}
