// Phase 94a (REQ-9401) / Phase 95 (REQ-9502/9505/9513): who may open the Match routes (/match, /match/play, deep
// links witcards://match?... and web /match?...). A dev preview with EXPO_PUBLIC_DEV_ROUTES=1 (the /design-lab gate:
// never in a production build, where __DEV__ is false); otherwise ONLY the server switch features.portal[exam]
// (src/match/state/portal - "on", or "resting" with the switch cached on, so offline practice still opens). Anything
// else is sent Home. (The 94a stored `match.enabled` flag is gone: production reaches Match only through the server.)
import { Redirect } from "expo-router";

import { DEV_ROUTES } from "@/app/design-lab";
import { usePortal } from "@/src/match/state/portal";
import { usePrefs } from "@/src/prefs/PrefsProvider";

export function useMatchGate(): "on" | "off" | "wait" {
  const exam = usePrefs().exam === "NEET" ? "NEET" : "JEE";
  const p = usePortal(exam);
  if (DEV_ROUTES) return "on";
  if (!p.ready) return "wait";
  return p.state === "off" ? "off" : "on";
}

export function MatchGate({ children }: { children: React.ReactNode }) {
  const gate = useMatchGate();
  if (gate === "wait") return null;
  if (gate === "off") return <Redirect href="/" />;
  return <>{children}</>;
}
