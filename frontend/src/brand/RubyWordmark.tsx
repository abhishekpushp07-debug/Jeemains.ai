// Phase 75: the owner's ruby "Witcards" lettering, cut out of his art (no redrawing), for our glass screens.
// Two exports: "header" (36 pt tall, 1x/2x/3x) and "large" (304 pt wide, 1x/2x/3x; splash, chooser, sign-in).
import { Image, Platform, type ImageStyle, type StyleProp } from "react-native";

/** Width : height of the cut-out (letters + swoosh). */
export const WORDMARK_ASPECT = 1264 / 424;
// Phones pick the 1x/2x/3x file for their screen. The web serves the sharp copies from public/brand (3x header, 2x
// large; the large one is also the HTML splash's word, so it is already cached).
const WEB = Platform.OS === "web";
const HEADER = WEB ? { uri: "/brand/wordmark-header.png" } : require("../../assets/images/brand/wordmark-header.png");
const LARGE = WEB ? { uri: "/brand/wordmark.png" } : require("../../assets/images/brand/wordmark.png");

export function RubyWordmark({ height, testID, style }: { height: number; testID?: string; style?: StyleProp<ImageStyle> }) {
  return (
    <Image testID={testID} source={height <= 40 ? HEADER : LARGE} accessibilityIgnoresInvertColors fadeDuration={0}
      style={[{ width: height * WORDMARK_ASPECT, height }, style]} resizeMode="contain" />
  );
}
