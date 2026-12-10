// Draws each LaTeX formula as a self-contained SVG with MathJax, as the new app's content build should (book Part 9.4).
//   node tex2svg.js < '["v^2 = u^2 + 2as", ...]'  ->  ["<svg ...>", ...]
// MathJax is not one of the app's packages: npm install --prefix /tmp/mj mathjax-full@3.2.2 (or set MATHJAX_DIR).
const MJ = process.env.MATHJAX_DIR || "/tmp/mj/node_modules/mathjax-full";
const { mathjax } = require(MJ + "/js/mathjax.js");
const { TeX } = require(MJ + "/js/input/tex.js");
const { SVG } = require(MJ + "/js/output/svg.js");
const { liteAdaptor } = require(MJ + "/js/adaptors/liteAdaptor.js");
const { RegisterHTMLHandler } = require(MJ + "/js/handlers/html.js");
require(MJ + "/js/input/tex/ams/AmsConfiguration.js");

const adaptor = liteAdaptor();
RegisterHTMLHandler(adaptor);
// fontCache none: every glyph is drawn inside its own SVG, so a drawing needs nothing else to show.
const doc = mathjax.document("", { InputJax: new TeX({ packages: ["base", "ams"] }), OutputJax: new SVG({ fontCache: "none" }) });

let raw = "";
process.stdin.on("data", (c) => { raw += c; });
process.stdin.on("end", () => {
  const out = JSON.parse(raw).map((tex) => adaptor.innerHTML(doc.convert(tex, { display: true })));
  process.stdout.write(JSON.stringify(out));
});
