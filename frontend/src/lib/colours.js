// The one way JS reads a colour (NeetLive Phase 18). Colours live in CSS variables (app-theme.css), so light / dark is decided there.
// token('--x') gives 'var(--x)' for DOM styles and SVG: it follows a theme switch with no re-render.
// readToken('--x') gives the computed value (getComputedStyle) for canvas or a picture that leaves the page.
export const token = name => `var(${name})`;
export const readToken = (name, el = document.documentElement) => getComputedStyle(el).getPropertyValue(name).trim();

const SUBJECT = { physics: '--subj-physics', chemistry: '--subj-chemistry', botany: '--subj-botany', zoology: '--subj-zoology', biology: '--subj-botany', mathematics: '--subj-physics' };
export const subjectToken = name => SUBJECT[String(name || '').trim().toLowerCase()] || '--text-muted';
export const subjectColour = name => token(subjectToken(name));
