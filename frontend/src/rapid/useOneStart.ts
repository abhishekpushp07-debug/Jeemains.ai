// Phase 135 (iteration_142): one tap = one request_id = one card screen. A start button ignores further taps until the
// student is back on its screen (the round opened, then closed) or the early request failed.
import { useFocusEffect } from "expo-router";
import { useCallback, useRef } from "react";

export function useOneStart() {
  const busy = useRef(false);
  useFocusEffect(useCallback(() => { busy.current = false; }, []));
  return useCallback((go: () => Promise<unknown> | void) => {
    if (busy.current) return;
    busy.current = true;
    try {
      const pr = go();
      if (pr) pr.catch(() => { busy.current = false; });
    } catch (e) {
      busy.current = false;
      throw e;
    }
  }, []);
}
