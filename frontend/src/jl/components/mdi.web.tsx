// Phase 106 part 2: on the web the material icon set (its 181 KB glyph map) was in the shared startup chunk although
// only Rapid Fire / Rank draw it. It now loads as its own chunk: on idle a few seconds after launch (root layout), or
// when an icon first needs it. Until then an icon is an empty box of the same size, so the layout doesn't move.
import type MaterialDesignIcons from "@react-native-vector-icons/material-design-icons";
import { createElement, useEffect, useState } from "react";
import { View } from "react-native";

type C = typeof MaterialDesignIcons;
let Comp: C | null = null;
let loading: Promise<void> | null = null;
export function loadMdi() {
  return (loading ??= import("@react-native-vector-icons/material-design-icons").then((m) => { Comp = m.default; }).catch(() => { loading = null; }));
}

export function Mdi(props: React.ComponentProps<C>) {
  const [, setOn] = useState(!!Comp);
  useEffect(() => { if (!Comp) void loadMdi().then(() => setOn(true)); }, []);
  if (Comp) return createElement(Comp, props);
  const size = props.size ?? 12;
  return <View style={[{ width: size, height: size * 1.2 }, props.style as object]} />;
}
