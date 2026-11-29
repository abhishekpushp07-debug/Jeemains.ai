// Mission popup: due once per fresh submission (this browser). The marks open at once; the popup shows when the student opens
// Analysis, and never again for that attempt. "share_gate.<id>" is the old lock of the share-before-result screen.
const key = id => `mission_popup.${id}`;
const old = id => `share_gate.${id}`;
export const markMissionDue = id => { try { localStorage.setItem(key(id), '1'); } catch {} };
export const clearMissionDue = id => { try { localStorage.removeItem(key(id)); localStorage.removeItem(old(id)); } catch {} };
export const isMissionDue = id => { try { return localStorage.getItem(key(id)) === '1' || localStorage.getItem(old(id)) === '1'; } catch { return false; } };
