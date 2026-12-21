// Match palette bits shared by the board. v4: the tile hues live in colours.ts; ruby stays for lives and the brand.
export const RUBY = "#C21D3D"; // = theme light `ruby` (the wordmark's ruby)

export const FROST = { line: "rgba(228,242,255,0.95)", label: "#1F3E6E" }; // trapped (frosted) facts

/** Ice: clear, colourless frost, quieter than any content tile; only a thin thaw ring. */
export const ICE = { // v4.1: a crystal droplet - icy-white sheen; `ring` colours the tiny thaw number
  dark: { fill: "rgba(225,242,255,0.05)", edge: "rgba(235,246,255,0.5)", ring: "rgba(235,246,255,0.75)", sheen: ["rgba(255,255,255,0.34)", "rgba(255,255,255,0.02)"] as const },
  light: { fill: "rgba(255,255,255,0.45)", edge: "rgba(120,160,200,0.45)", ring: "rgba(40,70,110,0.6)", sheen: ["rgba(255,255,255,0.85)", "rgba(210,232,255,0.25)"] as const },
}
