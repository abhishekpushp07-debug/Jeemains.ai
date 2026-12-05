import { useEffect, useRef, useState } from "react";
import { storage } from "@/src/utils/storage";

// The student's own choice for one paper, made on Get Ready: Solution on its questions or not (default: yes). Kept on
// this phone for that attempt; the paper itself offers no way to change it, so it holds for the whole paper.
const keyOf = (attemptId: string) => `jl_solution_wanted_${attemptId}`;

/** [wanted, choose]. `wanted` is null while the phone reads it: no button shows until then. */
export function useSolutionChoice(attemptId: string) {
  const [wanted, setWanted] = useState<boolean | null>(null);
  const touched = useRef(false); // a tap before the read came back wins over it
  useEffect(() => {
    let alive = true;
    touched.current = false;
    void storage.getItem<boolean>(keyOf(attemptId), true).then(v => { if (alive && !touched.current) setWanted(v !== false); });
    return () => { alive = false; };
  }, [attemptId]);
  const choose = (v: boolean) => { touched.current = true; setWanted(v); void storage.setItem(keyOf(attemptId), v); };
  return [wanted, choose] as const;
}
