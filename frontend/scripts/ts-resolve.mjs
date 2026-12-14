// Lets `node --experimental-strip-types --import ./scripts/ts-resolve.mjs <file>.test.ts` resolve extensionless
// relative imports ("./fields") and plain JSON imports ("./limits.json") the way Metro does. Test tooling only.
import { register } from "node:module";
register("data:text/javascript," + encodeURIComponent(`
import { readFile } from "node:fs/promises";
export async function resolve(spec, ctx, next) {
  try { return await next(spec, ctx); } catch (e) {
    if (spec.startsWith(".") && !/\\.[a-z]+$/.test(spec)) return next(spec + ".ts", ctx);
    throw e;
  }
}
export async function load(url, ctx, next) {
  if (url.endsWith(".json")) return { format: "module", shortCircuit: true, source: "export default " + (await readFile(new URL(url), "utf8")) };
  return next(url, ctx);
}`));
