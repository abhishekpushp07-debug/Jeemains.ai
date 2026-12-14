// tex2svg for Wit Cards (build time only). stdin: JSON {"id": "latex", ...}; stdout: JSON {"id": {"svg": "..."} | {"error": "..."}}.
// fontCache "local": glyphs come as <defs>; the importer lifts them into one shared glyph table per chapter.
// Colours are left as currentColor so the app tints formulas royal red (dark) or royal blue (light) at draw time.
import { mathjax } from "mathjax-full/js/mathjax.js";
import { TeX } from "mathjax-full/js/input/tex.js";
import { SVG } from "mathjax-full/js/output/svg.js";
import { liteAdaptor } from "mathjax-full/js/adaptors/liteAdaptor.js";
import { RegisterHTMLHandler } from "mathjax-full/js/handlers/html.js";
import { AllPackages } from "mathjax-full/js/input/tex/AllPackages.js";

const adaptor = liteAdaptor();
RegisterHTMLHandler(adaptor);
const tex = new TeX({ packages: AllPackages.filter((p) => p !== "bussproofs"), formatError: (_jax, err) => { throw err; } });
const doc = mathjax.document("", { InputJax: tex, OutputJax: new SVG({ fontCache: "local" }) });

let raw = "";
process.stdin.on("data", (d) => (raw += d));
process.stdin.on("end", () => {
  const out = {};
  for (const [id, latex] of Object.entries(JSON.parse(raw || "{}"))) {
    try {
      const node = doc.convert(latex, { display: true });
      const svg = adaptor.innerHTML(node);
      if (svg.includes("merror") || svg.includes('data-mjx-error')) throw new Error("does not compile");
      out[id] = { svg };
    } catch (e) {
      out[id] = { error: String(e && e.message ? e.message : e).slice(0, 160) };
    }
  }
  process.stdout.write(JSON.stringify(out));
});
