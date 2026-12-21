// Phase 94a (REQ-9401): Match is not for students yet. Its routes open only with EXPO_PUBLIC_DEV_ROUTES=1 in a dev
// preview (the /design-lab gate: never in a production build, where __DEV__ is false) or with the `match.enabled` flag
// on (off by default; a stored true / "1"). Anything else is sent Home.
import { Redirect } from "expo-router";
import { useEffect, useState } from "react";

import { DEV_ROUTES } from "@/app/design-lab";
import { storage } from "@/src/utils/storage";

export const MATCH_FLAG_KEY = "match.enabled";

export function useMatchGate(): "on" | "off" | "wait" {
  const [gate, setGate] = useState<"on" | "off" | "wait">(DEV_ROUTES ? "on" : "wait");
  useEffect(() => {
    if (DEV_ROUTES) return;
    let live = true;
    void storage.getItem<string | boolean>(MATCH_FLAG_KEY, false).then((v) => { if (live) setGate(v === true || v === "1" || v === "true" ? "on" : "off"); });
    return () => { live = false; };
  }, []);
  return gate;
}

export function MatchGate({ children }: { children: React.ReactNode }) {
  const gate = useMatchGate();
  if (gate === "wait") return null;
  if (gate === "off") return <Redirect href="/" />;
  return <>{children}</>;
}
