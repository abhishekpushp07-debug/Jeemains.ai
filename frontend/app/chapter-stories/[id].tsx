// Phase 34f: a chapter's topic stories, full screen over the chapter page (src/chapterstories). `sub` opens that topic
// (else the first topic with unseen cards); `card` opens that card (else the topic's first unseen one). Closing goes
// back to the chapter page, where the rail is still at the same spot.
import { useLocalSearchParams, useRouter } from "expo-router";
import { PressClassic } from "@/src/glass/Glass";
import React, { useCallback, useEffect, useMemo, useState } from "react";

import { ChapterViewer } from "@/src/chapterstories/ChapterViewer";
import { loadPack, peekPack, ringsOf, type Pack } from "@/src/chapterstories/model";
import { encodePicks, uuid } from "@/src/rapid/api";
import { useMarks } from "@/src/witcards/data";

export default function ChapterStoriesScreen() {
  const { id, sub, card: askedCard } = useLocalSearchParams<{ id: string; sub?: string; card?: string }>();
  const router = useRouter();
  const { seen } = useMarks();
  const [pack, setPack] = useState<Pack | null | undefined>(() => peekPack(String(id)) ?? undefined);
  useEffect(() => { if (pack === undefined) void loadPack(String(id)).then(setPack); }, [id, pack]);
  const close = useCallback(() => { if (router.canGoBack()) router.back(); else router.replace({ pathname: "/chapter/[id]", params: { id: String(id) } }); }, [router, id]);
  // The opening place is decided once, from the marks as they were when the story opened.
  const [opened] = useState(() => seen);
  const rings = useMemo(() => (pack ? ringsOf(pack.chapter, pack.cards).filter((r) => r.cards.length) : []), [pack]);
  // iteration 97: a retired card id (kept as an alias of the card that replaced it) opens that live card
  const card = useMemo(() => {
    if (!askedCard || !pack) return askedCard;
    const hit = pack.cards.find((c) => c.id === askedCard || ((c as { aliases?: string[] }).aliases ?? []).includes(askedCard));
    return hit?.id ?? askedCard;
  }, [askedCard, pack]);
  const start = useMemo(() => {
    // iteration 93: ?card= alone opens the topic that holds that card
    const k = sub ? rings.findIndex((r) => r.key === sub)
      : card && rings.some((r) => r.cards.some((c) => c.id === card)) ? rings.findIndex((r) => r.cards.some((c) => c.id === card))
      : rings.findIndex((r) => r.cards.some((c) => !opened.includes(c.id)));
    return Math.max(0, k);
  }, [rings, sub, card, opened]);
  const startCard = useMemo(() => {
    const r = rings[start];
    if (!r) return 0;
    const at = card ? r.cards.findIndex((c) => c.id === card) : r.cards.findIndex((c) => !opened.includes(c.id));
    return Math.max(0, at);
  }, [rings, start, card, opened]);
  useEffect(() => { if (pack === null || (pack && !rings.length)) close(); }, [pack, rings.length, close]);
  if (!pack || !rings.length) return null;
  const exam = pack.chapter.id.startsWith("neet-") ? "NEET" : "JEE";
  const rapid = () => router.replace({ pathname: "/rapid/session", params: { exam, picks: encodePicks([{ subject: pack.chapter.subject, chapter: pack.chapter.id }]), n: "30", r: uuid() } });
  const next = () => { if (pack.next) router.replace({ pathname: "/chapter/[id]", params: { id: pack.next.id } }); };
  return <PressClassic.Provider value><ChapterViewer pack={pack} rings={rings} start={start} startCard={startCard} onClose={close} onRapid={rapid} onNext={next} /></PressClassic.Provider>;
}
