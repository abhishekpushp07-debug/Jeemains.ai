// JEE Advanced and WBJEE on the website: Rank predictor, College predictor, Cut off, Target marks and College compare, all answered
// by the app server (2026 official counselling: JoSAA for the IITs, WBJEEB). The tile shows only while the app server answers.
import React, { useEffect, useMemo, useState } from 'react';
import { ChevronRight } from 'lucide-react';
import { Err, Go, Notes, Pager, Panel, Problem, RankSheet, Switch, Tag } from './RankUi';
import { ESTIMATE, fmt, fmtRange } from './rankApi';
import { X_EXAMS, toXBody, useXCall, useXProfile, xApi } from './xApi';
import { Cells, collegeOptions, ProfileFields, RowCard, ScoreFields, XGate, XPicker, YouLine } from './XParts';

const TOOLS = [{ key: 'rank', label: 'Rank' }, { key: 'college', label: 'Colleges' }, { key: 'cutoff', label: 'Cut off' }, { key: 'target', label: 'Target marks' }, { key: 'compare', label: 'Compare' }];
const noScore = p => ({ ...p, marks: '', rank: '', catRank: '', pwdRank: '', jeeRank: '' });

function XRank({ m, onColleges }) {
  const [p, set] = useXProfile(m.exam);
  const [q, setQ] = useState(null), [problem, setProblem] = useState('');
  const t = useXCall(q, b => xApi.estimate(m.exam, b));
  const run = () => { const b = toXBody(m, { ...noScore(p), marks: p.marks }, true); if (typeof b === 'string' || b.marks === undefined) { setProblem(typeof b === 'string' ? b : 'Marks daalo.'); return; } setProblem(''); setQ(b); };
  const d = q && String(q.marks) === String(p.marks).trim() ? t.data : null;
  return <>
    <Panel form title="Your marks" testId="xr-input"><ScoreFields m={m} p={p} set={set} prefix="xr" marksOnly /><ProfileFields m={m} p={p} set={set} prefix="xr" />
      <Problem text={problem} testId="xr-input-error" /><Go label="Predict rank" busy={t.busy} onClick={run} testId="xr-show" /></Panel>
    <Err error={t.error} retry={t.retry} testId="xr-error" />
    {d ? <section className="rk-x-card" data-testid="xr-card"><small className="rk-eyebrow">{`${m.name} ${m.year}`.toUpperCase()} · {d.main ? `${d.from_marks ? 'EXPECTED' : 'YOUR'} ${d.main.label.toUpperCase()}` : 'RANK LIST'}</small>
      <b className="rk-x-big" data-testid="xr-rank">{d.main ? fmtRange(d.main.range) : 'List mein nahi'}</b><small data-testid="xr-summary">{d.summary}</small>
      {(d.lines || []).slice(1).map(l => <small key={l.label}>{l.label}: {fmtRange(l.range)}</small>)}
      {d.sources ? <div className="rk-x-list" data-testid="xr-sources"><b>3 analyses kya kehte hain</b>{d.sources.map((s, i) => <span key={s.label} data-testid={`xr-sources-${i}`}>{s.label}<b>{fmt(s.rank)}</b></span>)}</div> : null}
      {d.qualify ? <div className="rk-x-list" data-testid="xr-qualify"><b>Rank list mein aane ke liye</b>{d.qualify.map(x => <span key={x.label}>{x.label}<b>{x.marks}+ marks</b></span>)}</div> : null}
      <Notes lines={[d.spread, d.check, ...(d.notes || []), ESTIMATE]} testId="xr-notes" />
      <button type="button" className="rk-ghost" onClick={() => onColleges(q.marks)} data-testid="xr-colleges">Is score se colleges dekho <ChevronRight size={15} /></button>
    </section> : null}
  </>;
}

function Item({ it, n, trend, testId, onOpen }) {
  return <button type="button" className={'rk-x-row' + (it.tag ? ' tag-' + it.tag : '')} onClick={onOpen} data-testid={testId}>
    <div className="rk-chips">{n ? <small className="rk-dim">#{n}</small> : null}<Tag tag={it.tag} /><small className="rk-dim">{it.kind} · {it.place}</small></div>
    <b>{it.college}</b><small>{it.branch}{it.degree ? ` (${it.degree})` : ''}</small>
    <small className="rk-dim">{it.path} · closing {fmt(it.close)} {it.rank_type} ({it.round}){it.y25 ? ` · ${trend}: ${fmt(it.y25)}` : ''}</small>
    {it.gap ? <small className="rk-problem">{it.gap}</small> : null}<small>Har round ka cutoff ›</small>
  </button>;
}

function XColleges({ m, handover }) {
  const [p, set] = useXProfile(m.exam);
  const [body, setBody] = useState(null), [problem, setProblem] = useState(''), [kind, setKind] = useState('all'), [group, setGroup] = useState(''), [page, setPage] = useState(1), [sheet, setSheet] = useState(null);
  const show = () => { const b = toXBody(m, p, true); if (typeof b === 'string') { setProblem(b); return; } setProblem(''); setPage(1); setBody(b); };
  useEffect(() => { if (handover) { const b = toXBody(m, { ...p, marks: String(handover), rank: '' }, true); if (typeof b !== 'string') { set({ marks: String(handover), rank: '' }); setBody(b); setPage(1); } } }, [handover]); // eslint-disable-line react-hooks/exhaustive-deps
  const t = useXCall(body ? { ...body, branches: group ? [group] : [], kind, page } : null, b => xApi.predict(m.exam, b));
  const d = t.data;
  return <>
    <Panel form title={`Your ${m.name} score`} testId="xc-input"><ScoreFields m={m} p={p} set={set} prefix="xc" /><ProfileFields m={m} p={p} set={set} prefix="xc" />
      <label className="rk-picker as-select"><span>Branch</span><select value={group} onChange={e => { setGroup(e.target.value); setPage(1); }} data-testid="xc-branch"><option value="">All branches</option>{(m.groups || []).map(g => <option key={g} value={g}>{g}</option>)}</select></label>
      <Problem text={problem} testId="xc-input-error" /><Go label="Show" busy={t.busy && !d} onClick={show} testId="xc-show" /></Panel>
    <Err error={t.error} retry={t.retry} testId="xc-error" />
    {d ? <>
      <YouLine r={d.result} testId="xc-card" />
      {(m.kinds || []).length ? <Switch prefix="xc-kind" value={kind} onChange={k => { setKind(k); setPage(1); }} items={[{ key: 'all', label: 'All' }, ...m.kinds.map(k => ({ key: k, label: k }))]} /> : null}
      {d.items.length === 0 ? <p className="rk-dim" data-testid="xc-empty">Is filter mein 2026 ki koi seat aapki rank tak nahi gayi. Branch ya filter badal kar dekho.</p>
        : <div className="rk-stack">{d.items.map((it, i) => <Item key={it.id} it={it} n={(page - 1) * 25 + i + 1} trend={d.trend_label} testId={`xc-seat-${(page - 1) * 25 + i}`} onOpen={() => setSheet(it.inst)} />)}</div>}
      <Pager page={page} pages={d.pages} onPage={setPage} prefix="xc" />
      {d.near?.length ? <div className="rk-stack" data-testid="xc-near"><b>BAS THODA SA DOOR · thode aur marks, aur ye seats bhi aapki</b>{d.near.map((it, i) => <Item key={it.id} it={it} trend={d.trend_label} testId={`xc-near-${i}`} onOpen={() => setSheet(it.inst)} />)}</div> : null}
      <Notes lines={[...(d.notes || []), 'In reach = Safe + Likely + Borderline (Borderline pakki nahi).', ESTIMATE]} testId="xc-notes" />
    </> : null}
    {sheet !== null && body ? <CollegeSheet m={m} id={sheet} body={body} onClose={() => setSheet(null)} /> : null}
  </>;
}

function CollegeSheet({ m, id, body, onClose }) {
  const t = useXCall({ ...body, id }, b => xApi.college(m.exam, b));
  const d = t.data;
  return <RankSheet open onClose={onClose} title={d?.college?.short || 'College'} testId="xc-sheet">
    <Err error={t.error} retry={t.retry} testId="xc-sheet-error" />
    {d ? <div className="rk-stack"><small className="rk-dim">{d.college?.kind} · {d.college?.city}, {d.college?.state} · {d.rows.length} branches</small>
      {d.you ? <YouLine r={d.you} testId="xc-sheet-you" /> : null}
      {d.rows.map((r, i) => <RowCard key={r.prog} row={r} title={`${r.branch}${r.degree ? ` (${r.degree})` : ''}`} sub={r.group} trend={d.trend_label} testId={`xc-sheet-row-${i}`}>
        <Cells rounds={d.rounds} cells={r.cells} testId={`xc-sheet-row-${i}-cells`} /></RowCard>)}
      <Notes lines={d.notes || []} testId="xc-sheet-notes" /></div> : <div className="rk-loading" data-testid="xc-sheet-loading" />}
  </RankSheet>;
}

function XCutoff({ m, target }) {
  const [p, set] = useXProfile(m.exam);
  const [by, setBy] = useState('college'), [college, setCollege] = useState(null), [group, setGroup] = useState(null), [picker, setPicker] = useState(false), [body, setBody] = useState(null), [problem, setProblem] = useState('');
  const pre = target ? 'xtm' : 'xcut';
  const commit = () => { const b = toXBody(m, p, false); if (typeof b === 'string') { setProblem(b); return; } setProblem(''); setBody(b); };
  const base = target ? toXBody(m, noScore(p), false) : body || toXBody(m, noScore(p), false);
  const mode = target ? 'college' : by;
  const qc = mode === 'college' && college !== null ? { ...base, id: college } : null, qb = mode === 'branch' && group ? { ...base, group } : null;
  const t = useXCall(qc || qb, b => (qc ? xApi.college(m.exam, b) : xApi.branch(m.exam, b)));
  const d = t.data;
  const options = useMemo(() => (mode === 'college' ? collegeOptions(m) : (m.groups || []).map(g => ({ key: g, title: g, sub: 'Top 100 college-branch' }))), [mode, m]);
  const chosen = mode === 'college' ? (m.colleges || []).find(c => c.id === college)?.short : group;
  return <>
    <Panel form title={target ? 'Aapki details' : 'Kiska cut off dekhna hai?'} testId={pre + '-form'}>
      {target ? null : <Switch prefix="xcut-by" value={by} onChange={setBy} items={[{ key: 'college', label: 'College se' }, { key: 'branch', label: 'Branch se' }]} />}
      <button type="button" className="rk-picker" onClick={() => setPicker(true)} data-testid={pre + '-pick'}><span>{mode === 'college' ? 'College' : 'Branch'}</span><b>{chosen || (mode === 'college' ? 'College chuno' : 'Branch chuno')}</b><ChevronRight size={16} /></button>
      <ProfileFields m={m} p={p} set={set} prefix={pre} />
      {target ? <small className="rk-dim">{m.exam === 'adv' ? 'Marks = JEE (Advanced) 2026 ki official report se, us list ki closing rank par.' : 'Marks = 3 public analyses ka beech wala andaaza (WBJEEB marks-rank publish nahi karta).'}</small>
        : <><ScoreFields m={m} p={p} set={set} prefix="xcut" /><small className="rk-dim">Score optional hai: daaloge to har row par Safe / Likely / Borderline aur aapke rounds dikhenge.</small>
          <Problem text={problem} testId="xcut-input-error" /><Go label="Cut off dikhao" busy={t.busy} onClick={commit} testId="xcut-show" /></>}
    </Panel>
    <Err error={t.error} retry={t.retry} testId={pre + '-error'} />
    {d ? <section className="rk-stack" data-testid={pre + '-list'}><b>{d.college?.short || d.group || ''} · {d.rows.length} rows</b>
      {d.you ? <YouLine r={d.you} testId={pre + '-you'} /> : null}
      {d.rows.length === 0 ? <p className="rk-dim" data-testid={pre + '-empty'}>Aapki details ke liye yahan 2026 ki koi seat nahi thi.</p> : null}
      {d.rows.map((r, i) => <RowCard key={`${r.prog}-${i}`} row={r} trend={d.trend_label} testId={`${pre}-row-${i}`}
        title={mode === 'college' ? `${r.branch}${r.degree ? ` (${r.degree})` : ''}` : r.college || ''} sub={mode === 'college' ? r.group : `${r.branch} · ${r.kind} · ${r.place}`}
        big={target ? <span className="rk-x-need" data-testid={`${pre}-row-${i}-need`}><b>{r.need == null ? '—' : `${r.need}+`}</b><small>{r.need == null ? 'rank se' : `marks / ${m.max_marks}`}</small></span> : null}>
        <Cells rounds={d.rounds} cells={r.cells} need={target} testId={`${pre}-row-${i}-cells`} /></RowCard>)}
      <Notes lines={[...(d.notes || []), ESTIMATE]} testId={pre + '-notes'} /></section>
      : (qc || qb) ? (t.error ? null : <div className="rk-loading" data-testid={pre + '-loading'} />)
      : <p className="rk-dim" data-testid={pre + '-hint'}>{target ? 'College chuno, phir har branch ke liye dikhega ki 2026 ki closing rank ke liye lagbhag kitne marks chahiye the.' : mode === 'college' ? 'College chuno: uski har branch ka har round ka cut off dikhega.' : 'Branch chuno: us branch ke top 100 college, har round ke cut off ke saath.'}</p>}
    <XPicker key={mode} open={picker} title={mode === 'college' ? 'College chuno' : 'Branch chuno'} options={options} hint={mode === 'college' ? 'College ka naam ya shehar likho' : 'Branch likho, jaise Computer'}
      onPick={k => { if (mode === 'college') setCollege(Number(k)); else setGroup(k); setPicker(false); }} onClose={() => setPicker(false)} testId={pre + '-pick-sheet'} />
  </>;
}

function XCompare({ m }) {
  const [p, set] = useXProfile(m.exam);
  const [ids, setIds] = useState([]), [picker, setPicker] = useState(false);
  const t = useXCall(ids.length >= 2 ? { ...toXBody(m, noScore(p), false), ids } : null, b => xApi.compare(m.exam, b));
  const options = useMemo(() => collegeOptions(m), [m]);
  const cols = ids.length >= 2 && t.data ? t.data.items : null;
  const side = s => (s ? <><b>{s.branch}</b><span className="rk-x-big small">{fmt(s.close)}</span><small className="rk-dim">{s.label} · {s.rank_type}{s.need != null ? ` · ${s.need}+ marks` : ''}</small></> : '—');
  return <>
    <Panel form title={`${m.name} colleges · ${ids.length} / 3`} testId="xcmp-form"><ProfileFields m={m} p={p} set={set} prefix="xcmp" />
      {ids.map((id, i) => <div key={id} className="rk-chips"><b>{(m.colleges || []).find(c => c.id === id)?.short}</b><button type="button" className="rk-ghost" onClick={() => setIds(ids.filter(x => x !== id))} data-testid={`xcmp-remove-${i}`}>Compare se hatao</button></div>)}
      {ids.length < 3 ? <button type="button" className="rk-picker" onClick={() => setPicker(true)} data-testid="xcmp-add"><span>College</span><b>{ids.length ? 'Ek aur college jodo' : 'College jodo'}</b><ChevronRight size={16} /></button> : null}
      {ids.length < 2 ? <small className="rk-dim" data-testid="xcmp-need">Compare ke liye kam se kam 2 college chuno.</small> : null}</Panel>
    <Err error={t.error} retry={t.retry} testId="xcmp-error" />
    {cols ? <div className="rk-table-wrap"><table className="rk-table" data-testid="xcmp-table"><tbody>
      {[['head', ''], ['toughest', 'Sabse tough branch'], ['cs', 'Computer Science'], ['easiest', 'Sabse aasaan branch'], ['branches', 'Branches']].map(([key, label]) => <tr key={key} data-testid={`xcmp-row-${key}`}>
        <th>{label}</th>{cols.map((c, i) => <td key={i} data-testid={`xcmp-${key}-${i}`}>{c.missing ? (key === 'head' ? 'College nahi mila' : '—')
          : key === 'head' ? <><b>{c.short}</b><small className="rk-dim">{c.kind} · {c.city}</small></> : key === 'branches' ? `${c.branches}${c.cs_count ? ` (CS ${c.cs_count})` : ''}` : side(c[key])}</td>)}</tr>)}
    </tbody></table><Notes lines={[...(t.data.notes || []), ESTIMATE]} testId="xcmp-notes" /></div> : ids.length >= 2 && !t.error ? <div className="rk-loading" data-testid="xcmp-loading" /> : null}
    <XPicker open={picker} title="College jodo" options={options} picked={new Set(ids.map(String))} hint="College ka naam ya shehar likho"
      onPick={k => { const n = Number(k); setIds(ids.includes(n) ? ids.filter(x => x !== n) : [...ids, n].slice(0, 3)); }} onClose={() => setPicker(false)} testId="xcmp-sheet" />
  </>;
}

export function XPanel({ exams, items }) {   // items: Phase 109 NeetLive passes its own NEET item; JeeLive passes none (unchanged)
  const [exam, setExam] = useState(exams[0]), [tool, setTool] = useState('rank'), [handover, setHandover] = useState(null);
  const pane = m => ({ rank: <XRank m={m} onColleges={marks => { setHandover(marks); setTool('college'); }} />, college: <XColleges m={m} handover={handover} />,
    cutoff: <XCutoff m={m} />, target: <XCutoff m={m} target />, compare: <XCompare m={m} /> }[tool]);
  return <div className="rk-stack" data-testid="rank-x">
    <Switch prefix="x-exam" value={exam} onChange={e => { setExam(e); setHandover(null); }} items={(items || X_EXAMS).filter(x => exams.includes(x.key))} />
    <Switch prefix="x-tool" value={tool} onChange={setTool} items={TOOLS} />
    <XGate key={exam + tool} exam={exam} prefix="x">{m => <>{pane(m)}<small className="rk-dim" data-testid="x-sources">Data: {(m.sources || []).map(s => s.label).join(' · ')}.</small></>}</XGate>
  </div>;
}
