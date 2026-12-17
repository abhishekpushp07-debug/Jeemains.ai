import React from "react";
import { ARENA, arenaAllowsRoute, arenaAllowsTab } from "./arenaMode";
import { guestAllowsRoute, guestAllowsTab, useGuestMode } from "./guestMode";

// In the browser arena (Rapid Fire only) a screen outside Rapid Fire is never even mounted, so it draws and reads
// nothing, while the guard in app/_layout.tsx sends the student to the lobby (testing agent, iteration 193: a typed
// /api/arena/(tabs) or /api/arena/live used to mount Home or Live for a moment and read the website). The same holds for
// a Rapid Fire guest anywhere (src/guestMode.ts). For everyone else every screen is mounted exactly as before.
type Layout = (p: { route: { name: string }; children: React.ReactElement }) => React.ReactElement;
type Allows = (name: string) => boolean;
// A navigator calls its screen layout as a plain function inside its own render, so the guest hook lives in a component
// of its own (a hook in the layout itself would join the navigator's hooks and break when a screen is added).
function ScreenGate({ name, arenaAllows, guestAllows, children }: { name: string; arenaAllows: Allows; guestAllows: Allows; children: React.ReactElement }) {
  const guest = useGuestMode();
  return (ARENA && !arenaAllows(name)) || (guest && !guestAllows(name)) ? <></> : children;
}
const gate = (arenaAllows: Allows, guestAllows: Allows): Layout => function ArenaScreenGate({ route, children }) {
  return <ScreenGate name={route.name} arenaAllows={arenaAllows} guestAllows={guestAllows}>{children}</ScreenGate>;
};
export const arenaScreenLayout: Layout = gate(arenaAllowsRoute, guestAllowsRoute);
// The browser arena mounts Rapid Fire's tab only; a guest in the app also Rank's (src/guestMode.ts).
export const arenaTabLayout: Layout = gate(arenaAllowsTab, guestAllowsTab);
