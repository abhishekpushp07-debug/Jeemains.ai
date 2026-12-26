// Phase 106 part 2: on the web, expo-linear-gradient measures every gradient after it mounts (onLayout: a forced layout
// plus a second render) only to work out the CSS angle. When the gradient runs straight down or across, that angle
// doesn't depend on the size. Those gradients get the same CSS background at once, with no measuring. Diagonal ones
// keep the original component. Same pixels.
import { LinearGradient as ExpoLinearGradient, type LinearGradientProps } from "expo-linear-gradient";
import { getLinearGradientBackgroundImage } from "expo-linear-gradient/build/NativeLinearGradient.web";
import { View } from "react-native";

type P = LinearGradientProps["start"];
const pt = (p: P): [number, number] | undefined => (!p ? undefined : Array.isArray(p) ? (p as [number, number]) : [(p as { x: number }).x, (p as { y: number }).y]);

export function LinearGradient(props: LinearGradientProps) {
  const { colors, locations, start, end, dither: _dither, ...rest } = props;
  const s = pt(start), e = pt(end);
  const sx = s?.[0] ?? 0, sy = s?.[1] ?? 0, ex = e?.[0] ?? 0, ey = e?.[1] ?? 1;
  if (sx !== ex && sy !== ey) return <ExpoLinearGradient {...props} />;
  const locs = locations && colors.length !== locations.length ? locations.slice(0, colors.length) : locations;
  const backgroundImage: string = getLinearGradientBackgroundImage(colors, locs, s, e, 1, 1);
  return <View {...rest} style={[rest.style, { backgroundImage } as object]} />;
}
