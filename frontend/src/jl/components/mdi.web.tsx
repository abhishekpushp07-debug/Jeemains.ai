// Phase 106 part 2 / 113b: on the web the icon set (the subset font, 13 KB woff2, and its glyph map) loads as its own chunk -
// on idle a few seconds after launch (root layout), or when an icon first needs it. Until then an icon is an empty box.
import { createElement, useEffect, useState } from "react";
import { View } from "react-native";

type MdiProps = { name: string; size?: number; color?: string; style?: unknown };

type C = (p: MdiProps) => React.ReactElement;
let Comp: C | null = null;
let loading: Promise<void> | null = null;
export function loadMdi() {
  return (loading ??= import("./MdiFont").then((m) => { Comp = m.MdiFont as unknown as C; }).catch(() => { loading = null; }));
}

export function Mdi(props: MdiProps) {
  const [, setOn] = useState(!!Comp);
  useEffect(() => { if (!Comp) void loadMdi().then(() => setOn(true)); }, []);
  if (Comp) return createElement(Comp, props);
  const size = props.size ?? 12;
  return <View style={[{ width: size, height: size * 1.2 }, props.style as object]} />;
}
