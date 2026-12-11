import React from "react";
import { StyleSheet } from "react-native";
import { BiologyDiagram, Diagram as BioDiagramSpec } from "@/src/components/BiologyDiagram";
import { ScientificDiagram, ScientificDiagramSpec } from "./ScientificDiagram";
import { T } from "./ui";
import { PictureDiagram, PictureSpec } from "@/src/components/CardPicture";
export type RapidDiagramSpec = BioDiagramSpec | ScientificDiagramSpec | PictureSpec;
/** Options two by two only beside a labelled figure (part names); a question's own printed figure keeps one per row. */
export const twoByTwo = (d?: RapidDiagramSpec | null) => !!d && (d.kind !== "picture" || !!(d as PictureSpec).target);
// A figure card's four options sit two by two (they are part names), so picture and options fit a 340 x 720 screen
// together (iteration 211); every other card keeps one option per row.
export const figureOptions = StyleSheet.create({ grid: { flexDirection: "row", flexWrap: "wrap" }, half: { flexBasis: "46%", flexGrow: 1 }, text: { paddingVertical: 8 } });
export function RapidDiagram({ diagram, testID = "rf-scientific-diagram", ...props }: { diagram?: RapidDiagramSpec | null; testID?: string; compact?: boolean; height?: number }) {
  if (!diagram) return null;
  if (diagram.kind === "picture") return <PictureDiagram diagram={diagram as PictureSpec} testID={testID} />;
  if (["ydse", "ellipse", "charged_ring"].includes(diagram.kind)) return <ScientificDiagram spec={diagram as ScientificDiagramSpec} testID={testID} />;
  if (["plant_cell", "animal_cell", "neuron", "human_heart", "heart", "flower", "dna", "chloroplast", "mitochondrion", "nephron", "leaf_section"].includes(diagram.kind)) return <BiologyDiagram diagram={diagram as BioDiagramSpec} testID={testID} {...props} />;
  return <T testID={`${testID}-unavailable`}>This diagram cannot be displayed. Please exit and choose another round.</T>;
}