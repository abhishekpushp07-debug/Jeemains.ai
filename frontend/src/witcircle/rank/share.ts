// What goes out when NEET's Rank Card is shared: the card's photo with a short caption and the student's own link, and
// every year's line where a photo cannot be made (src/shareCard.ts puts the app's own name in).
import type { CardShare } from "@/src/shareCard";
import { fmt } from "@/src/rank/api";
import { NeetEstimate, NeetYear, pctText, spanText } from "./api";

const NOTE = "NTA ke official numbers se andaaza, guarantee nahi.";
const invite = (link: string) => `Apna rank aur college free mein dekho 👉 ${link}`;

const yearLine = (d: NeetEstimate, x: NeetYear) => `${x.year}: ${!x.ok ? x.why
  : d.mode === "rank" ? `${spanText(x.marks!)} marks`
  : d.mode === "percentile" ? `rank ≤ ${fmt(x.rank!.mid)}`
  : `rank ${spanText(x.rank!)} · ${pctText(x.percentile!)} percentile`}`;

export function shareNeet(d: NeetEstimate, y: NeetYear, link: string): CardShare {
  const top = `🎯 Mera JEELIVE.AI NEET Rank Card · NEET (UG) ${y.year}`;
  const head = d.mode === "rank"
    ? [top, `All India Rank ${fmt(d.value)} ke liye`, `Marks chahiye: ${spanText(y.marks!)} / 720`]
    : [top, d.mode === "marks" ? `${d.value} / 720 marks` : `${d.value} percentile`,
      `Expected All India Rank: ${d.mode === "percentile" ? `≤ ${fmt(y.rank!.mid)}` : spanText(y.rank!)}`];
  const rest = ["", "Saal ke hisaab se:", ...d.years.map(x => yearLine(d, x)), "", NOTE];
  return { filename: "JEELIVE-NEET-Rank-Card.png", caption: [...head, "", invite(link)].join("\n"), fallback: [...head, ...rest, "", invite(link)].join("\n") };
}
