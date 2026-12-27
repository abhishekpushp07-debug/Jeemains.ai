// Phase 113b (REQ-11354): the app's font files. Phones: TTF (expo-font). The web build uses files.web.ts (woff2).
/* eslint-disable @typescript-eslint/no-require-imports -- asset requires, as Metro needs them */
export const GEIST = {
  "Geist-400": require("../../assets/fonts/Geist-400.ttf"),
  "Geist-500": require("../../assets/fonts/Geist-500.ttf"),
  "Geist-600": require("../../assets/fonts/Geist-600.ttf"),
  "Geist-700": require("../../assets/fonts/Geist-700.ttf"),
};
export const RF_FONTS = {
  "Figtree-400": require("../../assets/fonts/jl/figtree-latin-400-normal.ttf"),
  "Figtree-500": require("../../assets/fonts/jl/figtree-latin-500-normal.ttf"),
  "Figtree-600": require("../../assets/fonts/jl/figtree-latin-600-normal.ttf"),
  "Figtree-700": require("../../assets/fonts/jl/figtree-latin-700-normal.ttf"),
  "Figtree-800": require("../../assets/fonts/jl/figtree-latin-800-normal.ttf"),
  "RobotoMono-400": require("../../assets/fonts/jl/roboto-mono-latin-400-normal.ttf"),
  "RobotoMono-700": require("../../assets/fonts/jl/roboto-mono-latin-700-normal.ttf"),
};
