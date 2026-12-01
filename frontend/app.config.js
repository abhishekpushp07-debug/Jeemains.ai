/** Keep default device support; the optional small-APK profile targets ARM64 only. */
// R8 safety net for AGP 9's strict R8: WorkManager (expo-background-task) and Room create these by reflection, so
// their no-arg constructors must survive (expo/expo#52173). Narrow on purpose: wide keeps undo Google's code score.
const R8_KEEP = [
  "-keep class * extends androidx.room.RoomDatabase { <init>(); }",
  "-keep class * extends androidx.work.InputMerger { <init>(); }",
].join("\n");

// R8 is memory-hungry: give the release build's Gradle 4 GB (the template's 2 GB is tight for an app this size), so it
// never dies of "Java heap space". Only this one line of android/gradle.properties changes.
const { withGradleProperties } = require("expo/config-plugins");
const JVM = "-Xmx4096m -XX:MaxMetaspaceSize=1024m";
const withR8Memory = cfg => withGradleProperties(cfg, c => {
  c.modResults = c.modResults.filter(p => !(p.type === "property" && p.key === "org.gradle.jvmargs"));
  c.modResults.push({ type: "property", key: "org.gradle.jvmargs", value: JVM });
  return c;
});

module.exports = ({ config }) => {
  const arm64 = process.env.JEELIVE_ANDROID_ARM64_ONLY === "1";
  // Browser arena export only (scripts/build_arena_web.sh): the web build lives under /api/arena on our server.
  const arenaWeb = process.env.JEELIVE_ARENA_EXPORT === "1";
  return {
    ...config,
    ...(arenaWeb ? { experiments: { ...config.experiments, baseUrl: "/api/arena" } } : {}),
    extra: {
      ...config.extra,
      backendUrl: process.env.EXPO_PUBLIC_BACKEND_URL,
      jeeliveApi: process.env.EXPO_PUBLIC_JEELIVE_API,
    },
    plugins: [...(config.plugins || []).map(plugin => {
      const name = Array.isArray(plugin) ? plugin[0] : plugin;
      if (name !== "expo-build-properties") return plugin;
      // Merge, never replace: app.json's options (e.g. Android <queries> for WhatsApp sharing) must survive.
      const base = (Array.isArray(plugin) && plugin[1]) || {};
      return [name, { ...base, android: {
        ...(base.android || {}),
        // R8 on (2 Dec 2026, Google Play "DEX code optimization", fix by Feb 2027): release code is shrunk, optimized
        // and renamed. Resource shrinking stays OFF: Google's check is about code only, and dropping pictures/layouts
        // "unused" by name is the riskier half (the 18 Nov build failed with both on). To undo: set this to false.
        enableMinifyInReleaseBuilds: true,
        enableShrinkResourcesInReleaseBuilds: false,
        extraProguardRules: [base.android?.extraProguardRules, R8_KEEP].filter(Boolean).join("\n"),
        enableBundleCompression: true,
        useLegacyPackaging: arm64,
        ...(arm64 ? { buildArchs: ["arm64-v8a"] } : {}),
      } }];
    }), withR8Memory],
  };
};