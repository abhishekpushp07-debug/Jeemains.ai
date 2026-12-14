// Tab bar geometry, shared by the glass tab bar, screens (bottom padding) and the note toast.
// Revision 2: the same custom glass bar on every platform (iOS 26+ included), so the raised Phoenix always shows.
import { useWindowDimensions } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

export const TAB_BAR_H = 64;
export const TAB_BAR_GAP = 12;
export function usePhoenixSize() {
  return useWindowDimensions().width < 370 ? 62 : 68;
}

/** How far the Phoenix key stands above the bar's top edge: key + gap + label + gaps, minus the bar's inner height. */
export const phoenixRaise = (size: number) => size + 3 + 3 + 14 - (TAB_BAR_H - 9);

/** Distance from the screen bottom to the top edge of the tab bar. */
export function useTabBarTop() {
  const insets = useSafeAreaInsets();
  return Math.max(insets.bottom, TAB_BAR_GAP) + TAB_BAR_H;
}

/** Bottom padding for scrolling content on a tab screen (clears the bar and the raised Phoenix). */
export function useTabContentPad() {
  return useTabBarTop() + phoenixRaise(usePhoenixSize()) + 12;
}
