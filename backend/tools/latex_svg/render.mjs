// Phase 34: LaTeX → standalone SVG for the Stories importer (node render.mjs < [{latex, color}] > [{svg}|{error}]).
// Build tool only: runs on our server at import time; the app never ships a maths library. Unknown macros and TeX
// errors are reported (noerrors / noundefined are off), so the checker can refuse a formula that would not render.
import { mathjax } from "mathjax-full/js/mathjax.js";
import { TeX } from "mathjax-full/js/input/tex.js";
import { SVG } from "mathjax-full/js/output/svg.js";
import { liteAdaptor } from "mathjax-full/js/adaptors/liteAdaptor.js";
import { RegisterHTMLHandler } from "mathjax-full/js/handlers/html.js";
import { AllPackages } from "mathjax-full/js/input/tex/AllPackages.js";

const adaptor = liteAdaptor();
RegisterHTMLHandler(adaptor);
const packages = AllPackages.filter((p) => !["noerrors", "noundefined", "autoload", "require"].includes(p));
const tex = new TeX({ packages, formatError: (_jax, err) => { throw new Error(err.message); } });
const doc = mathjax.document("", { InputJax: tex, OutputJax: new SVG({ fontCache: "none" }) });

let input = "";
process.stdin.on("data", (d) => (input += d));
process.stdin.on("end", () => {
  const out = JSON.parse(input).map(({ latex, color }) => {
    try {
      const node = doc.convert(latex, { display: true });
      const svg = adaptor.firstChild(node);
      adaptor.setAttribute(svg, "color", color);
      adaptor.setAttribute(svg, "xmlns", "http://www.w3.org/2000/svg");
      const text = adaptor.outerHTML(svg).replace(/currentColor/g, color);
      if (/data-mjx-error|merror/.test(text)) throw new Error("TeX error in output");
      return { svg: text, width: adaptor.getAttribute(svg, "width"), height: adaptor.getAttribute(svg, "height") };
    } catch (e) {
      return { error: String(e.message || e) };
    }
  });
  process.stdout.write(JSON.stringify(out));
});
