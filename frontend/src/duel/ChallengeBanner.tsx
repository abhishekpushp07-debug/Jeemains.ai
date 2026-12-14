// The challenge banner (Phase 15 rules, Phase 24 look): while signed in, the inbox is read every 8 s (only while the
// app is in front); the newest challenge shows as the reference app's own banner (Accept / Decline, the countdown),
// and a room you are in that has started opens its match (unless you are already on a Rapid Fire screen).
import { usePathname, useRouter } from "expo-router";
import { useEffect, useRef } from "react";
import { AppState } from "react-native";

import { useAccount } from "@/src/account/AccountProvider";
import { useWho } from "@/src/duel/api";
import { useAuth } from "@/src/jl/auth";
import { ScreenMotion } from "@/src/jl/motion";
import { ChallengeBanner as Banner } from "@/src/jl/rapid/ChallengeBanner";
import { refreshInbox } from "@/src/jl/rapid/social";
import { PaletteContext, rapidColors } from "@/src/jl/theme";

export function ChallengeBanner() {
  const router = useRouter();
  const path = usePathname();
  const who = useWho();
  const { account } = useAccount();
  const uid = useAuth().user?.id || "";
  const opened = useRef<string | null>(null);
  const pathRef = useRef(path);
  pathRef.current = path;

  useEffect(() => {
    if (!uid) return; // Phase 37a: guests get friend challenges too
    let stop = false;
    const look = () => {
      if (AppState.currentState !== "active") return;
      void refreshInbox(uid).then((r: any) => {
        if (stop || !r?.started) return;
        if (opened.current !== r.started.duel_id && !pathRef.current.startsWith("/rapid/")) {
          opened.current = r.started.duel_id;
          router.push({ pathname: "/rapid/duel", params: { id: r.started.duel_id } });
        }
      }).catch(() => {});
    };
    look();
    const t = setInterval(look, 8000);
    return () => { stop = true; clearInterval(t); };
  }, [account?.name, who.token, uid]); // eslint-disable-line react-hooks/exhaustive-deps

  if (!uid) return null;
  return <ScreenMotion><PaletteContext.Provider value={rapidColors}><Banner floating /></PaletteContext.Provider></ScreenMotion>;
}
