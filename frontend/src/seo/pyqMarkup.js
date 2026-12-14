/* SEO Phase 1 · pocket 3 (owner, 6 Dec 2026): the JEE Main PYQ Google pages, one markup for the build (scripts/prerender.js) and the app
 * (features/PyqPublic.js). Pure: data in, {path, title, description, crumbs, inner, ld} out. Data: GET /api/public/pyq (only questions the
 * owner's switches and the quality gate let through). Mathematics is KaTeX (HTML + MathML); every other text is escaped. */
const katex = require('katex');
const CONTACT = ((require('./pages.json').pages || []).find(x => x.path === '/contact') || {}).contact || {};

const ORIGIN = 'https://jeelive.ai';
// groups: 1 year or paper, 3 /q<n>; 4 subject, 5 chapter (pocket 7: /jee-main/pyq/physics, /jee-main/pyq/physics/<chapter>)
const PYQ = /^\/jee-main\/pyq\/(?:(20\d\d|20\d\d-(jan|apr)-\d{2}-shift-[12])(\/q\d{1,2})?|(physics|chemistry|mathematics)(?:\/([a-z0-9-]{1,80}))?)$/;
const SUBJECTS = ['Physics', 'Chemistry', 'Mathematics'];
const LETTERS = 'ABCD';
// the PYQ import's stand-in for "see the solution picture" (backend seo_pyq.STAND_IN): a build answered by an older server still never shows it
const STAND_IN = /^\s*The original supplied explanation or key is shown in the source regions\.\s*$/;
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
const subjectPath = s => `/jee-main/pyq/${s}`;
const chapterPath = (s, c) => `/jee-main/pyq/${s}/${c}`;
const subjectSlug = name => String(name || '').toLowerCase();
const crumbsOf = list => `<nav class="seo-crumbs" aria-label="Breadcrumb"><ol>${list.map(([n, to], i) => `<li>${i < list.length - 1 ? a(to, esc(n)) : `<span aria-current="page">${esc(n)}</span>`}</li>`).join('')}</ol></nav>`;
const keyText = (q, p) => (q.type === 'mcq' ? q.answer.map(k => `(${k})`).join(' or ') : q.answer.join(' or '));
const more = (subject, p, q) => `<section class="seo-section seo-more card"><h2>Keep practising, free</h2><ul class="seo-hubs">`
  + (q && q.chapter_slug ? `<li>${a(chapterPath(subjectSlug(q.subject), q.chapter_slug), esc(`${q.chapter}: all JEE Main PYQs`))}</li><li>${a(subjectPath(subjectSlug(q.subject)), esc(`JEE Main ${q.subject} PYQ, chapter-wise`))}</li>` : '')
  + `<li>${a('/jee-main/pyq', 'JEE Main PYQ papers with solutions')}</li>`
  + (p ? `<li>${a(paperPath(p), esc(`All questions of ${p.name}`))}</li><li>${a(yearPath(p.year), esc(`JEE Main ${p.year} papers, shift-wise`))}</li>` : '')
  + (subject ? `<li>${a('/jee-main/chapter-wise/' + subject.toLowerCase(), esc(`JEE Main ${subject} chapter-wise tests`))}</li>` : '')
  + `<li>${a('/jee-main/2027', 'JEE Main 2027: dates, syllabus and practice plan')}</li><li>${a('/exams/jee-main/pyq', 'Sit a full PYQ paper as a timed test (free sign-in)')}</li>`
  + `<li>${a('/how-we-check', 'How we check every PYQ solution')}</li></ul></section>`;
// pocket 8: under every solution, an email with the page filled in (the Contact page's address) and the page on how solutions are checked
const report = (name, path) => '<p class="pyq-report">' + (CONTACT.email ? `<a href="mailto:${esc(CONTACT.email)}?subject=${encodeURIComponent(`Mistake: ${name}`)}&amp;body=${encodeURIComponent(`Page: ${ORIGIN}${path}\n\nWhat looks wrong:\n`)}" data-testid="pyq-report-mistake">Report a mistake</a> · ` : '')
  + '<a href="/how-we-check" data-testid="pyq-how-we-check">How we check solutions</a></p>';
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
  // pocket 6b: real JEELIVE students' first attempts, only from 30 students up (the API leaves it out below that)
  const stats = q.students ? `<p class="pyq-stats" data-testid="pyq-stats">On JEELIVE, <b>${Math.round(Number(q.students.right))}%</b> of ${Math.round(Number(q.students.answered))} students got this right in their first attempt at this paper.</p>` : '';
  const s = {...q.solution, own: STAND_IN.test(q.solution.own || '') ? '' : q.solution.own}, own = !s.steps.length;   // own: the owner's "Sirf mera hal dikhao" left only the paper's own solution
  const steps = `<ol class="pyq-steps">${s.steps.map(x => `<li>${x.title ? `<strong>${esc(x.title)}.</strong> ` : ''}${math(x.work)}</li>`).join('')}</ol>`;
  const sol = `<div class="pyq-solution"><p class="pyq-key"><b>Answer: ${esc(keyText(q))}</b> (the paper's answer key)</p>`
    + (own ? '<h3>Solution</h3>' + (s.own ? `<div class="pyq-own" data-testid="pyq-own-solution">${math(s.own)}</div>` : '')
      : (s.concept ? `<p><b>Concept:</b> ${math(s.concept)}</p>` : '') + `<h3>Step-by-step solution</h3>${steps}`
      + (s.insight ? `<p><b>Key step:</b> ${math(s.insight)}</p>` : '') + (s.shortcut ? `<p><b>Shortcut:</b> ${math(s.shortcut)}</p>` : ''))
    + (q.pictures.s ? `<figure class="pyq-figure"><img src="${picture(p, q.n, 's')}" alt="${esc(`Original solution of ${name}`)}" loading="lazy" decoding="async"/><figcaption>The paper's original solution</figcaption></figure>` : '') + '</div>';
  const nav = `<nav class="pyq-nav" aria-label="Questions of this paper">${prev ? a(qPath(p, prev.n), esc(`← Question ${prev.n} (${prev.subject})`), 'pyq-prev') : '<span></span>'}`
    + a(paperPath(p), esc(`All questions of ${p.name}`), 'pyq-all') + (next ? a(qPath(p, next.n), esc(`Question ${next.n} (${next.subject}) →`), 'pyq-next') : '<span></span>') + '</nav>';
  const crumbs = [['Home', '/'], ['JEE Main PYQ', '/jee-main/pyq'], [String(p.year), yearPath(p.year)], [`${p.date} Shift ${p.shift}`, paperPath(p)], [`Q${q.n}`, null]];
  const inner = crumbsOf(crumbs) + `<header class="seo-hero pyq-hero"><span class="eyebrow">${esc(`JEE MAIN ${p.year} · ${p.date.toUpperCase()} · SHIFT ${p.shift} · ${q.subject.toUpperCase()}`)}</span>`
    + `<h1>${esc(`JEE Main ${p.date} Shift ${p.shift}, Question ${q.n} (${q.subject})`)}</h1>`
    + `<p class="pyq-meta">${[q.chapter_slug ? a(chapterPath(subjectSlug(q.subject), q.chapter_slug), esc(q.chapter)) : esc(q.chapter), esc(q.topic), q.type === 'mcq' ? 'Multiple choice' : 'Numerical'].filter(Boolean).join(' · ')}</p></header>`
    + `<article class="seo-section card pyq-q" data-type="${q.type}" data-answer="${esc(q.answer.join(','))}"><h2>Question</h2><div class="pyq-stem">${math(q.stem)}</div>`
    + (q.visual ? `<p class="pyq-visual"><b>Figure:</b> ${math(q.visual)}</p>` : '')
    + (q.pictures.q ? `<figure class="pyq-figure"><img src="${picture(p, q.n, 'q')}" alt="${esc(`${name} as printed: ${cut(plain(q.stem), 140)}`)}" loading="lazy" decoding="async"/><figcaption>As printed in the paper</figcaption></figure>` : '')
    + stats + opts + verdict + '</article>'
    + `<section class="seo-section card pyq-answer"><details class="pyq-reveal"><summary data-testid="pyq-solution-toggle">Answer and step-by-step solution</summary>${sol}</details>${report(name, qPath(p, q.n))}</section>`
    + nav + more(q.subject, p, q);
  const text = plain(q.stem), explain = cut(plain([s.concept, ...s.steps.map(x => x.work), s.own].filter(Boolean).join(' ')), 1500);
  const correct = q.answer.map(k => (q.type === 'mcq' ? {'@type': 'Answer', position: LETTERS.indexOf(k) + 1, text: plain(q.options[LETTERS.indexOf(k)]) || k} : {'@type': 'Answer', text: k}))
    .map(x => (explain ? {...x, answerExplanation: {'@type': 'Comment', text: explain}} : x));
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
  const lists = by.map(([sub, qs]) => `<section class="seo-section card"><h2>${esc(sub)} (${qs.length})</h2><ul class="seo-list pyq-list">${qs.map(q => `<li>${a(qPath(p, q.n), `Question ${q.n}: ${mathCut(q.stem, 90)}`)}</li>`).join('')}</ul>`
    + (qs.some(q => q.chapter_slug) ? `<p class="pyq-note">${a(subjectPath(subjectSlug(sub)), esc(`JEE Main ${sub} PYQ, chapter-wise`))}</p>` : '') + '</section>').join('');
  const key = `<section class="seo-section card"><h2>Answer key</h2><table class="pyq-keys"><thead><tr><th>Question</th><th>Subject</th><th>Answer</th></tr></thead><tbody>`
    + p.questions.map(q => `<tr><td>${a(qPath(p, q.n), 'Q' + q.n)}</td><td>${esc(q.subject)}</td><td>${esc(keyText(q))}</td></tr>`).join('') + '</tbody></table></section>';
  const crumbs = [['Home', '/'], ['JEE Main PYQ', '/jee-main/pyq'], [String(p.year), yearPath(p.year)], [`${p.date} Shift ${p.shift}`, null]];
  const inner = crumbsOf(crumbs) + `<header class="seo-hero"><span class="eyebrow">${esc(`JEE MAIN ${p.year} · ${p.session.toUpperCase()} SESSION`)}</span><h1>${esc(`${p.name}: questions, answer key and solutions`)}</h1>`
    + `<p>${esc(`${p.questions.length} of the paper's ${p.total} questions are here with their full text, the answer key and a step-by-step solution. More appear as each one is checked.`)}</p>`
    + `<div class="seo-cta">${a('/exams/jee-main/pyq', 'Sit this paper as a timed test', 'jeelive-button btn btn-primary')}`
    + `<a class="gd-go" href="/login?next=${encodeURIComponent(paperPath(p))}" data-pyq-pdf="1" data-testid="pyq-pdf">Save as PDF (free sign-in)</a></div></header>` + lists + key + more(null, null);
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

/* pocket 7: chapter-wise. Data: GET /api/public/pyq/subject/<s>[/<chapter>] (or the build's full list). "How often" is counted only from
 * papers whose every question is read and tagged (papers_counted); until then the page says so instead of guessing. */
const COUNT_NOTE = n => `Counted from ${n} JEE Main ${n === 1 ? 'paper' : 'papers'} whose every question is read and tagged. More papers are added as they are read.`;

function subjectPage(s) {
  const counted = s.papers_counted > 0, live = s.chapters.filter(c => c.slug);
  const rows = s.chapters.map(c => `<tr><td>${c.slug ? a(chapterPath(s.slug, c.slug), esc(c.name)) : esc(c.name)}</td><td>${c.count}</td>`
    + (counted ? `<td>${Number(c.weight.per_paper).toFixed(1)}</td><td>${c.weight.share}%</td>` : '') + '</tr>').join('');
  const table = `<section class="seo-section card"><h2>${esc(`${s.subject} chapters`)}</h2><table class="pyq-keys pyq-weights"><thead><tr><th>Chapter</th><th>PYQs with solutions here</th>`
    + (counted ? '<th>Questions per paper</th><th>Share of the subject</th>' : '') + `</tr></thead><tbody>${rows}</tbody></table>`
    + `<p class="pyq-note">${esc(counted ? COUNT_NOTE(s.papers_counted) : 'How often each chapter comes appears here once whole papers are read and tagged.')}</p></section>`;
  const crumbs = [['Home', '/'], ['JEE Main PYQ', '/jee-main/pyq'], [s.subject, null]];
  const inner = crumbsOf(crumbs) + `<header class="seo-hero"><span class="eyebrow">${esc(`JEE MAIN PYQ · ${s.subject.toUpperCase()} · CHAPTER-WISE`)}</span><h1>${esc(`JEE Main ${s.subject} PYQ, chapter-wise, with solutions`)}</h1>`
    + `<p>${esc(`${live.length} ${s.subject} ${live.length === 1 ? 'chapter' : 'chapters'} with JEE Main previous year questions, each with the answer key and a step-by-step solution. Free, no sign-in.`)}</p>`
    + `<div class="seo-cta">${a(`/jee-main/chapter-wise/${s.slug}`, esc(`${s.subject} chapter-wise tests`), 'jeelive-button btn btn-primary')}</div></header>` + table + more(s.subject, null);
  return {path: subjectPath(s.slug), kind: 'subject', crumbs, inner, title: `JEE Main ${s.subject} PYQ Chapter-wise with Solutions | JEELIVE.AI`,
    description: cut(`JEE Main ${s.subject} previous year questions, chapter-wise: ${live.map(c => c.name).join(', ')}. Answer key and step-by-step solutions, free.`, 155),
    ld: [{'@context': 'https://schema.org', '@type': 'ItemList', name: `JEE Main ${s.subject} PYQ chapters`, itemListElement: live.map((c, i) => ({'@type': 'ListItem', position: i + 1, url: ORIGIN + chapterPath(s.slug, c.slug), name: c.name}))}]};
}

function chapterPage(s, c) {
  const counted = s.papers_counted > 0 && c.weight;
  const list = `<section class="seo-section card"><h2>${esc(`${c.name}: JEE Main questions (${c.questions.length})`)}</h2><ul class="seo-list pyq-list">`
    + c.questions.map(q => `<li>${a(`/jee-main/pyq/${q.paper}/q${q.n}`, `${esc(`${q.date} Shift ${q.shift}, Q${q.n}`)}: ${mathCut(q.stem, 90)}`)}</li>`).join('') + '</ul></section>';
  const weight = `<section class="seo-section card"><h2>${esc(`How often ${c.name} comes in JEE Main`)}</h2>` + (counted
    ? `<table class="pyq-keys pyq-weights"><thead><tr><th>Year</th><th>Papers counted</th><th>Questions</th><th>Per paper</th></tr></thead><tbody>${c.years.map(y => `<tr><td>${y.year}</td><td>${y.papers}</td><td>${y.questions}</td><td>${(y.questions / y.papers).toFixed(1)}</td></tr>`).join('')}</tbody></table>`
      + `<p class="pyq-note">${esc(`${c.weight.share}% of the ${s.subject} questions in these papers. ${COUNT_NOTE(s.papers_counted)}`)}</p>`
    : `<p class="pyq-note">${esc('This appears here once whole papers are read and tagged.')}</p>`) + '</section>';
  const others = s.chapters.filter(x => x.slug && x.slug !== c.slug).slice(0, 8);
  const crumbs = [['Home', '/'], ['JEE Main PYQ', '/jee-main/pyq'], [s.subject, subjectPath(s.slug)], [c.name, null]];
  const inner = crumbsOf(crumbs) + `<header class="seo-hero"><span class="eyebrow">${esc(`JEE MAIN PYQ · ${s.subject.toUpperCase()} · CHAPTER-WISE`)}</span><h1>${esc(`${c.name}: JEE Main PYQ with solutions`)}</h1>`
    + `<p>${esc(`${c.questions.length} ${c.name} questions from JEE Main papers, each with the answer key and a step-by-step solution. Free, no sign-in.`)}</p>`
    + `<div class="seo-cta">${a(`/jee-main/chapter-wise/${s.slug}`, esc(`${s.subject} chapter-wise tests`), 'jeelive-button btn btn-primary')}</div></header>` + list + weight
    + (others.length ? `<section class="seo-section card"><h2>${esc(`More ${s.subject} chapters`)}</h2><ul class="seo-hubs">${others.map(x => `<li>${a(chapterPath(s.slug, x.slug), esc(x.name))}</li>`).join('')}</ul></section>` : '')
    + more(s.subject, null);
  return {path: chapterPath(s.slug, c.slug), kind: 'chapter', crumbs, inner, title: `${c.name} JEE Main PYQ with Solutions (${s.subject}) | JEELIVE.AI`,
    description: cut(`${c.name} (${s.subject}): ${c.questions.length} JEE Main previous year questions with the answer key and step-by-step solutions, free.`, 155),
    ld: [{'@context': 'https://schema.org', '@type': 'ItemList', name: `${c.name} JEE Main PYQ`, itemListElement: c.questions.map((q, i) => ({'@type': 'ListItem', position: i + 1, url: ORIGIN + `/jee-main/pyq/${q.paper}/q${q.n}`, name: `${q.date} Shift ${q.shift}, Question ${q.n}`}))}]};
}

/** Each subject page, then the page of every chapter whose questions came with the data. */
function subjectPagesOf(subjects) {
  const out = [];
  (subjects || []).forEach(s => {
    out.push(subjectPage(s));
    s.chapters.filter(c => c.slug && c.questions).forEach(c => out.push(chapterPage(s, c)));
  });
  return out;
}

/** pocket 11: the paper as one printable document (question, options, answer, solution) for "Save as PDF" after the free sign-in. */
function printOf(p) {
  const items = p.questions.map(q => `<section class="pp-q"><h2>${esc(`Question ${q.n} · ${q.subject}`)}</h2><div>${math(q.stem)}</div>`
    + (q.visual ? `<p><b>Figure:</b> ${math(q.visual)}</p>` + (q.pictures.q ? `<img src="${picture(p, q.n, 'q')}" alt="${esc(`Question ${q.n} as printed`)}"/>` : '') : '')
    + (q.type === 'mcq' ? `<ol class="pp-opts">${q.options.map((o, i) => `<li><b>(${LETTERS[i]})</b> ${math(o)}</li>`).join('')}</ol>` : '')
    + `<p><b>Answer: ${esc(keyText(q))}</b> (the paper's answer key)</p>`
    + (q.solution.steps.length ? `<ol class="pp-steps">${q.solution.steps.map(x => `<li>${x.title ? `<b>${esc(x.title)}.</b> ` : ''}${math(x.work)}</li>`).join('')}</ol>`
      : (q.solution.own ? `<div>${math(q.solution.own)}</div>` : '') + (q.pictures.s ? `<img src="${picture(p, q.n, 's')}" alt="${esc(`Solution of question ${q.n}`)}"/>` : '')) + '</section>').join('');
  return `<header class="pp-head"><h1>${esc(`${p.name}: questions, answers and solutions`)}</h1>`
    + `<p>${esc(`${p.questions.length} of the paper's ${p.total} questions · jeelive.ai${paperPath(p)}`)}</p></header>${items}`;
}

module.exports = {ORIGIN, PYQ, pagesOf, subjectPagesOf, printOf, math, plain};
