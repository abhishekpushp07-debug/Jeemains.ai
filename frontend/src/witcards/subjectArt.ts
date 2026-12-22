// Pocket L1 (owner art, 22 Dec): the Wit Cards subject and Colleges logos. They are owner-made 2000×2000 webp tiles (a glass
// rounded square with the subject name, on a glowing background), referenced by their public URLs, used EXACTLY as made:
// no recolouring, no redrawing, nothing drawn on top. Only cropped. Measured on every image (edge profile, central band):
// the glass tile, base reflection included, runs y 17.5 % → 85 % (centre 51.25 %) and x ≈ 21–23 % → 78 %. The crop window
// is that height plus an even 5 % margin top and bottom (y 13.75 % → 88.75 %), centred on the tile; Home fits it by height
// and fills any spare width with the same image's own glow (see SubjectArt). NOT for Match, Stories, Rapid Fire or the
// Colleges viewers.
const BASE = "https://customer-assets-lqy194kg.emergentagent.net/job_witcards-jee--7dwx0gi8/artifacts/";

/** the crop box in fractions of the source image (x, y = top-left) */
export type ArtCrop = { x: number; y: number; w: number; h: number };
export const ART_CROP: ArtCrop = { x: 0.125, y: 0.1375, w: 0.75, h: 0.75 };

export type ArtId = "physics" | "chemistry" | "mathematics" | "biology" | "botany" | "zoology" | "colleges" | "english" | "lr" | "profile";
export const SUBJECT_ART: Record<ArtId, { uri: string; crop: ArtCrop; label: string }> = {
  physics: { uri: `${BASE}c8ec48e2678f4ab5_IMG-20261222-WA0429.webp`, crop: ART_CROP, label: "Physics" },
  chemistry: { uri: `${BASE}5e8042c39e115da9_IMG-20261222-WA0430.webp`, crop: ART_CROP, label: "Chemistry" },
  mathematics: { uri: `${BASE}1e763e0676475ab4_IMG-20261222-WA0432.webp`, crop: ART_CROP, label: "Mathematics" },
  biology: { uri: `${BASE}c8db86ef56200e6c_IMG-20261222-WA0451.webp`, crop: ART_CROP, label: "Biology" }, // L2: same glass-tile layout
  botany: { uri: `${BASE}775fc8415fe17e20_IMG-20261222-WA0433.webp`, crop: ART_CROP, label: "Botany" },
  zoology: { uri: `${BASE}6d1ff5feafe38126_IMG-20261222-WA0434.webp`, crop: ART_CROP, label: "Zoology" },
  colleges: { uri: `${BASE}1b0daf404452895a_IMG-20261222-WA0435.webp`, crop: ART_CROP, label: "Colleges" },
  // L2 (owner's final layout): measured the same way; the glass tile sits in the same place, so the same crop
  english: { uri: `${BASE}f815c156117cb6bb_IMG-20261222-WA0472.webp`, crop: ART_CROP, label: "English" },
  lr: { uri: `${BASE}f0e7b5e2145a792f_IMG-20261222-WA0470.webp`, crop: ART_CROP, label: "LR" },
  // not owner art: root generated it from the College tile so it matches (1024×1024 jpeg); the owner may replace it
  profile: { uri: "https://static.prod-images.emergentagent.com/jobs/85b19c14-2fc7-42c1-ba50-6c9a06467db9/images/01199b235106119ddbef2502c1188f839150952cbe64318f44641168a5c67bc1.jpeg", crop: ART_CROP, label: "Profile" },
};

export function artFor(id: string | undefined): (typeof SUBJECT_ART)[ArtId] | undefined {
  return id && id in SUBJECT_ART ? SUBJECT_ART[id as ArtId] : undefined;
}

// Pocket L2 (owner art, 22 Dec): the Stories / Match portal ring faces: round water bubbles, each with its own label (a
// pill at the bottom of the bubble; Zoology's word sits below it). Each image was measured on its own (they differ): the
// crop is a square centred on the bubble, just large enough that the whole bubble AND the whole label sit inside the round
// ring face (the small script caption under a pill is not kept whole). One entry per circle: add English / LR the same way.
export type BubbleId = "physics" | "chemistry" | "maths" | "college" | "botany" | "zoology" | "biology" | "english" | "lr";
export type BubbleCrop = { x: number; y: number; s: number }; // fractions of the 2000×2000 source, a square
export const BUBBLE_ART: Record<BubbleId, { uri: string; crop: BubbleCrop }> = {
  physics: { uri: `${BASE}b11ea211b8ef856b_IMG-20261222-WA0442.webp`, crop: { x: 0.095, y: 0.1325, s: 0.8 } },
  chemistry: { uri: `${BASE}171011a639b059ba_IMG-20261222-WA0443.webp`, crop: { x: 0.122, y: 0.137, s: 0.756 } },
  maths: { uri: `${BASE}a9f6e90511c05d7e_IMG-20261222-WA0468.webp`, crop: { x: 0.143, y: 0.183, s: 0.714 } },
  college: { uri: `${BASE}ab805bdb0a2a9bdb_IMG-20261222-WA0441.webp`, crop: { x: 0.082, y: 0.0945, s: 0.836 } },
  botany: { uri: `${BASE}b1e5b3369fc744c6_IMG-20261222-WA0469.webp`, crop: { x: 0.139, y: 0.174, s: 0.707 } },
  // the word "Zoology" sits under the bubble: a larger square, the bubble smaller and centred
  zoology: { uri: `${BASE}44fe54dd80b3dad9_IMG-20261222-WA0438.webp`, crop: { x: 0.075, y: 0.125, s: 0.85 } },
  // kept in the map, shown nowhere (the owner removed Biology from NEET's Home)
  biology: { uri: `${BASE}9b2370e068ac1f08_IMG-20261222-WA0450.webp`, crop: { x: 0.134, y: 0.164, s: 0.732 } },
  english: { uri: `${BASE}ee625fb6254ed714_IMG-20261222-WA0473.webp`, crop: { x: 0.118, y: 0.122, s: 0.764 } },
  lr: { uri: `${BASE}334b258d5e9a3d11_IMG-20261222-WA0471.jpg`, crop: { x: 0.118, y: 0.132, s: 0.764 } }, // 1600×1600 jpg
};

// Pocket L2: the Home background, a still water-droplet world (848×1264 jpeg). Light: the owner's "light sky blue" with big
// droplets, for both exams; dark: the navy one.
const IMG = "https://static.prod-images.emergentagent.com/jobs/85b19c14-2fc7-42c1-ba50-6c9a06467db9/images/";
export const HOME_BG = {
  light: `${IMG}aa9dcb8956cab16e1b26f3176365bf60f4dd5214db4799f1d3347a457dbf74dd.jpeg`,
  dark: `${IMG}888ddc08a2384a3d2f785b1f4c2d2bac95c88ab4097f09db889cc3ca371a7ca9.jpeg`,
} as const;

/** What Home shows (and so warms at idle) for one exam: its 6 tiles and its ring bubbles. */
export function homeArt(exam: "JEE" | "NEET"): string[] {
  const tiles: ArtId[] = exam === "JEE" ? ["physics", "chemistry", "mathematics", "english", "lr", "colleges"] : ["botany", "zoology", "physics", "chemistry", "colleges", "profile"];
  const rings: BubbleId[] = exam === "JEE" ? ["college", "physics", "chemistry", "maths", "english", "lr"] : ["college", "physics", "chemistry", "botany", "zoology"];
  return [...tiles.map((t) => SUBJECT_ART[t].uri), ...rings.map((b) => BUBBLE_ART[b].uri)];
}
