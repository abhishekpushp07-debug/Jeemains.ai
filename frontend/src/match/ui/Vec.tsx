// v4.1: a combining vector arrow (U+20D7) after a letter is drawn as a small "→" absolutely placed above that letter.
// Geist has no U+20D7, so the browser/OS used a fallback font for the mark alone and it landed as a tilde-like smudge
// on the bold face ("ãstone"). The content string is unchanged; only its drawing.
import { Platform, StyleSheet, Text, View, type StyleProp, type TextStyle } from "react-native";

const VEC = /(\P{M}\u20D7)/u, NARROW = /^[IiljJ1tf|!]$/;

export function VecText({ text, style, size, testID }: { text: string; style: StyleProp<TextStyle>; size: number; testID?: string }) {
  if (!text.includes("\u20D7")) return <Text testID={testID} numberOfLines={1} allowFontScaling={false} android_hyphenationFrequency="none" textBreakStrategy="simple" style={style}>{text}</Text>;
  // 94c (a): a narrow letter (I, l, 1 ...) gets a shorter arrow, lifted clear of a neighbouring parenthesis - "(I⃗)" never reads "(Ĩ)"
  const arrow = (narrow: boolean) => [style, { position: "absolute", left: -size, right: -size, top: -size * (narrow ? 0.5 : 0.44), fontSize: size * (narrow ? 0.46 : 0.6), lineHeight: size, letterSpacing: 0, textAlign: "center", transform: [{ translateX: size * (narrow ? 0.02 : 0.06) }] }] as StyleProp<TextStyle>;
  return (
    <View testID={testID} style={styles.row}>
      {text.split(VEC).filter(Boolean).map((part, i) => part.endsWith("\u20D7")
        ? <View key={i} testID={testID ? `${testID}-vec` : "match-vec"}><Text allowFontScaling={false} style={style}>{[...part][0]}</Text><Text allowFontScaling={false} style={arrow(NARROW.test([...part][0]))}>→</Text></View>
        : <Text key={i} allowFontScaling={false} numberOfLines={1} style={[style, PRE]}>{part}</Text>)}
    </View>
  );
}

const PRE = Platform.select<TextStyle>({ web: { whiteSpace: "pre" } as TextStyle, default: {} }); // v4.2: a space next to a vector part is kept ("0/2 I⃗ = Δp⃗")
const styles = StyleSheet.create({ row: { flexDirection: "row", justifyContent: "center", alignItems: "flex-end" } });
