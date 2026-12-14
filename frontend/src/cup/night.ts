// Cup Night state for the page and the arena banner: polls /cups/night and ticks a server-synced clock each second.
import { useEffect, useRef, useState } from "react";

import { countdown, Night } from "@/src/cup/api";
import { useWho } from "@/src/duel/api";
import { rf } from "@/src/rapid/api";

export function useNight(exam: string, every = 2000) {
  const who = useWho();
  const [n, setN] = useState<Night | null>(null);
  const [now, setNow] = useState(Date.now() / 1000);
  const skew = useRef(0);
  const apply = (v: Night) => { skew.current = v.now - Date.now() / 1000; setN(v); };
  useEffect(() => {
    if (!who.token && !who.guestId) return;
    let stop = false;
    const look = () => void rf<Night>(`/cups/night?exam=${exam}`, who).then((v) => { if (!stop) apply(v); }).catch(() => {});
    look();
    const t = setInterval(look, every);
    const c = setInterval(() => setNow(Date.now() / 1000 + skew.current), 1000);
    return () => { stop = true; clearInterval(t); clearInterval(c); };
  }, [exam, who.token, who.guestId]); // eslint-disable-line react-hooks/exhaustive-deps
  return { n, now, apply };
}

export function headline(n: Night, now: number): { title: string; clock: string | null } {
  if (n.status === "seating") return { title: "DRAWING THE CUPS", clock: null };
  if (n.status === "seated" || now >= n.start_ts) {
    if (n.cups.some((c) => c.status === "live") || n.status !== "seated") return { title: "LIVE NOW", clock: null };
    return { title: "NEXT CUP NIGHT IN", clock: countdown(n.next_ts - now) };
  }
  if (now < n.doors_ts) return { title: "DOORS OPEN IN", clock: countdown(n.doors_ts - now) };
  return { title: "STARTS IN", clock: countdown(n.start_ts - now) };
}
