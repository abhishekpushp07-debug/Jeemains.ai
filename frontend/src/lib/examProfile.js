// MACHINE: the home exam's subject profile (JeeLive JEE Main default); a site's own values are LOCAL under "profile" in exam-site.json.
import SITE from '../exam-site.json';

const JEE = { key: 'JEE Main', subjects: ['Physics', 'Chemistry', 'Mathematics'], short: { Physics: 'Physics', Chemistry: 'Chemistry', Mathematics: 'Maths' },
  witcircle_feed: false, paper: 75, per_subject: 25, score_name: 'Score 200', score_max: 300, score_ready: true, score_admin_ready: true, levels_ready: true, numerical: true, score_figures: 8 };
export const PROFILE = { ...JEE, series_section: 'AITS', ...(SITE.profile || {}) };
export const SERIES_SECTION = PROFILE.series_section;   // Matched › Yaad: the home series' section (JeeLive: AITS)
export const HAS_SHIFTS = SITE.shifts !== false;   // JeeLive: papers come in shifts; NeetLive: one paper (Phase 22)
export const SERIES_MOCKS = (SITE.series && SITE.series.days) || 50;   // Matched: the home series' mocks (JeeLive: 50)
// the student address of the score product: /score-200 on JeeLive, /score-650 on NeetLive (Phase 66; old /score-200 links redirect)
export const SCORE_PATH = '/' + PROFILE.score_name.toLowerCase().replace(/\s+/g, '-');
export const HOME_SUBJECTS = PROFILE.subjects;
export const MCQ_ONLY = !PROFILE.numerical;   // NEET UG: single-correct MCQ only, no numerical box / digit keys / numerical words
export const subjectSlug = s => String(s || '').toLowerCase().replace(/[^a-z]+/g, '-');
const shortList = PROFILE.subjects.map(x => PROFILE.short[x] || x);
export const SUBJECT_WORDS = shortList.slice(0, -1).join(', ') + ' aur ' + shortList[shortList.length - 1];   // JEE: Physics, Chemistry aur Maths
export const SUBJECT_ORDER = shortList.join(', ');
export const QUICK_COUNTS = PROFILE.paper > 75 ? [30, 45, 90, 135, 180] : [15, 30, 45, 60, 75];
// Percentile wording (JeeLive): NEET students think in marks out of 720 and rank, so a site may turn it off (Phase 31).
export const PCT_WORDS = PROFILE.percentile_words !== false;
export const TINY = { Physics: 'Phy', Chemistry: 'Chem', Mathematics: 'Maths', Botany: 'Bot', Zoology: 'Zoo' };
// NeetLive (Phase 78): JeeLive's exam facts in Matched's words read as NEET's (one paper, no shifts, the All India series). JeeLive: as written.
const NL = [[/January din/g, 'NEET paper din'], [/\b2027 Jan Attempt\b/g, `${PROFILE.key} 2027`], [/\bJan Attempt\b/g, `${PROFILE.key} paper`], [/\bJanuary\b/g, 'NEET paper'],
 [/\bJEE Main\b/g, PROFILE.key], [/\bJEE\b/g, 'NEET'], [/MCQ\s*\/\s*numerical/gi, 'MCQ'], [/\bnumerical\b/gi, 'MCQ'], [/\bShifts\b/g, 'Papers'], [/\bShift\b/g, 'Paper'],
 [/\bshifts\b/g, 'papers'], [/\bshift\b/g, 'paper'], [/\bAITS\b/g, 'Series']];
export const nl = HAS_SHIFTS ? (t => t) : (t => typeof t === 'string' ? NL.reduce((s, [a, b]) => s.replace(a, b), t) : t);
