// The 7:55 pm Cup Night reminder (REQ-396), in-app only. Phase 25: drawn in the old app's own look
// (src/jl/rapid/NightReminder.tsx, "CUP NIGHT · {time}" / "Your seat is ready!"), over every screen but a match.
import { usePathname } from "expo-router";

import { ScreenMotion } from "@/src/jl/motion";
import { NightReminder as Reminder } from "@/src/jl/rapid/NightReminder";
import { PaletteContext, rapidColors } from "@/src/jl/theme";

export function NightReminder() {
  const path = usePathname();
  if (path.startsWith("/rapid/")) return null;
  return <ScreenMotion><PaletteContext.Provider value={rapidColors}><Reminder floating /></PaletteContext.Provider></ScreenMotion>;
}
