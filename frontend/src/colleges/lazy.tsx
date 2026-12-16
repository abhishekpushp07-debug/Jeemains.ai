// Phase 43c (REQ-1087): the Colleges routes' lazy loader. One import() of "./screens" = one chunk for all of them.
import React, { ComponentType, Suspense } from "react";
import { View } from "react-native";
import { CollegesBoundary } from "@/src/colleges/ErrorBoundary";

type Screens = typeof import("@/src/colleges/screens");
let chunk: Promise<Screens> | null = null;
/** Starts (once) loading the Colleges chunk; safe to call early, e.g. when Home is idle. */
export const loadColleges = () => (chunk ??= import("@/src/colleges/screens"));

/** A route component that renders `name` from the Colleges chunk, with an empty page (the app background) while it loads. */
export function lazyScreen<K extends keyof Screens>(name: K) {
  const Lazy = React.lazy(() => loadColleges().then((m) => ({ default: m[name] as unknown as ComponentType<any> })));
  return function LazyRoute(props: any) {
    return <CollegesBoundary where={String(name)} screen><Suspense fallback={<Blank />}><Lazy {...props} /></Suspense></CollegesBoundary>;  // Phase 49 (REQ-1160)
  };
}

function Blank() {
  return <View testID="colleges-loading" style={{ flex: 1 }} />; // the app's own background shows through, no flash
}
