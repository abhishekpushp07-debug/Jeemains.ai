// P133a (web only): the root wrappers without react-native-gesture-handler / react-native-keyboard-controller on Home's path.
// On the web, GestureHandlerRootView is only its context + a View (RNGH src/components/GestureHandlerRootView.web.tsx), and
// KeyboardProvider is a context + a flex:1 View, because the web has no keyboard events (keyboard-controller src/bindings.ts).
// Both contexts are the libraries' own modules, so a GestureDetector or KeyboardAwareScrollView loaded later still finds them.
// Imported only by app/_layout.web.tsx; phones keep the real libraries (app/_layout.tsx is unchanged).
import type { PropsWithChildren } from "react";
import { useContext } from "react";
import { StyleSheet, View, type ViewProps } from "react-native";
import GestureHandlerRootViewContext from "react-native-gesture-handler/src/GestureHandlerRootViewContext";
import { KeyboardContext } from "react-native-keyboard-controller/src/context";

export function GestureHandlerRootView({ style, ...rest }: PropsWithChildren<ViewProps>) {
  return (
    <GestureHandlerRootViewContext value>
      <View style={style ?? styles.fill} {...rest} />
    </GestureHandlerRootViewContext>
  );
}

export function KeyboardProvider({ children }: PropsWithChildren) {
  const base = useContext(KeyboardContext);
  return (
    <KeyboardContext.Provider value={{ ...base }}>
      <View style={styles.fill}>{children}</View>
    </KeyboardContext.Provider>
  );
}

const styles = StyleSheet.create({ fill: { flex: 1 } });
