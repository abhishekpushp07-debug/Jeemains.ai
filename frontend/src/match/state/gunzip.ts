// Phase 94b (REQ-9421): gunzip for the Match pack (RFC 1951 inflate + RFC 1952 header) in plain TypeScript. The pack is
// served as application/gzip; phones have no DecompressionStream and no new library is allowed. A compact port of the
// classic tiny-inflate algorithm (fixed + dynamic Huffman blocks, stored blocks). Also base64 (the pack is cached as its
// gzip bytes, ~20 KB, not as 120 KB of JSON) and UTF-8 decoding for runtimes without TextDecoder.
class Tree { table = new Uint16Array(16); trans = new Uint16Array(288); }
type D = { s: Uint8Array; i: number; tag: number; bits: number; out: Uint8Array; n: number };

const LBITS = new Uint8Array(30), LBASE = new Uint16Array(30), DBITS = new Uint8Array(30), DBASE = new Uint16Array(30);
const CLC = [16, 17, 18, 0, 8, 7, 9, 6, 10, 5, 11, 4, 12, 3, 13, 2, 14, 1, 15];
const FIXL = new Tree(), FIXD = new Tree(), DYNL = new Tree(), DYND = new Tree(), CODE = new Tree();
const LENS = new Uint8Array(288 + 32), OFFS = new Uint16Array(16);

function bitsBase(bits: Uint8Array, base: Uint16Array, delta: number, first: number) {
  for (let i = 0; i < delta; i++) bits[i] = 0;
  for (let i = 0; i < 30 - delta; i++) bits[i + delta] = (i / delta) | 0;
  for (let i = 0, sum = first; i < 30; i++) { base[i] = sum; sum += 1 << bits[i]; }
}
bitsBase(LBITS, LBASE, 4, 3); LBITS[28] = 0; LBASE[28] = 258;
bitsBase(DBITS, DBASE, 2, 1);
(() => { // the fixed trees
  for (let i = 0; i < 7; i++) FIXL.table[i] = 0;
  FIXL.table[7] = 24; FIXL.table[8] = 152; FIXL.table[9] = 112;
  for (let i = 0; i < 24; i++) FIXL.trans[i] = 256 + i;
  for (let i = 0; i < 144; i++) FIXL.trans[24 + i] = i;
  for (let i = 0; i < 8; i++) FIXL.trans[168 + i] = 280 + i;
  for (let i = 0; i < 112; i++) FIXL.trans[176 + i] = 144 + i;
  for (let i = 0; i < 5; i++) FIXD.table[i] = 0;
  FIXD.table[5] = 32;
  for (let i = 0; i < 32; i++) FIXD.trans[i] = i;
})();

function build(t: Tree, lens: Uint8Array, off: number, num: number) {
  t.table.fill(0);
  for (let i = 0; i < num; i++) t.table[lens[off + i]]++;
  t.table[0] = 0;
  for (let i = 0, sum = 0; i < 16; i++) { OFFS[i] = sum; sum += t.table[i]; }
  for (let i = 0; i < num; i++) if (lens[off + i]) t.trans[OFFS[lens[off + i]]++] = i;
}
const fill = (d: D) => { while (d.bits < 24) { d.tag |= (d.s[d.i++] ?? 0) << d.bits; d.bits += 8; } };
function bit(d: D) {
  if (!d.bits--) { d.tag = d.s[d.i++] ?? 0; d.bits = 7; }
  const b = d.tag & 1; d.tag >>>= 1; return b;
}
function read(d: D, num: number, base: number) {
  if (!num) return base;
  fill(d);
  const v = d.tag & (0xffff >>> (16 - num)); d.tag >>>= num; d.bits -= num; return v + base;
}
function sym(d: D, t: Tree) {
  fill(d);
  let sum = 0, cur = 0, len = 0, tag = d.tag;
  do { cur = 2 * cur + (tag & 1); tag >>>= 1; ++len; sum += t.table[len]; cur -= t.table[len]; } while (cur >= 0);
  d.tag = tag; d.bits -= len;
  return t.trans[sum + cur];
}
function trees(d: D) {
  const hlit = read(d, 5, 257), hdist = read(d, 5, 1), hclen = read(d, 4, 4);
  LENS.fill(0, 0, 19);
  for (let i = 0; i < hclen; i++) LENS[CLC[i]] = read(d, 3, 0);
  build(CODE, LENS, 0, 19);
  for (let num = 0; num < hlit + hdist;) {
    const s = sym(d, CODE);
    if (s === 16) { const prev = LENS[num - 1]; for (let k = read(d, 2, 3); k; k--) LENS[num++] = prev; }
    else if (s === 17) for (let k = read(d, 3, 3); k; k--) LENS[num++] = 0;
    else if (s === 18) for (let k = read(d, 7, 11); k; k--) LENS[num++] = 0;
    else LENS[num++] = s;
  }
  build(DYNL, LENS, 0, hlit); build(DYND, LENS, hlit, hdist);
}
function block(d: D, lt: Tree, dt: Tree) {
  for (;;) {
    let s = sym(d, lt);
    if (s === 256) return;
    if (s < 256) { d.out[d.n++] = s; continue; }
    s -= 257;
    const len = read(d, LBITS[s], LBASE[s]), dist = sym(d, dt), from = d.n - read(d, DBITS[dist], DBASE[dist]);
    for (let i = from; i < from + len; i++) d.out[d.n++] = d.out[i];
  }
}
function stored(d: D) {
  while (d.bits > 8) { d.i--; d.bits -= 8; }
  const len = d.s[d.i] | (d.s[d.i + 1] << 8);
  d.i += 4;
  d.out.set(d.s.subarray(d.i, d.i + len), d.n); d.i += len; d.n += len;
  d.tag = 0; d.bits = 0;
}

export function gunzip(src: Uint8Array): Uint8Array {
  if (src[0] !== 0x1f || src[1] !== 0x8b || src[2] !== 8) throw new Error("not gzip");
  const flg = src[3];
  let i = 10;
  if (flg & 4) i += 2 + (src[i] | (src[i + 1] << 8));
  if (flg & 8) while (src[i++]);
  if (flg & 16) while (src[i++]);
  if (flg & 2) i += 2;
  const L = src.length, size = (src[L - 4] | (src[L - 3] << 8) | (src[L - 2] << 16) | (src[L - 1] << 24)) >>> 0;
  const d: D = { s: src, i, tag: 0, bits: 0, out: new Uint8Array(size), n: 0 };
  let last = 0;
  do {
    last = bit(d);
    const type = read(d, 2, 0);
    if (type === 0) stored(d);
    else if (type === 1) block(d, FIXL, FIXD);
    else if (type === 2) { trees(d); block(d, DYNL, DYND); }
    else throw new Error("bad deflate block");
  } while (!last);
  return d.out.subarray(0, d.n);
}

export function utf8(b: Uint8Array): string {
  if (typeof TextDecoder !== "undefined") return new TextDecoder("utf-8").decode(b);
  let s = "";
  for (let i = 0; i < b.length;) {
    const c = b[i++];
    let cp = c < 0x80 ? c : c < 0xe0 ? ((c & 31) << 6) | (b[i++] & 63) : c < 0xf0 ? ((c & 15) << 12) | ((b[i++] & 63) << 6) | (b[i++] & 63)
      : ((c & 7) << 18) | ((b[i++] & 63) << 12) | ((b[i++] & 63) << 6) | (b[i++] & 63);
    if (cp > 0xffff) { cp -= 0x10000; s += String.fromCharCode(0xd800 + (cp >> 10), 0xdc00 + (cp & 1023)); } else s += String.fromCharCode(cp);
  }
  return s;
}

const B64 = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
export function toB64(b: Uint8Array): string {
  let s = "";
  for (let i = 0; i < b.length; i += 3) {
    const n = (b[i] << 16) | ((b[i + 1] ?? 0) << 8) | (b[i + 2] ?? 0);
    s += B64[(n >> 18) & 63] + B64[(n >> 12) & 63] + (i + 1 < b.length ? B64[(n >> 6) & 63] : "=") + (i + 2 < b.length ? B64[n & 63] : "=");
  }
  return s;
}
export function fromB64(s: string): Uint8Array {
  const clean = s.replace(/=+$/, ""), out = new Uint8Array(Math.floor((clean.length * 3) / 4));
  let o = 0;
  for (let i = 0; i < clean.length; i += 4) {
    const n = (B64.indexOf(clean[i]) << 18) | (B64.indexOf(clean[i + 1]) << 12) | ((B64.indexOf(clean[i + 2] ?? "A") & 63) << 6) | (B64.indexOf(clean[i + 3] ?? "A") & 63);
    out[o++] = (n >> 16) & 255;
    if (o < out.length) out[o++] = (n >> 8) & 255;
    if (o < out.length) out[o++] = n & 255;
  }
  return out;
}
