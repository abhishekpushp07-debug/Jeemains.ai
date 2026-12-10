// Reads the app's screen files with the TypeScript compiler itself and prints, for each file, every text a student can
// see (JSX text, strings, template strings) with its line, and the file's own opening notes. Used by inventory.py.
//   echo '["/app/frontend/src/rapid/LobbyTab.tsx"]' | node ts_strings.js
const ts = require("/app/frontend/node_modules/typescript");
const fs = require("fs");

const files = JSON.parse(fs.readFileSync(0, "utf8"));
const SKIP_PARENT = (p) => p && (ts.isImportDeclaration(p) || ts.isExportDeclaration(p) || ts.isLiteralTypeNode(p) || ts.isExternalModuleReference(p)
  || ts.isElementAccessExpression(p) || ts.isCaseClause(p) || ts.isBinaryExpression(p) && [ts.SyntaxKind.EqualsEqualsEqualsToken, ts.SyntaxKind.ExclamationEqualsEqualsToken,
  ts.SyntaxKind.EqualsEqualsToken, ts.SyntaxKind.ExclamationEqualsToken, ts.SyntaxKind.InKeyword].includes(p.operatorToken.kind));

function inStyles(node) {
  for (let p = node.parent; p; p = p.parent) {
    if (ts.isCallExpression(p) && /StyleSheet\.create$/.test(p.expression.getText())) return true;
  }
  return false;
}

function context(node) {
  const p = node.parent;
  if (!p) return "";
  if (ts.isJsxAttribute(p)) return p.name.getText();
  if (ts.isJsxExpression(p) && p.parent && ts.isJsxAttribute(p.parent)) return p.parent.name.getText();
  if (ts.isPropertyAssignment(p) && p.initializer === node) return p.name.getText();
  if (ts.isCallExpression(p)) return p.expression.getText().split(".").pop() + "()";
  return "";
}

function header(sf, src) {
  const out = [];
  const take = (pos) => (ts.getLeadingCommentRanges(src, pos) || []).forEach((r) => out.push(src.slice(r.pos, r.end)));
  take(0);
  const first = sf.statements.find((s) => !ts.isImportDeclaration(s));
  if (first && first.pos > 0) take(first.pos);
  const main = sf.statements.find((s) => (ts.isFunctionDeclaration(s) || ts.isVariableStatement(s)) && /^export default|^export function/.test(s.getText()));
  if (main && main !== first) take(main.pos);
  return [...new Set(out)].map((c) => c.replace(/^\/\*\*?|\*\/$/g, "").split("\n").map((l) => l.replace(/^\s*(\/\/|\*)\s?/, "")).join("\n").trim()).filter(Boolean);
}

const out = {};
for (const f of files) {
  const src = fs.readFileSync(f, "utf8");
  const sf = ts.createSourceFile(f, src, ts.ScriptTarget.Latest, true, ts.ScriptKind.TSX);
  const texts = [];
  const visit = (node) => {
    let t = null, kind = null;
    if (ts.isJsxText(node)) { t = node.getText().replace(/\s+/g, " ").trim(); kind = "jsx"; }
    else if (ts.isStringLiteral(node) || ts.isNoSubstitutionTemplateLiteral(node)) { t = node.text; kind = "str"; }
    else if (ts.isTemplateExpression(node)) { t = node.getText().slice(1, -1); kind = "tpl"; }
    if (t && !SKIP_PARENT(node.parent) && !inStyles(node)) {
      texts.push([sf.getLineAndCharacterOfPosition(node.getStart()).line + 1, kind, context(node), t]);
    }
    if (!ts.isTemplateExpression(node)) ts.forEachChild(node, visit);
  };
  visit(sf);
  out[f] = { texts, header: header(sf, src), lines: src.split("\n").length };
}
process.stdout.write(JSON.stringify(out));
