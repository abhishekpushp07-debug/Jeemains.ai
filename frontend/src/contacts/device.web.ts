// A browser has no address book: "Dost dhundo" is for the Android and iPhone app only. In the development preview
// alone, a test may hand in made-up contacts and permission answers (globalThis.__JL_FAKE_CONTACTS__) so the card's
// every step can be checked at phone sizes; a published build never shows the card on the web.
import type { Access, Raw } from "./device";

export type { Access, Raw };
type Fake = { access: Access; afterAsk?: Access; contacts: Raw[]; asked?: number };
const fake = (): Fake | null => (__DEV__ ? ((globalThis as any).__JL_FAKE_CONTACTS__ as Fake | undefined) ?? null : null);

export const SUPPORTED = !!fake();
export const getAccess = async (): Promise<Access> => fake()?.access ?? { granted: false, status: "denied", canAskAgain: false };
export async function requestAccess(): Promise<Access> {
  const f = fake();
  if (!f) return { granted: false, status: "denied", canAskAgain: false };
  f.asked = (f.asked || 0) + 1;
  if (f.afterAsk) f.access = f.afterAsk;
  return f.access;
}
export const readAll = async (): Promise<Raw[]> => fake()?.contacts ?? [];
