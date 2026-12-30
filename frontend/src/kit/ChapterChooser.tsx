// Phase 138 (REQ-13801..13817): ONE chapter chooser for Wit Cards and Match. Subject sub-tabs (one horizontal chip row,
// 56 pt, chips 36 pt) above a virtualised Class 11 / Class 12 list. Wit Cards picks one chapter (`multi` off: a chevron and
// "n cards · read/n"); Match toggles several (`multi`: a check per row and its level badge). A chapter with nothing in it
// yet is greyed "Soon" and can't be picked. Static glass only (tint, rim, border): no live blur, no decorative motion.
// ChooserSheet shows it over a screen (the viewer's "Chapter" tab, Match's "Select chapter"): 150 ms in, opaque panel.
import { memo, type ReactNode, useEffect } from "react";
import { Modal, Pressable, ScrollView, SectionList, StyleSheet, useWindowDimensions, View } from "react-native";
import Animated, { Easing, useAnimatedStyle, useSharedValue, withTiming } from "react-native-reanimated";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { Icon, type IconName } from "@/src/icons/Icon";
import { radius, space, useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";

export type ChooserTab = { id: string; label: string; icon: IconName; badge?: number };
export type ChooserRow = { id: string; name: string; meta?: string; soon?: boolean; on?: boolean; current?: boolean };
export type ChooserSection = { title: string; data: ChooserRow[] };

type Props = {
  testID: string;
  tabs: ChooserTab[];
  tab: string;
  onTab: (id: string) => void;
  sections: ChooserSection[];
  onPick: (id: string) => void;
  multi?: boolean;
  accent: string; // the active subject's colour (check, current row rim)
  top?: ReactNode; // above the list: Wit Cards' "Continue" row, Match's count + Select all / Clear
  loading?: boolean;
  bottomPad?: number;
};

export function ChapterChooser({ testID, tabs, tab, onTab, sections, onPick, multi, accent, top, loading, bottomPad = 16 }: Props) {
  const { colors } = useTheme();
  return (
    <View testID={testID} style={styles.fill}>
      <View style={styles.tabsRow}>
      <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={styles.tabs} testID={`${testID}-tabs`}>
        {tabs.map((t) => {
          const on = t.id === tab;
          return (
            <Pressable key={t.id} testID={`${testID}-tab-${t.id}`} accessibilityRole="tab" accessibilityState={{ selected: on }} aria-selected={on} onPress={() => onTab(t.id)}
              style={[styles.tab, { borderColor: on ? accent : colors.hairline, backgroundColor: on ? colors.surfaceSecondary : colors.glassTop }]}>
              <Icon name={t.icon} size={15} color={on ? colors.text : colors.textSecondary} />
              <T variant="label" numberOfLines={1} style={{ color: on ? colors.text : colors.textSecondary }}>{t.label}</T>
              {t.badge ? <View style={[styles.badge, { backgroundColor: accent }]}><T variant="caption" style={styles.badgeT}>{String(t.badge)}</T></View> : null}
            </Pressable>
          );
        })}
      </ScrollView>
      </View>
      <SectionList
        testID={`${testID}-list`}
        sections={sections}
        keyExtractor={(r) => r.id}
        stickySectionHeadersEnabled={false}
        initialNumToRender={14}
        windowSize={7}
        keyboardShouldPersistTaps="handled"
        showsVerticalScrollIndicator={false}
        contentContainerStyle={{ paddingHorizontal: space.lg, paddingBottom: bottomPad }}
        ListHeaderComponent={top ? <View style={styles.top}>{top}</View> : undefined}
        ListEmptyComponent={<T testID={`${testID}-empty`} variant="callout" tone="secondary" style={styles.empty}>{loading ? "Chapters aa rahe hain…" : "Is subject me abhi chapters nahi hain."}</T>}
        renderSectionHeader={({ section }) => section.data.length ? <T variant="eyebrow" style={[styles.sec, { color: colors.textTertiary }]}>{section.title.toUpperCase()}</T> : null}
        renderItem={({ item, index, section }) => <Row r={item} multi={!!multi} accent={accent} first={index === 0} last={index === section.data.length - 1} onPick={onPick} testID={testID} />}
      />
    </View>
  );
}

const Row = memo(function Row({ r, multi, accent, first, last, onPick, testID }: { r: ChooserRow; multi: boolean; accent: string; first: boolean; last: boolean; onPick: (id: string) => void; testID: string }) {
  const { colors } = useTheme();
  const label = r.soon ? `${r.name}, soon` : `${r.name}${r.meta ? `, ${r.meta}` : ""}`;
  return (
    <Pressable testID={`${testID}-chapter-${r.id}`} accessibilityRole={multi ? "checkbox" : "button"} accessibilityLabel={label} accessibilityState={multi ? { checked: !!r.on, disabled: !!r.soon } : { disabled: !!r.soon, selected: !!r.current }}
      disabled={r.soon} onPress={() => onPick(r.id)}
      style={({ pressed }) => [styles.row, { backgroundColor: pressed ? colors.surfaceSecondary : colors.glassTop, borderColor: r.current ? accent : colors.hairline },
        first && styles.rowFirst, last && styles.rowLast, !last && styles.rowMid, r.soon && styles.soon]}>
      {multi ? (
        <View style={[styles.check, r.on ? { backgroundColor: accent, borderColor: accent } : { borderColor: colors.textTertiary }]}>
          {r.on ? <Icon name="check" size={13} color="#FFFFFF" strokeWidth={2.6} /> : null}
        </View>
      ) : null}
      <T variant="label" numberOfLines={2} style={[styles.name, { color: colors.text }]}>{r.name}</T>
      <T testID={`${testID}-chapter-${r.id}-meta`} variant="caption" numberOfLines={1} style={{ color: r.soon ? colors.textTertiary : colors.textSecondary }}>{r.soon ? "Soon" : r.meta ?? ""}</T>
      {!multi && !r.soon ? <Icon name="chevronRight" size={16} color={colors.textTertiary} /> : null}
    </Pressable>
  );
});

/** The chooser over a screen: a dimmed backdrop and an opaque panel from the bottom (150 ms, functional only). */
export function ChooserSheet({ open, onClose, title, testID, children, footer }: { open: boolean; onClose: () => void; title: string; testID: string; children: ReactNode; footer?: ReactNode }) {
  const { colors } = useTheme();
  const insets = useSafeAreaInsets();
  const { height } = useWindowDimensions();
  const t = useSharedValue(0);
  useEffect(() => { t.set(open ? withTiming(1, { duration: 150, easing: Easing.out(Easing.quad) }) : 0); }, [open, t]);
  const panel = useAnimatedStyle(() => ({ opacity: t.get(), transform: [{ translateY: (1 - t.get()) * 40 }] }));
  return (
    <Modal visible={open} transparent animationType="none" onRequestClose={onClose} statusBarTranslucent supportedOrientations={["portrait", "landscape"]}>
      <View style={styles.modal}>
        <Pressable testID={`${testID}-backdrop`} accessibilityLabel="Band karo" onPress={onClose} style={[StyleSheet.absoluteFill, styles.backdrop]} />
        <Animated.View testID={testID} style={[styles.panel, { backgroundColor: colors.surface, borderColor: colors.rimBright, maxHeight: height - insets.top - 24, height: Math.min(height - insets.top - 24, Math.max(420, height * 0.86)) }, panel]}>
          <View style={styles.head}>
            <T variant="headline" style={{ flex: 1, color: colors.text }} accessibilityRole="header">{title}</T>
            <Pressable testID={`${testID}-close`} accessibilityRole="button" accessibilityLabel="Band karo" onPress={onClose} hitSlop={8} style={[styles.close, { backgroundColor: colors.glassTop, borderColor: colors.hairline }]}>
              <Icon name="close" size={18} color={colors.text} />
            </Pressable>
          </View>
          <View style={styles.fill}>{children}</View>
          {footer ? <View style={[styles.footer, { paddingBottom: insets.bottom + space.md, borderTopColor: colors.hairline }]}>{footer}</View> : <View style={{ height: insets.bottom }} />}
        </Animated.View>
      </View>
    </Modal>
  );
}

const styles = StyleSheet.create({
  fill: { flex: 1 },
  tabsRow: { height: 56, justifyContent: "center" },
  tabs: { gap: space.sm, paddingHorizontal: space.lg, alignItems: "center", height: 56 },
  tab: { flexShrink: 0, height: 36, borderRadius: radius.pill, borderWidth: 1, flexDirection: "row", alignItems: "center", gap: 6, paddingHorizontal: 14 },
  badge: { minWidth: 18, height: 18, borderRadius: 9, alignItems: "center", justifyContent: "center", paddingHorizontal: 5 },
  badgeT: { color: "#FFFFFF", fontSize: 11, lineHeight: 13 },
  top: { paddingTop: space.xs, paddingBottom: space.sm, gap: space.sm },
  sec: { marginTop: space.lg, marginBottom: space.sm, marginLeft: 4 },
  row: { flexDirection: "row", alignItems: "center", gap: space.md, minHeight: 52, paddingHorizontal: 14, paddingVertical: 10, borderWidth: 1, borderBottomWidth: 0 },
  rowFirst: { borderTopLeftRadius: 18, borderTopRightRadius: 18 },
  rowLast: { borderBottomLeftRadius: 18, borderBottomRightRadius: 18, borderBottomWidth: 1 },
  rowMid: {},
  soon: { opacity: 0.5 },
  check: { width: 24, height: 24, borderRadius: 12, borderWidth: 1.5, alignItems: "center", justifyContent: "center" },
  name: { flex: 1, fontSize: 14.5, lineHeight: 19 },
  empty: { paddingVertical: space.xl, textAlign: "center" },
  modal: { flex: 1, justifyContent: "flex-end" },
  backdrop: { backgroundColor: "rgba(0,0,0,0.45)" },
  panel: { width: "100%", maxWidth: 640, alignSelf: "center", borderTopLeftRadius: 28, borderTopRightRadius: 28, borderWidth: 1, borderBottomWidth: 0, paddingTop: space.md, overflow: "hidden" },
  head: { flexDirection: "row", alignItems: "center", gap: space.sm, paddingHorizontal: space.lg, paddingBottom: space.xs, minHeight: 44 },
  close: { width: 44, height: 44, borderRadius: 22, borderWidth: 1, alignItems: "center", justifyContent: "center" },
  footer: { paddingHorizontal: space.lg, paddingTop: space.md, borderTopWidth: StyleSheet.hairlineWidth },
});
