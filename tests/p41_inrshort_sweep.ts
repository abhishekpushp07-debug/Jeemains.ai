// Sweep inrShort over round amounts (multiples of 1000 from 1 lakh to 100 crore) vs exact integer math
import { inrShort } from "../frontend/src/colleges/viewer/format.ts";
let bad = 0, n = 0;
const exp = (v: number) => {
  const unit = v >= 1e7 ? 1e7 : 1e5, name = v >= 1e7 ? "crore" : "lakh";
  const whole = Math.floor(v / unit);
  const dec = whole < 10 ? 2 : 1;
  const scaled = Math.floor((v * 10 ** dec) / unit); // integer math exact for these sizes
  const s = (scaled / 10 ** dec).toString();
  return `₹${s} ${name}`;
};
for (let v = 1e5; v <= 1e9; v += v < 1e7 ? 1000 : 100000) {
  n++;
  const got = inrShort(v), want = exp(v);
  if (got !== want) { bad++; if (bad < 20) console.log("MISMATCH", v, got, want); }
}
for (const v of [100000, 125000, 150000, 199999, 250000, 1000000, 1050000, 2150000, 9999999, 10000000, 12500000, 99999999, 99000, 0, 450])
  console.log(v, inrShort(v));
console.log(`checked ${n}, bad ${bad}`);
