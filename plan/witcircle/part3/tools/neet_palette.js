// Witcircle part 3: NEET Blue, made from today's theme (frontend/src/theme.ts), not invented colour by colour.
//
//   node plan/witcircle/part3/tools/neet_palette.js            prints what would change, for review
//   node plan/witcircle/part3/tools/neet_palette.js --write    also writes frontend/src/witcircle/neetPalette.ts
//
// The real theme.ts is loaded (TypeScript → JavaScript in memory; React and React Native stood in for), every colour in
// every exported palette is read, and only JEE's brand reds are turned to sapphire at the same lightness and
// saturation (hue 222°). Kept as they are, by their names: wrong/danger red, right green, reward gold, warning, subject
// and rarity colours, fire, and the decorative rainbows and story worlds (see KEEP). JEE never reads this file.
const fs = require("fs");
const path = require("path");
const Module = require("module");
const ts = require("/app/frontend/node_modules/typescript");

const SRC = "/app/frontend/src";
const OUT = path.join(SRC, "witcircle/neetPalette.ts");
const HUE = 222;
// Names (palette key or path) whose colour keeps its meaning, so it is never turned.
const KEEP_KEY = /error|danger|wrong|miss|notAnswered|neonRed|(^|[^a-z])red|Red\b|subject|rarity|fire|ember|flame|gold|success|warning|pick|mint|correct|(^|[._])online$|heart|glitter|shine/i;
// Whole exports that are their own worlds (stories), rewards (streak diamonds), effects or rainbows.
const KEEP_EXPORT = new Set(["gemColors", "storyFx", "fx", "glitterColors", "shineColors", "cheer", "matchedEdge", "fireEdge", "rubyGoldEdge", "mockEdge", "wc"]);

function load(file) {
  const code = ts.transpileModule(fs.readFileSync(file, "utf8"), { compilerOptions: { module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2020, jsx: ts.JsxEmit.React } }).outputText;
  const m = new Module(file, module);
  m.filename = file;
  m.paths = Module._nodeModulePaths(path.dirname(file));
  m._compile(code, file);
  return m.exports;
}
const STAND_INS = {
  react: { createContext: () => ({}), useContext: () => null, useMemo: (f) => f() },
  "react-native": { Appearance: { setColorScheme() {} }, Platform: { OS: "ios", select: (o) => o.ios ?? o.default }, StyleSheet: { create: (x) => x, flatten: (x) => x } },
  // theme.ts's paint is read as the app starts; here the palettes are read as written (JEE), never painted.
  "./witcircle/paint": { PAINT: "JEE" },
};
const realLoad = Module._load;
Module._load = function (req, parent, ...rest) {
  if (STAND_INS[req]) return STAND_INS[req];
  if (req.startsWith("./") && parent && parent.filename && parent.filename.startsWith(SRC)) {
    const f = path.resolve(path.dirname(parent.filename), req);
    for (const ext of [".ts", ".tsx"]) if (fs.existsSync(f + ext)) return load(f + ext);
  }
  return realLoad.call(this, req, parent, ...rest);
};
const theme = load(path.join(SRC, "theme.ts"));

// ---- colours
function parse(s) {
  let m = /^#([0-9a-f]{6})$/i.exec(s);
  if (m) return { r: parseInt(m[1].slice(0, 2), 16), g: parseInt(m[1].slice(2, 4), 16), b: parseInt(m[1].slice(4, 6), 16), a: null, form: "hex" };
  m = /^rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*(?:,\s*([\d.]+)\s*)?\)$/i.exec(s);
  if (m) return { r: +m[1], g: +m[2], b: +m[3], a: m[4] === undefined ? null : m[4], form: m[4] === undefined ? "rgb" : "rgba" };
  return null;
}
function toHsl({ r, g, b }) {
  r /= 255; g /= 255; b /= 255;
  const max = Math.max(r, g, b), min = Math.min(r, g, b), l = (max + min) / 2;
  if (max === min) return { h: 0, s: 0, l };
  const d = max - min, s = l > 0.5 ? d / (2 - max - min) : d / (max + min);
  const h = max === r ? (g - b) / d + (g < b ? 6 : 0) : max === g ? (b - r) / d + 2 : (r - g) / d + 4;
  return { h: h * 60, s, l };
}
function fromHsl({ h, s, l }) {
  const k = (n) => (n + h / 30) % 12, a = s * Math.min(l, 1 - l);
  const f = (n) => Math.round(255 * (l - a * Math.max(-1, Math.min(k(n) - 3, Math.min(9 - k(n), 1)))));
  return { r: f(0), g: f(8), b: f(4) };
}
const isRed = ({ h, s, l }) => (h >= 335 || h <= 12) && s >= 0.25 && l > 0.04 && l < 0.985;
function turn(s) {
  const c = parse(s);
  if (!c) return null;
  const hsl = toHsl(c);
  if (!isRed(hsl)) return null;
  const { r, g, b } = fromHsl({ ...hsl, h: HUE });
  if (c.form === "hex") return "#" + [r, g, b].map((v) => v.toString(16).padStart(2, "0")).join("").toUpperCase();
  return c.form === "rgb" ? `rgb(${r}, ${g}, ${b})` : `rgba(${r},${g},${b},${c.a})`;
}

// ---- walk every exported palette
const out = {};
const kept = [];
for (const [name, value] of Object.entries(theme)) {
  if (!value || typeof value !== "object" || KEEP_EXPORT.has(name)) continue;
  const changes = {};
  (function walk(v, at) {
    if (typeof v === "string") {
      const key = at.join(".");
      const next = turn(v);
      if (!next) return;
      if (KEEP_KEY.test(key)) { kept.push(`${name}.${key} ${v}`); return; }
      changes[key] = next;
    } else if (v && typeof v === "object" && at.length < 3) for (const [k, x] of Object.entries(v)) walk(x, [...at, k]);
  })(value, []);
  if (Object.keys(changes).length) out[name] = changes;
}

const total = Object.values(out).reduce((n, c) => n + Object.keys(c).length, 0);
for (const [name, c] of Object.entries(out)) {
  console.log(`\n${name} (${Object.keys(c).length})`);
  for (const [k, v] of Object.entries(c)) {
    const from = k.split(".").reduce((o, p) => o[p], theme[name]);
    console.log(`  ${k}: ${from} → ${v}`);
  }
}
console.log(`\nKEPT red by meaning (${kept.length}):\n  ` + kept.join("\n  "));
console.log(`\n${total} colours in ${Object.keys(out).length} palettes turn to NEET Blue.`);

if (process.argv.includes("--write")) {
  const body = JSON.stringify(out, null, 2).replace(/"([A-Za-z_$][\w$]*)":/g, "$1:");
  fs.writeFileSync(OUT, `// GENERATED by plan/witcircle/part3/tools/neet_palette.js from frontend/src/theme.ts; do not edit by hand (run it again).
// NEET Blue: each exported palette's brand reds as sapphire, same lightness and saturation. theme.ts lays these over its
// own palettes once, as the app starts, only when the app starts painted NEET (./paint.ts). JEE never reads them.
export const NEET_PAINT: Record<string, Record<string, string>> = ${body};
`);
  console.log(`written ${OUT}`);
}
