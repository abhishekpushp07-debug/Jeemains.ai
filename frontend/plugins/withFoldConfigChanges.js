// Phase 137 (REQ-137xx): folding / unfolding a Galaxy Z Fold changes screenSize / smallestScreenSize / screenLayout / density.
// Without these in android:configChanges Android destroys and recreates MainActivity (React Native then re-creates the root with
// onCreate(null) and every screen remounts mid-gesture/animation). With them, the activity stays and React Native's Dimensions /
// useWindowDimensions deliver the new size, so the layout adapts in place.
const { withAndroidManifest } = require("expo/config-plugins");

const NEEDED = ["keyboard", "keyboardHidden", "orientation", "screenLayout", "screenSize", "smallestScreenSize", "density", "uiMode"];

module.exports = function withFoldConfigChanges(config) {
  return withAndroidManifest(config, (cfg) => {
    const app = cfg.modResults.manifest.application?.[0];
    for (const a of app?.activity ?? []) {
      if (a.$["android:name"] !== ".MainActivity") continue;
      const have = new Set((a.$["android:configChanges"] || "").split("|").filter(Boolean));
      NEEDED.forEach((k) => have.add(k));
      a.$["android:configChanges"] = [...have].join("|");
      a.$["android:resizeableActivity"] = "true";
    }
    return cfg;
  });
};
