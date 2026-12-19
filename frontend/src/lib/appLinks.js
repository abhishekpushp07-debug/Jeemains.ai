import SITE from '../exam-site.json';
// Outside app addresses (NeetLive Phase 6): from the build's configuration; empty = that door is off, never a fixed JeeLive address.
export const PLAY_STORE=process.env.REACT_APP_PLAY_STORE_URL||'';
// Phase 112b (REQ-752/753): a non-empty env address wins; else the site's own built-in arena (NeetLive only; JeeLive has none).
const JEE_SITE=(SITE.profile?.key||'JEE Main')==='JEE Main';
export const ARENA=process.env.REACT_APP_RAPID_FIRE_ARENA_URL||(!JEE_SITE&&SITE.rapid_fire_arena)||'';
