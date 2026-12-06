/* SEO Phase 1 · pocket 3 (owner, 6 Dec 2026): the JEE Main PYQ Google pages, one markup for the build (scripts/prerender.js) and the app
 * (features/PyqPublic.js). Pure: data in, {path, title, description, crumbs, inner, ld} out. Data: GET /api/public/pyq (only questions the
 * owner's switches and the quality gate let through). Mathematics is KaTeX (HTML + MathML); every other text is escaped. */
const katex = require('katex');

const ORIGIN = 'https://jeelive.ai';
const PYQ = /^\/jee-main\/pyq\/(20\d\d|20\d\d-(jan|apr)-\d{2}-shift-[12])(\/q\d{1,2})?$/;
const SUBJECTS = ['Physics', 'Chemistry', 'Mathematics'];
const LETTERS = 'ABCD';
const esc = s => String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const a = (to, text, cls) => `<a${cls ? ` class="${cls}"` : ''} href="${esc(to)}">${text}</a>`;

/** Text with $…$ / $$…$$ mathematics -> HTML (the same split as components/QuestionContent.js MathText). */
function math(text) {
  return String(text || '').split(/(\$\$[\s\S]+?\$\$|\$[^$\n]+?\$)/g).map(p => (p.startsWith('$') && p.length > 1
    ? katex.renderToString(p.replace(/^\$\$?|\$\$?$/g, ''), {throwOnError: false, displayMode: p.startsWith('$$'), trust: false, output: 'htmlAndMathml'})
    : esc(p).replace(/\n/g, '<br/>'))).join('');
}

/** Plain words for titles, descriptions and JSON-LD: common symbols become Unicode, other LaTeX commands lose their backslash, braces and $ go. */
const SYM = {alpha: 'α', beta: 'β', gamma: 'γ', delta: 'δ', Delta: 'Δ', epsilon: 'ε', varepsilon: 'ε', theta: 'θ', lambda: 'λ', mu: 'μ', nu: 'ν', pi: 'π',
  rho: 'ρ', sigma: 'σ', Sigma: 'Σ', tau: 'τ', phi: 'φ', omega: 'ω', Omega: 'Ω', circ: '°', times: '×', cdot: '·', le: '≤', leq: '≤', ge: '≥', geq: '≥',
  neq: '≠', ne: '≠', approx: '≈', infty: '∞', sqrt: '√', int: '∫', sum: 'Σ', to: '→', rightarrow: '→', pm: '±', propto: '∝', degree: '°'};
const plain = t => String(t || '').replace(/\$/g, '').replace(/\^\s*\{?\\circ\}?/g, '°').replace(/\\(left|right|displaystyle|mathrm|text|operatorname)\b/g, '')
  .replace(/\\frac\{([^{}]*)\}\{([^{}]*)\}/g, '($1)/($2)').replace(/\\([a-zA-Z]+)/g, (m, w) => SYM[w] || w).replace(/\\[,;:! ]/g, ' ')
  .replace(/[{}]/g, '').replace(/\s+/g, ' ').trim();
const cut = (t, n) => (t.length > n ? t.slice(0, n - 1).replace(/\s+\S*$/, '') + '…' : t);
/** The start of a text with maths, cut only between pieces so no $…$ is broken, then drawn by math(). */
const mathCut = (t, n) => {
  let out = '', len = 0;
  for (const p of String(t || '').split(/(\$\$[\s\S]+?\$\$|\$[^$\n]+?\$)/g)) {
    if (!p) continue;
    if (len + p.length > n && len) return math(out) + '…';
    out += p.startsWith('$') || len + p.length <= n ? p : cut(p, n - len);
    len += p.length;
  }
  return math(out);
};

const yearPath = y => `/jee-main/pyq/${y}`;
const paperPath = p => `/jee-main/pyq/${p.slug}`;
const qPath = (p, n) => `/jee-main/pyq/${p.slug}/q${n}`;
const picture = (p, n, part) => `/api/media/pyq/${p.slug}/${n}/${part}.webp`;
const crumbsOf = list => `<nav class="seo-crumbs" aria-label="Breadcrumb"><ol>${list.map(([n, to], i) => `<li>${i < list.length - 1 ? a(to, esc(n)) : `<span aria-current="page">${esc(n)}</span>`}</li>`).join('')}</ol></nav>`;
const keyText = (q, p) => (q.type === 'mcq' ? q.answer.map(k => `(${k})`).join(' or ') : q.answer.join(' or '));
const more = (subject, p) => `<section class="seo-section seo-more card"><h2>Keep practising, free</h2><ul class="seo-hubs">`
  + `<li>${a('/jee-main/pyq', 'JEE Main PYQ papers with solutions')}</li>`
  + (p ? `<li>${a(paperPath(p), esc(`All questions of ${p.name}`))}</li><li>${a(yearPath(p.year), esc(`JEE Main ${p.year} papers, shift-wise`))}</li>` : '')
  + (subject ? `<li>${a('/jee-main/chapter-wise/' + subject.toLowerCase(), esc(`JEE Main ${subject} chapter-wise tests`))}</li>` : '')
  + `<li>${a('/jee-main/2027', 'JEE Main 2027: dates, syllabus and practice plan')}</li><li>${a('/exams/jee-main/pyq', 'Sit a full PYQ paper as a timed test (free sign-in)')}</li></ul></section>`;
const org = {'@type': 'Organization', name: 'JEELIVE.AI', url: ORIGIN + '/'};

function questionPage(p, q, prev, next) {
  const name = `${p.name}, Question ${q.n}`;
  // Try It Free (pocket 6): options are buttons, a numerical question has a box; src/seo/pyqTry.js checks the answer in the page
  const opts = q.type === 'mcq'
    ? `<p class="pyq-try-note">Pick an option to check your answer. Free, no sign-in.</p><ol type="A" class="seo-options pyq-options">${q.options.map((o, i) => `<li data-key="${LETTERS[i]}"><button type="button" class="pyq-opt" data-key="${LETTERS[i]}" data-testid="pyq-option-${LETTERS[i]}"><span class="pyq-opt-key">${LETTERS[i]}</span><span class="pyq-opt-text">${math(o)}</span></button></li>`).join('')}</ol>`
    : `<form class="pyq-try-num" data-testid="pyq-num-form"><label for="pyq-num-${q.n}">Numerical answer: type your value and check it. Free, no sign-in.</label>`
      + `<span class="pyq-num-row"><input id="pyq-num-${q.n}" name="answer" type="text" inputmode="decimal" autocomplete="off" data-testid="pyq-num-input"/>`
      + '<button type="submit" class="btn btn-primary pyq-num-check" data-testid="pyq-num-check">Check</button></span></form>';
  const verdict = '<p class="pyq-verdict" role="status" aria-live="polite" data-testid="pyq-verdict"></p>';
  const s = q.solution;
  const steps = `<ol class="pyq-steps">${s.steps.map(x => `<li>${x.title ? `<strong>${esc(x.title)}.</strong> ` : ''}${math(x.work)}</li>`).join('')}</ol>`;
  const sol = `<div class="pyq-solution"><p class="pyq-key"><b>Answer: ${esc(keyText(q))}</b> (the paper's answer key)</p>`
    + (s.concept ? `<p><b>Concept:</b> ${math(s.concept)}</p>` : '') + `<h3>Step-by-step solution</h3>${steps}`
    + (s.insight ? `<p><b>Key step:</b> ${math(s.insight)}</p>` : '') + (s.shortcut ? `<p><b>Shortcut:</b> ${math(s.shortcut)}</p>` : '')
    + (q.pictures.s ? `<figure class="pyq-figure"><img src="${picture(p, q.n, 's')}" alt="${esc(`Original solution of ${name}`)}" loading="lazy" decoding="async"/><figcaption>The paper's original solution</figcaption></figure>` : '') + '</div>';
  const nav = `<nav class="pyq-nav" aria-label="Questions of this paper">${prev ? a(qPath(p, prev.n), esc(`← Question ${prev.n} (${prev.subject})`), 'pyq-prev') : '<span></span>'}`
    + a(paperPath(p), esc(`All questions of ${p.name}`), 'pyq-all') + (next ? a(qPath(p, next.n), esc(`Question ${next.n} (${next.subject}) →`), 'pyq-next') : '<span></span>') + '</nav>';
  const crumbs = [['Home', '/'], ['JEE Main PYQ', '/jee-main/pyq'], [String(p.year), yearPath(p.year)], [`${p.date} Shift ${p.shift}`, paperPath(p)], [`Q${q.n}`, null]];
  const inner = crumbsOf(crumbs) + `<header class="seo-hero pyq-hero"><span class="eyebrow">${esc(`JEE MAIN ${p.year} · ${p.date.toUpperCase()} · SHIFT ${p.shift} · ${q.subject.toUpperCase()}`)}</span>`
    + `<h1>${esc(`JEE Main ${p.date} Shift ${p.shift}, Question ${q.n} (${q.subject})`)}</h1>`
    + `<p class="pyq-meta">${esc([q.chapter, q.topic, q.type === 'mcq' ? 'Multiple choice' : 'Numerical'].filter(Boolean).join(' · '))}</p></header>`
    + `<article class="seo-section card pyq-q" data-type="${q.type}" data-answer="${esc(q.answer.join(','))}"><h2>Question</h2><div class="pyq-stem">${math(q.stem)}</div>`
    + (q.visual ? `<p class="pyq-visual"><b>Figure:</b> ${math(q.visual)}</p>` : '')
    + (q.pictures.q ? `<figure class="pyq-figure"><img src="${picture(p, q.n, 'q')}" alt="${esc(`${name} as printed: ${cut(plain(q.stem), 140)}`)}" loading="lazy" decoding="async"/><figcaption>As printed in the paper</figcaption></figure>` : '')
    + opts + verdict + '</article>'
    + `<section class="seo-section card pyq-answer"><details class="pyq-reveal"><summary data-testid="pyq-solution-toggle">Answer and step-by-step solution</summary>${sol}</details></section>`
    + nav + more(q.subject, p);
  const text = plain(q.stem), explain = cut(plain([s.concept, ...s.steps.map(x => x.work)].filter(Boolean).join(' ')), 1500);
  const correct = q.answer.map(k => (q.type === 'mcq' ? {'@type': 'Answer', position: LETTERS.indexOf(k) + 1, text: plain(q.options[LETTERS.indexOf(k)]) || k} : {'@type': 'Answer', text: k}))
    .map(x => ({...x, answerExplanation: {'@type': 'Comment', text: explain}}));
  const question = {'@type': 'Question', eduQuestionType: q.type === 'mcq' ? 'Multiple choice' : 'Flashcard', learningResourceType: 'Practice problem', text,
    acceptedAnswer: correct.length === 1 ? correct[0] : correct,
    ...(q.type === 'mcq' ? {suggestedAnswer: q.options.map((o, i) => ({'@type': 'Answer', position: i + 1, text: plain(o)})).filter((_, i) => !q.answer.includes(LETTERS[i]))} : {})};
  return {path: qPath(p, q.n), kind: 'question', crumbs, inner,
    title: `JEE Main ${p.date} Shift ${p.shift} Q${q.n} ${q.subject} Solution | JEELIVE.AI`,
    description: cut(`${q.subject}: ${text}`, 120) + ' Answer and step-by-step solution, free.',
    ld: [{'@context': 'https://schema.org/', '@type': 'Quiz', name: `${name} (${q.subject})`, about: {'@type': 'Thing', name: q.chapter || q.subject},
      educationalAlignment: [{'@type': 'AlignmentObject', alignmentType: 'educationalSubject', targetName: q.subject}], educationalLevel: 'JEE Main',
      inLanguage: 'en-IN', publisher: org, hasPart: [question]}]};
}

function paperPage(p) {
  const by = SUBJECTS.map(sub => [sub, p.questions.filter(q => q.subject === sub)]).filter(([, qs]) => qs.length);
  const lists = by.map(([sub, qs]) => `<section class="seo-section card"><h2>${esc(sub)} (${qs.length})</h2><ul class="seo-list pyq-list">${qs.map(q => `<li>${a(qPath(p, q.n), `Question ${q.n}: ${mathCut(q.stem, 90)}`)}</li>`).join('')}</ul></section>`).join('');
  const key = `<section class="seo-section card"><h2>Answer key</h2><table class="pyq-keys"><thead><tr><th>Question</th><th>Subject</th><th>Answer</th></tr></thead><tbody>`
    + p.questions.map(q => `<tr><td>${a(qPath(p, q.n), 'Q' + q.n)}</td><td>${esc(q.subject)}</td><td>${esc(keyText(q))}</td></tr>`).join('') + '</tbody></table></section>';
  const crumbs = [['Home', '/'], ['JEE Main PYQ', '/jee-main/pyq'], [String(p.year), yearPath(p.year)], [`${p.date} Shift ${p.shift}`, null]];
  const inner = crumbsOf(crumbs) + `<header class="seo-hero"><span class="eyebrow">${esc(`JEE MAIN ${p.year} · ${p.session.toUpperCase()} SESSION`)}</span><h1>${esc(`${p.name}: questions, answer key and solutions`)}</h1>`
    + `<p>${esc(`${p.questions.length} of the paper's ${p.total} questions are here with their full text, the answer key and a step-by-step solution. More appear as each one is checked.`)}</p>`
    + `<div class="seo-cta">${a('/exams/jee-main/pyq', 'Sit this paper as a timed test', 'jeelive-button btn btn-primary')}</div></header>` + lists + key + more(null, null);
  return {path: paperPath(p), kind: 'paper', crumbs, inner, title: `JEE Main ${p.date} Shift ${p.shift} Paper with Solutions | JEELIVE.AI`,
    description: `JEE Main ${p.date} Shift ${p.shift}: ${p.questions.length} questions with the answer key and step-by-step solutions, free.`,
    ld: [{'@context': 'https://schema.org', '@type': 'ItemList', name: `${p.name} questions`, itemListElement: p.questions.map((q, i) => ({'@type': 'ListItem', position: i + 1, url: ORIGIN + qPath(p, q.n), name: `Question ${q.n} (${q.subject})`}))}]};
}

function yearPage(year, papers) {
  const crumbs = [['Home', '/'], ['JEE Main PYQ', '/jee-main/pyq'], [String(year), null]];
  const inner = crumbsOf(crumbs) + `<header class="seo-hero"><span class="eyebrow">JEE MAIN · PREVIOUS YEAR PAPERS</span><h1>${esc(`JEE Main ${year} PYQ papers, shift-wise, with solutions`)}</h1>`
    + `<p>${esc(`Every JEE Main ${year} shift on JEELIVE.AI with its questions, answer keys and step-by-step solutions.`)}</p></header>`
    + `<section class="seo-section card"><h2>${esc(`JEE Main ${year} papers (${papers.length})`)}</h2><ul class="seo-list">${papers.map(p => `<li>${a(paperPath(p), esc(p.name))}<em> — ${p.ready} questions with solutions</em></li>`).join('')}</ul></section>` + more(null, null);
  return {path: yearPath(year), kind: 'year', crumbs, inner, title: `JEE Main ${year} PYQ Papers with Solutions, Shift-wise | JEELIVE.AI`,
    description: `All JEE Main ${year} shifts: questions with the answer key and step-by-step solutions, free on JEELIVE.AI.`,
    ld: [{'@context': 'https://schema.org', '@type': 'ItemList', name: `JEE Main ${year} papers`, itemListElement: papers.map((p, i) => ({'@type': 'ListItem', position: i + 1, url: ORIGIN + paperPath(p), name: p.name}))}]};
}

/** Every page the data allows: years (from summaries), then each paper with full questions and its question pages. */
function pagesOf(papers) {
  const out = [];
  [...new Set(papers.map(p => p.year))].sort((x, y) => y - x).forEach(y => out.push(yearPage(y, papers.filter(p => p.year === y))));
  papers.filter(p => p.questions && p.questions.some(q => q.stem)).forEach(p => {
    out.push(paperPage(p));
    p.questions.forEach((q, i) => out.push(questionPage(p, q, p.questions[i - 1], p.questions[i + 1])));
  });
  return out;
}

module.exports = {ORIGIN, PYQ, pagesOf, math, plain};
