// What goes out when a Rank card is shared: the card's photo (see src/shareCard.ts) with a short caption and the student's
// own link. `fallback` is the full text, used where a photo cannot be made (an older app build, a browser without sharing).
import type { CardShare } from "@/src/jl/shareCard";
import { fmtRange, RankResult, Seat } from "./api";
import { TAG } from "./tones";
import type { Saved } from "./shortlist";

const ESTIMATE = "2026 ke data par estimate, guarantee nahi.";
const invite = (link: string) => `Apna rank aur college free mein dekho 👉 ${link}`;
const pctText = (r: RankResult) =>
  r.percentile[0] === r.percentile[1] ? r.percentile[0].toFixed(2) : `${r.percentile[0].toFixed(2)} – ${r.percentile[1].toFixed(2)}`;

/** Caption = headline lines + the invite; fallback = every line + the invite. */
const pack = (filename: string, head: string[], rest: string[], link: string): CardShare => ({
  filename, caption: [...head, "", invite(link)].join("\n"), fallback: [...head, ...rest, "", invite(link)].join("\n"),
});

export function shareJee(r: RankResult, seats: Seat[], link: string): CardShare {
  const rest = ["", `Expected percentile: ${pctText(r)}`];
  if (r.cat_rank) rest.push(`Expected ${r.cat_rank.label}: ${fmtRange(r.cat_rank.range)}`);
  if (r.pwd_rank) rest.push(`Expected ${r.pwd_rank.label}: ${fmtRange(r.pwd_rank.range)}`);
  if (seats.length) {
    rest.push("", "Top college-branch (2026 cutoff):");
    seats.slice(0, 5).forEach((s, i) => rest.push(`${i + 1}. ${s.college} · ${s.branch}${s.tag ? ` (${TAG[s.tag].label})` : ""}`));
  }
  rest.push("", ESTIMATE);
  return pack("WitCards-Rank-Card.png", ["🎯 Mera Wit Cards Rank Card · JEE Main 2026", r.summary, `Expected rank (CRL): ${fmtRange(r.crl)}`], rest, link);
}

export function shareShortlist(list: Saved[], link: string): CardShare {
  const rest = [""];
  list.forEach((s, i) => rest.push(`${i + 1}. ${s.title} · ${s.sub}${s.tag ? ` (${TAG[s.tag].label})` : ""}`, `   ${s.line}`));
  return pack("WitCards-Shortlist.png", ["⭐ Meri college shortlist (Wit Cards)", `${list.length} colleges, 2026 cutoff ke saath`], rest, link);
}

/** JEE Advanced / WBJEE: the rank card's lines (every rank list the student is on). */
