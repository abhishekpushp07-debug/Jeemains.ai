// Witcircle relays (Phase 84): which Witcircle entries the website shows. On NeetLive the Rank and Rapid Fire entries follow the owner's
// switches (Off by default = hidden); JeeLive keeps its own Rank screen and nav.
import { useEffect, useState } from 'react';
import { api } from './api';
import { PROFILE } from './examProfile';

export const WITCIRCLE = !!PROFILE.witcircle_feed;
export const CALM = 'Abhi jud nahi paaya. Thodi der baad try karein.';
let cached = null, at = 0;

export function witcircleStatus() {
  if (!cached || Date.now() - at > 30000) {
    at = Date.now();
    cached = api('/witcircle/status').catch(() => ({ rank: false, rapid_fire: false }));
  }
  return cached;
}

export function useWitcircle() {
  const [s, setS] = useState(null);
  useEffect(() => { if (WITCIRCLE) witcircleStatus().then(setS); }, []);
  return WITCIRCLE ? s : { rank: true, rapid_fire: false };
}

// a relay read: {state: 'loading' | 'off' | 'retry' | 'ok', data}; never signs anyone out (a 503 is a calm shell)
export async function relay(path, body) {
  try {
    const data = await api('/witcircle' + path, body ? { method: 'POST', body: JSON.stringify(body) } : undefined);
    return { state: 'ok', data };
  } catch (e) {
    return { state: e?.data?.off ? 'off' : 'retry', data: null };
  }
}
