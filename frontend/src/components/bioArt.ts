import ART from "./bioArt.json";

// The NEET figure cards' professional pictures (plan/witcircle/v6/part3/tools/bio_art.py; freely licensed, credited
// under each picture). The letters are drawn over them by BiologyDiagram.tsx, exactly where bioArt.json says.
export type ArtLabel = { at: [number, number]; to: [number, number] };
export type ArtSpec = { box: [number, number, number, number]; r: number; title: string; note: string; credit: string; parts: Record<string, string>; labels: Record<string, ArtLabel>; image: string; px: [number, number] };
export const BIO_ART = ART as unknown as Record<string, ArtSpec>;
export const BIO_IMAGES: Record<string, number> = {
  heart: require("../../assets/images/bio/heart.webp"),
  nephron: require("../../assets/images/bio/nephron.webp"),
  flower: require("../../assets/images/bio/flower.webp"),
};
