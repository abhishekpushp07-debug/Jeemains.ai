import React from "react";
import { StyleSheet, View } from "react-native";
import { SvgXml } from "react-native-svg";
import { BRAND_LOGO_XML } from "@/src/assets/brandLogo";
import { colors, logoInk } from "@/src/theme";
import { useWcSwitches } from "@/src/witcircle/exam";
import { WitcircleMark } from "@/src/witcircle/WitcircleMark";

// The website's original emblem and wordmark, inked for the light canvas.
const LIGHT_LOGO = Object.entries(logoInk).reduce((xml, [from, to]) => xml.split(from).join(to),
  BRAND_LOGO_XML.replace(/#FAF7F5/g, colors.onSurface).replace(/#FF6974/g, colors.brandText));

export function BrandMark({ testID = "brand-mark", height = 56 }: { testID?: string; height?: number }) {
  // Witcircle part 7: the placeholder Witcircle mark while the owner has "brand" on.
  if (useWcSwitches().brand) return <WitcircleMark testID={testID} height={height} />;
  return <View testID={testID} style={[styles.logo, { height, width: height * 2.5 }]} accessibilityLabel="JEELIVE.AI — Score 200+ with AI" accessibilityRole="image">
    <View testID={`${testID}-original-loaded`} style={StyleSheet.absoluteFill}><SvgXml xml={LIGHT_LOGO} width="100%" height="100%" /></View>
  </View>;
}
const styles = StyleSheet.create({ logo: { flexShrink: 1 } });
