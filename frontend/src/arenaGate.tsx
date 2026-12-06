import React from "react";
import { ARENA, arenaAllowsRoute, arenaAllowsTab } from "./arenaMode";

// In the browser arena (Rapid Fire only) a screen outside Rapid Fire is never even mounted, so it draws and reads
// nothing, while the guard in app/_layout.tsx sends the student to the lobby (testing agent, iteration 193: a typed
// /api/arena/(tabs) or /api/arena/live used to mount Home or Live for a moment and read the website). Outside the
// arena these are undefined: the app's navigators are exactly as before.
type Layout = (p: { route: { name: string }; children: React.ReactElement }) => React.ReactElement;
const gate = (allows: (name: string) => boolean): Layout => function ArenaScreenGate({ route, children }) {
  return allows(route.name) ? children : <></>;
};
export const arenaScreenLayout: Layout | undefined = ARENA ? gate(arenaAllowsRoute) : undefined;
export const arenaTabLayout: Layout | undefined = ARENA ? gate(arenaAllowsTab) : undefined;
