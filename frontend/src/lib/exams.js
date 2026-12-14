// MACHINE: the exams the code knows; the site's own list and home exam are LOCAL in exam-site.json (JeeLive default when a key is missing).
import SITE from '../exam-site.json';
const KNOWN = [
  {slug:'jee-main', name:'JEE Main', short:'JEE', eyebrow:'YOUR IIT / NIT PATHWAY', description:'Build your foundation. Then bring it all together.', subjects:['Physics','Chemistry','Mathematics']},
  {slug:'bitsat', name:'BITSAT', short:'BITS', eyebrow:'YOUR BITS PATHWAY', description:'Make every concept count. Find your pace.', subjects:['Physics','Chemistry','Mathematics','English','Logical reasoning']},
  {slug:'comedk', name:'COMEDK', short:'COMEDK', eyebrow:'YOUR ENGINEERING PATHWAY', description:'Focus on the fundamentals. Move forward with clarity.', subjects:['Physics','Chemistry','Mathematics']},
  {slug:'neet-ug', name:'NEET UG', short:'NEET', eyebrow:'YOUR MBBS PATHWAY', description:'Build your foundation. Then bring it all together.', subjects:['Physics','Chemistry','Botany','Zoology']},
];
const BUILTIN = SITE.builtin || ['jee-main','bitsat','comedk'];
export const EXAMS = KNOWN.filter(e=>BUILTIN.includes(e.slug));
export const HOME_EXAM = SITE.home || 'jee-main';
export const EXAM_SHIFTS = SITE.shifts ?? true;   // JEE papers carry a shift; NEET is one paper a year
export const pyqTitle = (exam, year) => SITE.pyq_title && /^\d{4}$/.test(String(year||'')) ? SITE.pyq_title.replace('{exam}', exam).replace('{year}', year) : '';
export const RETIRED_EXAMS = KNOWN.map(e=>e.slug).filter(slug=>!BUILTIN.includes(slug));   // in code, never routed for students
const CUSTOM = new Map();
export const registerExams = items => items.forEach(e => {
  if (!e.builtin) CUSTOM.set(e.slug, {slug:e.slug, key:e.key, name:e.name, short:e.short, eyebrow:`YOUR ${e.short.toUpperCase()} PATHWAY`, description:'Your tests, organised in one place.', subjects:e.subjects, color:e.color, shown:e.shown, custom:true});
});
export const examBySlug = slug => EXAMS.find(e=>e.slug===slug) || CUSTOM.get(slug);
export const examByName = name => EXAMS.find(e=>e.name===name) || [...CUSTOM.values()].find(e=>e.key===name||e.name===name);
export const safeExamReturn = (path, fallback) => typeof path==='string' && (/^\/exams\/[a-z0-9-]{2,48}\/[a-z0-9-]{2,48}(\?[^#]*)?$/.test(path)||/^\/series\/[a-z0-9-]{2,80}(\?[^#]*)?$/.test(path)||/^\/series\/all-india-[a-z]+\/analysis(\/[A-Za-z0-9_-]{1,80})?$/.test(path)||/^\/profile(\?[^#]*)?$/.test(path)) ? path : fallback;
// MACHINE: the home exam's All India series constant, in one place (back: backend/tejas/series_const.py). JeeLive's JEE series is the
// default; a site sets its own under "series" in exam-site.json (LOCAL; NeetLive: /series/all-india-neet, placeholder dates).
const JEE_SERIES_CFG = {slug:'all-india-jee', id:'all-india-jee-2026-27', title:'All India JEE Mains Test Series', short:'All India JEE Mains', days:50,
  dates:'9 Dec 2026 – 27 Jan 2027', start:'9 December 2026', start_short:'9 Dec', dates_short:'9 Dec – 27 Jan', placeholder:false};
// Another site's series never borrows JeeLive's dates: its missing date words stay empty.
export const SERIES = SITE.series ? {...JEE_SERIES_CFG, title:'', short:'', dates:'', start:'', start_short:'', dates_short:'', ...SITE.series} : JEE_SERIES_CFG;
export const OLD_SERIES_SLUG = JEE_SERIES_CFG.slug;   // JeeLive's address: on another site it only redirects to SERIES_PATH
export const SERIES_PATH = '/series/' + SERIES.slug;
export const JEE_SERIES = SERIES.id;   // name kept: the home exam's series id
// Phase 55: the dates come from ONE source, the server's series days (the owner's date editor). The LOCAL words above are only the first
// paint before the first answer; the last answer is kept so a reload paints the owner's dates at once. applySeriesWords updates them all.
const DAYS_KEY = 'series-days:' + SERIES.id;
const kept = (() => { try { return typeof localStorage === 'undefined' ? null : JSON.parse(localStorage.getItem(DAYS_KEY) || 'null'); } catch (e) { return null; } })();
export let JEE_SERIES_DAYS = SERIES.days;
export let JEE_SERIES_DATES = SERIES.dates;
export let JEE_SERIES_START = SERIES.start;
export let JEE_SERIES_START_SHORT = SERIES.start_short;
export let JEE_SERIES_DATES_SHORT = SERIES.dates_short;
export const applySeriesWords = w => {
  if (!w || !w.days) return false;
  JEE_SERIES_DAYS = w.days; JEE_SERIES_DATES = w.dates; JEE_SERIES_START = w.start; JEE_SERIES_START_SHORT = w.start_short; JEE_SERIES_DATES_SHORT = w.dates_short;
  Object.assign(SERIES, {days: w.days, dates: w.dates, start: w.start, start_short: w.start_short, dates_short: w.dates_short, placeholder: !!w.placeholder});
  try { localStorage.setItem(DAYS_KEY, JSON.stringify(w)); } catch (e) { /* private mode: the next load asks again */ }
  return true;
};
applySeriesWords(kept);
export const seriesPath = id => id===SERIES.id ? SERIES_PATH : '/series/'+id;
export const examPath = name => {const e=examByName(name);return e?'/exams/'+e.slug:'/home'};
