// Card text is typed on one line: x^2, v_max, f_k, e^{iπ}. This turns those marks into real raised and lowered
// characters (the glyphs every phone font has), the old app's idea in its simplest form. Anything that has no such
// glyph is left as typed, so the maths never changes.
const pairs = (plain: string, glyphs: string) => Object.fromEntries(Array.from(plain).map((c, i) => [c, Array.from(glyphs)[i]]));
const SUP = pairs("0123456789+-−=()nix", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁻⁼⁽⁾ⁿⁱˣ");
const SUB = pairs("0123456789+-−=()aehijklmnoprstuvx", "₀₁₂₃₄₅₆₇₈₉₊₋₋₌₍₎ₐₑₕᵢⱼₖₗₘₙₒₚᵣₛₜᵤᵥₓ");

const map = (body: string, table: Record<string, string>) => (Array.from(body).every((c) => table[c]) ? Array.from(body).map((c) => table[c]).join("") : null);

export function notation(text: string): string {
  if (!text || !/[_^]/.test(text)) return text;
  return text.replace(/([_^])(\{([^{}]{1,12})\}|\(([^()]{1,8})\)|([A-Za-z0-9+\-−]{1,4})(?![A-Za-z0-9]))/g, (all, mark: string, _g, braced?: string, paren?: string, bare?: string) => {
    const table = mark === "^" ? SUP : SUB;
    if (braced !== undefined) return map(braced, table) ?? all;
    if (paren !== undefined) return map(`(${paren})`, table) ?? all;
    // A bare run: x^2, v_max, f_k. Lower case words only go down when every letter has a glyph.
    return map(bare ?? "", table) ?? all;
  });
}
