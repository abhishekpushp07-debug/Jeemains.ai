// Witcircle part 7: the owner's Witcircle logo (11 Dec 2026): the plum square with the gold "W" and white "it", and
// "Circle / JEE and NEET" beside it (made from the owner's picture by plan/witcircle/part7/logo/make_logo.py). Shown in
// BrandMark's place only while the owner has "brand" on; JEELIVE's own mark otherwise. Inked for the light canvas.
import React from "react";
import { Image, StyleSheet, View } from "react-native";

const LOGO = require("../../assets/images/witcircle-logo.png");
const ASPECT = 335 / 168;

export function WitcircleMark({ testID = "brand-mark", height = 56 }: { testID?: string; height?: number }) {
  return (
    <View testID={testID} style={[st.row, { height }]} accessibilityLabel="Witcircle, JEE and NEET" accessibilityRole="image">
      <Image testID={`${testID}-witcircle`} source={LOGO} resizeMode="contain" style={{ height, width: Math.round(height * ASPECT) }} />
    </View>
  );
}

const st = StyleSheet.create({ row: { flexDirection: "row", alignItems: "center", flexShrink: 1 } });
