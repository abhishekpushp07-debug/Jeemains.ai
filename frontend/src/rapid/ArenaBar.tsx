// The arena's own bar (Phase 23, pocket A): the old app's illustrated bar — HOME, TROPHY, the raised winged diamond
// ARENA, GANG, STORE — ported in src/jl/rapid/ArenaBar.tsx. The app's tab bar draws it while the Quiz tab is open;
// HOME goes back to Wit Cards' Home (REQ-576).
import { ArenaBar as Bar } from "@/src/jl/rapid/ArenaBar";
import { ScreenMotion } from "@/src/jl/motion";
import { PaletteContext, rapidColors } from "@/src/jl/theme";

export function ArenaBar({ onHome }: { onHome: () => void }) {
  return <ScreenMotion><PaletteContext.Provider value={rapidColors}><Bar onHome={onHome} /></PaletteContext.Provider></ScreenMotion>;
}
