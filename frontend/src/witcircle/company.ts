// The company name the About / privacy pages show while the Witcircle name is on (the owner writes it in the control
// room; backend witcircle.py GET /api/app/company). Until it arrives, or offline, the page simply says "Witcircle".
import { BACKEND } from "@/src/api/client";
import { useCached } from "@/src/useCached";

export function useCompany(on: boolean): string {
  const { data } = useCached<{ name: string }>(on ? "wc.company" : null, async signal => {
    const r = await fetch(`${BACKEND}/api/app/company`, { signal });
    if (!r.ok) throw new Error("company");
    return r.json();
  });
  return data?.name || "Witcircle";
}
