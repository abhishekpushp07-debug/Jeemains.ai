import React, { useCallback, useEffect, useRef, useState } from "react";
import { LayoutChangeEvent, StyleSheet, useWindowDimensions } from "react-native";
import { BiologyDiagram, Diagram as BioDiagramSpec } from "@/src/components/BiologyDiagram";
import { ScientificDiagram, ScientificDiagramSpec } from "./ScientificDiagram";
import { T } from "./ui";
import { PictureDiagram, PictureSpec } from "@/src/components/CardPicture";
export type RapidDiagramSpec = BioDiagramSpec | ScientificDiagramSpec | PictureSpec;
/** Options two by two beside a labelled figure (part names), and beside any V8 picture when every option is short
 * (letters, an organism's name), so the picture and all four options fit a 340 x 720 screen (iteration 213); a
 * question's own figure with long options keeps one per row. */
export const SHORT_OPTION = 20;
export const twoByTwo = (d?: RapidDiagramSpec | null, options?: string[] | null) => !!d && (d.kind !== "picture" || !!(d as PictureSpec).target
  || (!!options?.length && options.every((o) => String(o).length <= SHORT_OPTION)));
// A figure card's four options sit two by two (they are part names), so picture and options fit a 340 x 720 screen
// together (iteration 211); every other card keeps one option per row.
const CELL_CHROME = 48; // a grid cell around its text: padding 10 + 10, the letter's 16 px slot (the tick takes it on reveal), its gap 8, borders 4
// Figtree ExtraBold advance widths (per 1000 em) for " " to "~", read from the app's own font file: the heaviest face,
// so a word that fits by this table fits in every weight; other characters (arrows, Greek, maths) are drawn by a fallback face: a full em
const WIDTH = [234,319,454,632,550,825,649,266,396,396,491,636,272,404,267,452,652,426,588,561,639,584,586,564,611,586,324,326,636,636,636,518,993,
  732,613,727,705,587,559,735,749,297,570,692,545,863,773,792,614,793,654,603,599,702,736,996,709,666,628,353,452,353,595,432,283,540,600,548,600,
  560,404,608,575,276,301,562,258,881,573,582,605,598,398,479,414,573,573,859,564,599,471,398,256,398,713];
const wordWidth = (w: string, size: number) =>
  ([...w].reduce((sum, ch) => { const c = ch.charCodeAt(0); return sum + (c >= 32 && c <= 126 ? WIDTH[c - 32] : 1000); }, 0) / 1000) * size * 1.04; // 4% spare
/** The 2×2 grid only when the longest word fits its cell in the measured options box (font 14, else 12);
 * otherwise one option per row, so no word is broken mid-word on a small phone. */
export function useOptionGrid(diagram?: RapidDiagramSpec | null, options?: string[] | null) {
  const [box, setBox] = useState(0);
  const screen = useWindowDimensions();
  const opts = options || [];
  const textW = ((box || screen.width - 64) - 8) / 2 - CELL_CHROME;
  const words = opts.flatMap((o) => String(o).split(/\s+/));
  const fits = (size: number) => words.every((w) => wordWidth(w, size) <= textW);
  const grid = twoByTwo(diagram, opts) && fits(12);
  return { grid, size: grid ? (fits(14) ? 14 : 12) : 16, onLayout: (e: LayoutChangeEvent) => setBox(e.nativeEvent.layout.width) };
}
export const figureOptions = StyleSheet.create({
  grid: { flexDirection: "row", flexWrap: "wrap" }, half: { flexBasis: "46%", flexGrow: 1, paddingHorizontal: 10 }, text: { paddingVertical: 8 },
  mark: { width: 16, alignItems: "center" }, // a grid cell's letter slot: on reveal the tick or cross takes the letter's place, over no text
  slot: { width: 20, alignItems: "center" }, // one option per row: the tick's place is kept, so the text does not reflow on reveal
});
/** A long question (statements to judge, lists to match, a long text): its picture shows small (CardPicture's chip). */
const LONG_PROMPT = /\bList[- ]?(I|1)\b|\bstatements?\b|\(i\)|\(ii\)|\bAssertion\b|\bcolumn\b/i;
export const longCard = (prompt?: string | null, options?: string[] | null) =>
  !!prompt && (prompt.length > 170 || LONG_PROMPT.test(prompt) || !!options?.some((o) => String(o).length > 60));
/** How much height a card's picture may take so the question and all four options stay above the buttons: measured,
 * not guessed (iteration 228: fixed sizes still hid option D on some cards). The scroll area, the card and the
 * picture's own box are measured; the rest of the card is card - picture, the room is what is left. Measured once a
 * layout frame has settled (both boxes changed together), and frozen once the card is answered (the explanation may
 * then scroll). `fit` is undefined until measured, and for a card with no picture. */
export function usePictureFit(cardId: string | undefined, locked: boolean, margin = 20) {
  const view = useRef(0), card = useRef(0), pic = useRef(0), frame = useRef<number | null>(null), lockedNow = useRef(locked);
  const [fit, setFit] = useState<number | undefined>(undefined);
  lockedNow.current = locked;
  // a new card: measured again; the picture's last box height is kept, since a box of the same height fires no new
  // layout event (iteration 229: a zeroed height then left the new card unmeasured)
  useEffect(() => { setFit(undefined); update(); }, [cardId]); // eslint-disable-line react-hooks/exhaustive-deps
  useEffect(() => () => { if (frame.current !== null) cancelAnimationFrame(frame.current); }, []);
  const update = useCallback(() => {
    if (frame.current !== null) return;
    frame.current = requestAnimationFrame(() => {
      frame.current = null;
      if (lockedNow.current || !view.current || !card.current || !pic.current) return;
      const room = Math.floor(view.current - (card.current - pic.current) - margin);
      setFit((f) => (f === undefined || Math.abs(f - room) > 3 ? room : f));
    });
  }, [margin]);
  const on = (r: React.MutableRefObject<number>) => (e: LayoutChangeEvent) => { r.current = e.nativeEvent.layout.height; update(); };
  return { fit, onView: on(view), onCard: on(card), onPic: on(pic) };
}

/** `rows`: the options sit one per row (long options), so a picture takes less height and all four stay on screen;
 * `long`: a long question (longCard), its picture a small chip beside its credit; `fit`: the measured room
 * (usePictureFit), which decides the picture's size. */
export function RapidDiagram({ diagram, testID = "rf-scientific-diagram", rows, long, fit, ...props }: { diagram?: RapidDiagramSpec | null; testID?: string; compact?: boolean; height?: number; rows?: boolean; long?: boolean; fit?: number }) {
  if (!diagram) return null;
  if (diagram.kind === "picture") return <PictureDiagram diagram={diagram as PictureSpec} testID={testID} compact={props.compact} rows={rows} long={long} fit={fit} />;
  if (["ydse", "ellipse", "charged_ring"].includes(diagram.kind)) return <ScientificDiagram spec={diagram as ScientificDiagramSpec} testID={testID} />;
  if (["plant_cell", "animal_cell", "neuron", "human_heart", "heart", "flower", "dna", "chloroplast", "mitochondrion", "nephron", "leaf_section"].includes(diagram.kind)) return <BiologyDiagram diagram={diagram as BioDiagramSpec} testID={testID} {...props} />;
  return <T testID={`${testID}-unavailable`}>This diagram cannot be displayed. Please exit and choose another round.</T>;
}