/* Phase 87: the NEET PYQ pages' maths. The backend's one markup (tejas/seo_pyq_neet.py) leaves each $…$ as <span class="pyq-tex" data-tex>;
 * the build (scripts/prerender.js) and the app (features/NeetPyqPage.js) draw it with KaTeX. Pure: HTML in, HTML out. */
const katex = require('katex');

const unesc = s => s.replace(/&quot;/g, '"').replace(/&#x27;/g, "'").replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&');
const TEX = /<span class="pyq-tex" data-tex="([^"]*)"( data-display="1")?>[^<]*<\/span>/g;

function drawTex(html) {
  return String(html || '').replace(TEX, (m, tex, d) => katex.renderToString(unesc(tex), {throwOnError: false, displayMode: !!d, trust: false, output: 'htmlAndMathml'}));
}

module.exports = {drawTex};
