// MACHINE: the home exam's subject profile (JeeLive JEE Main default); a site's own values are LOCAL under "profile" in exam-site.json.
import SITE from '../exam-site.json';

const JEE = { key: 'JEE Main', subjects: ['Physics', 'Chemistry', 'Mathematics'], short: { Physics: 'Physics', Chemistry: 'Chemistry', Mathematics: 'Maths' },
  paper: 75, per_subject: 25, score_name: 'Score 200', score_max: 300, score_ready: true, score_admin_ready: true, levels_ready: true, numerical: true, score_figures: 8 };
export const PROFILE = { ...JEE, ...(SITE.profile || {}) };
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
