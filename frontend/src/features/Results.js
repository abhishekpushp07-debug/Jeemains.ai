import { examPath, safeExamReturn, seriesPath, JEE_SERIES } from '../lib/exams';
import { SubjectSplit } from '../components/results/SubjectSplit';
import React, { useCallback, useEffect, useMemo, useRef, useState } from "react";
import {
  Link,
  useParams,
  useSearchParams,
  useNavigate,
} from "react-router-dom";
import {
  ArrowLeft,
  RotateCcw,
  CheckCircle2,
  XCircle,
  MinusCircle,
  Flag,
  ShieldCheck,
} from "lucide-react";
import { api, post } from "../lib/api";
import { useAuth } from "../lib/auth";
import {
  PageTitle,
  Badge,
  Loading,
  ErrorBox,
  Empty,
} from "../components/Shared";
import { Confirm } from "../components/SharedHeavy";
import { QuestionContent, MathText } from "../components/QuestionContent";
import { PieceReview } from "../components/QuestionPieces";
import { ResultsAnalyticsWorkspace } from '../components/results/ResultsAnalyticsWorkspace';
import { ResultsReflectionStrip } from '../components/results/ResultsReflectionStrip';
import { EmbargoedResult, DeletedResult } from '../components/results/EmbargoedResult';
import { SolutionsPdf } from "../components/ReportButton";
import {BitsatBranchView} from '../components/results/BitsatBranchView';
import {useLearningMeters,JourneyView,ConfidenceView,HistoricalRankView} from '../components/results/LearningMeters';
import { BarChart3,TrendingUp,Target,Trophy,BookOpen,Crosshair,Zap } from 'lucide-react';
import { ARENA,IN_BROWSER,arenaHref } from '../lib/rapidFire';
import { AiSolution, PeerQuestionStat } from '../components/results/AiSolution';
import { useResultExtras } from '../components/results/useResultExtras';
import { SeriesRankCard } from '../components/results/SeriesRankCard';
import {QuestionReport, QuestionReportsProvider} from '../components/QuestionReport';
import {Tabs, TabsList, TabsTrigger} from '../components/ui/tabs';
import { SolutionNavigator, matchesOutcome } from '../components/results/SolutionNavigator';
import {useLocation} from 'react-router-dom';
import { Button } from '../components/ui/button';
import { AnalysisWorkspace } from '../components/analysis/AnalysisWorkspace';
import { useAnalysis } from '../components/analysis/useAnalysis';
import { SolutionInsight } from '../components/analysis/SolutionInsight';
import { MissionPopup } from '../components/mission/MissionPopup';
import { isMissionDue, clearMissionDue } from '../components/mission/gate';
import { ResultSparkle } from '../components/results/ResultSparkle';
import '../choice.css';
import SITE_95 from '../exam-site.json';
import {PROFILE,PCT_WORDS} from '../lib/examProfile';
const CALM = SITE_95.result_calm === true;   // Phase 95 L (NeetLive): the calm Hinglish line while grading takes its few seconds
const SPLIT = SITE_95.result_split === true;   // Phase 95 E (NeetLive): the small summary first, then the full result
// Phase 54: one plain helper line under the key note (which version the score shown uses)
const versionHelp = (versions, shown) => {
  const latest = versions.reduce((m, g) => ((g.key_version || 0) > (m.key_version || 0) ? g : m), versions[0]);
  if (shown === 'original') return 'This is your original score, as submitted. The latest answer key is one tap away.';
  if (shown === 'latest' || shown === latest.id) return 'The score shown uses the latest answer key. “Original score” is one tap away.';
  return 'The score shown uses an earlier answer key version. “Original score” is one tap away.';
};

const QuickScore = ({ summary }) => <div className="card" data-testid="results-quick-score">
  <p className="eyebrow">SCORE</p>
  <p className="text-3xl font-bold" data-testid="results-quick-score-total">{summary.score} / {summary.maximum}</p>
  <p className="muted">{Object.entries(summary.subjects || {}).map(([name, g]) => `${name} ${g.score} / ${g.maximum}`).join(' · ')}</p>
</div>;

export default function Results() {
  const { id } = useParams();
  return <ResultsView key={id} />;
}
function ResultsView() {
  const { id } = useParams();
  const { user } = useAuth();
  // Marks open at once. A fresh submission's Mission popup waits until the student opens Analysis, once per attempt.
  const [due, setDue] = useState(() => isMissionDue(id)), [popup, setPopup] = useState(false);
  const seen = () => { clearMissionDue(id); setDue(false); setPopup(false); };
  const [params, setParams] = useSearchParams();
  const location = useLocation();
  const view = ['analysis','progress','accuracy','rank','solutions'].includes(params.get('view')) ? params.get('view') : 'analysis';
  const scrollPositions = useRef({analysis:0,progress:0,accuracy:0,rank:0,solutions:0});
  function changeView(next, question) {
    if (next === 'analysis' && due) setPopup(true);
    scrollPositions.current[view] = window.scrollY;
    const nextParams = new URLSearchParams(params);
    if (next === 'analysis') nextParams.delete('view'); else nextParams.set('view', next);
    if (question) nextParams.set('question', question);
    setParams(nextParams, {state:location.state});
    requestAnimationFrame(()=>window.scrollTo(0, scrollPositions.current[next] || 0));
  }
  function changeScoreVersion(version) {
    const next = new URLSearchParams(params);
    next.set('score_version', version);   // Phase 46 T1: no version in the address = the latest key; "Original score" is asked by name
    setParams(next, {state:location.state});
  }
  const asked = params.get("score_version") || "latest";
  const nav = useNavigate();
  const [r, setR] = useState(null);
  const scoreVersion = asked === 'latest' ? (r?.score_version || 'latest') : asked;
  const [error, setError] = useState("");
  const filter = ['all','marked','bonus-section','incorrect','skipped','correct','dropped','bonus','careless','overtime','confused','solution-seen'].includes(params.get('filter')) ? params.get('filter') : 'all';
  function setFilter(value) {
    const next = new URLSearchParams(params); next.set('filter', value);
    const matching = allQuestions.filter(q => q.subject === activeSubject && matchesOutcome(q, value));
    const question = matching.find(q => q.id === selectedQuestion) || matching[0] || allQuestions.find(q => matchesOutcome(q, value));
    if (question) next.set('question', question.id); else next.delete('question');
    setParams(next, {state:location.state});
  }
  const [retryOpen, setRetryOpen] = useState(false);
  const [busy, setBusy] = useState(false);
  const [refresh, setRefresh] = useState(0);
  const [pending, setPending] = useState(null);
  const [quick, setQuick] = useState(null);
  const recordedSolutions = useRef(new Set());
  const [solutionState,setSolutionState] = useState({});
  const [confidenceThreshold,setConfidenceThreshold] = useState(0.2);
  const recordSolution = useCallback(async (qid) => {
    setSolutionState(old=>({...old,[qid]:'pending'}));
    try { await post(`/attempts/${id}/questions/${qid}/solution-open`,{}); setSolutionState(old=>({...old,[qid]:'saved'})); }
    catch { setSolutionState(old=>({...old,[qid]:'error'})); }
  }, [id]);
  const extras = useResultExtras(id, !!r, !!r?.questions?.length && r.questions.every(q => q.solution_kind === 'supplied_worked'));
  const meters = useLearningMeters(id,scoreVersion,!!r);
  const resultAttemptId = r?.id;
  const vs = /^(topper|top10|average|user:[0-9a-f]{16})$/.test(params.get('vs') || '') ? params.get('vs') : 'topper';
  const analysis = useAnalysis(id, user.id, scoreVersion, !!r, params.get('mode') === 'compare', vs);
  const insight = useMemo(() => Object.fromEntries((analysis.data?.questions || []).map(q => [q.id, q])), [analysis.data]);
  const allQuestions = useMemo(() => (r?.questions || []).map(q => ({ ...q, tag: insight[q.id]?.tag })), [r, insight]);
  useEffect(() => {
    if (view === 'analysis' && scrollPositions.current.analysis) requestAnimationFrame(() => window.scrollTo(0, scrollPositions.current.analysis));
  }, [view]);
  const selectedQuestion = params.get('question');
  const subjects = [...new Set(allQuestions.map(q => q.subject))];
  const requestedSubject = params.get('subject');
  const activeSubject = allQuestions.find(q => q.id === selectedQuestion)?.subject || (subjects.includes(requestedSubject) ? requestedSubject : subjects[0]) || '';
  const qs = allQuestions.filter(q => q.subject === activeSubject && matchesOutcome(q, filter));
  const activeQuestion = qs.find(q => q.id === selectedQuestion) || qs[0];
  useEffect(() => {
    if (!r || view !== 'solutions' || !activeSubject) return;
    const next = new URLSearchParams(params);
    next.set('subject', activeSubject);
    if (params.has('filter')) next.set('filter', filter);
    if (activeQuestion) next.set('question', activeQuestion.id); else next.delete('question');
    if (next.toString() !== params.toString()) setParams(next, {replace:true, state:location.state});
  }, [r, view, activeSubject, activeQuestion, filter, params, setParams, location.state]);
  useEffect(() => {
    if (view !== 'solutions' || !activeQuestion || resultAttemptId !== id) return;
    const key = id + ':' + activeQuestion.id;
    if (!recordedSolutions.current.has(key)) {
      recordedSolutions.current.add(key);
      recordSolution(activeQuestion.id);
    }
  }, [id, view, activeQuestion, resultAttemptId, recordSolution]);
  async function refreshAnalytics(threshold = confidenceThreshold) {
    const result=await api('/attempts/'+id+'/results?score_version='+encodeURIComponent(asked)+'&confidence_threshold='+threshold);
    if(result.analytics) { setR(result); setConfidenceThreshold(threshold); }
    return result;
  }
  function openQuestion(qid) {
    if(!r)return;
    const question=r.questions.find(q=>q.id===qid);
    if(!question)return;
    const matches = matchesOutcome(question, filter);
    const next=new URLSearchParams(params);next.set('view','solutions');next.set('question',qid);next.set('subject',question.subject);
    if(!matches)next.set('filter','all');
    if(view==='analysis')scrollPositions.current.analysis=window.scrollY;
    setParams(next,{state:location.state});
    if (view !== 'solutions') requestAnimationFrame(() => document.querySelector('[data-testid="solution-question-navigation"]')?.scrollIntoView({block:'start',behavior:'instant'}));
  }
  function chooseSubject(subject) {
    const next = new URLSearchParams(params); next.set('subject', subject);
    const question = allQuestions.find(q => q.subject === subject && matchesOutcome(q, filter));
    if (question) next.set('question', question.id); else next.delete('question');
    setParams(next, {state:location.state});
  }
  useEffect(() => {
    const controller = new AbortController();
    let timer, polls = 0;
    setR(null); setPending(null); setError(''); setQuick(null);
    const url = '/attempts/' + id + '/results?score_version=' + encodeURIComponent(asked);
    const load = async () => {
      try {
        let result = await api(SPLIT ? url + '&view=summary' : url, SPLIT ? { signal: controller.signal, headers: { 'X-NL-Result': '1' } } : { signal: controller.signal });
        if (controller.signal.aborted) return;
        if (result.view === 'summary') {
          setPending(null); setQuick(result);
          result = await api(url, { signal: controller.signal });
          if (controller.signal.aborted) return;
        }
        if (result.status === 'deleted') setPending(result);
        else if (result.status === 'embargoed') {
          setPending(result);
          if (result.score_released && !result.summary && ++polls < 45) { timer = setTimeout(load, 3000 + Math.random() * 1000); }
        }
        else if (result.status === 'grading') {
          setPending(result);
          if (result.grading_status !== 'failed' && ++polls < 45) {
            timer = setTimeout(load, Math.min(10000, Math.max(2000, result.retry_after_ms || 2000) * (1 + polls / 5)) + Math.random() * 1000);
          }
        } else { setPending(null); setR(result); }
      } catch (e) { if (!controller.signal.aborted) setError(e.message); }
    };
    load();
    return () => { controller.abort(); clearTimeout(timer); };
  }, [id, asked, refresh]);
  async function retry() {
    setBusy(true);
    try {
      const next = await post("/attempts/" + id + "/retry", {
        start_key: crypto.randomUUID(),
        score_version: scoreVersion,
      });
      nav("/attempts/" + next.id);
    } catch (e) {
      setError(e.message);
      setRetryOpen(false);
    } finally {
      setBusy(false);
    }
  }
  if (pending?.status === 'deleted') return <DeletedResult pending={pending} />;
  if (pending?.status === 'embargoed') return <EmbargoedResult pending={pending} onRefresh={() => setRefresh(v => v + 1)} />;
  if (pending) return <div className="container page" data-testid="results-grading-pending">
    <PageTitle eyebrow="SUBMISSION RECEIVED" title="Your answers are safely submitted." description="Your sealed answers are being graded in the background. You can leave this page and return from your exam’s Results section." />
    <div className="card">
      <p data-testid="grading-status" role="status">{pending.grading_reason === 'answer_key' ? 'This paper’s answer key is being fixed. Your score will appear once it is fixed; your submitted answers have not changed.' : pending.grading_status === 'failed' ? 'Grading needs another try. Your submitted answers have not changed.' : CALM ? 'Result taiyar ho raha hai…' : 'Preparing your results and review…'}</p>
      <p className="[overflow-wrap:anywhere]" data-testid="submission-receipt">Receipt: {pending.receipt}</p>
      <ErrorBox error={error} />
      <div className="form-actions">
        <Button className="btn btn-primary" data-testid="grading-retry" disabled={busy || pending.grading_reason === 'answer_key'} onClick={async () => {
          setBusy(true);
          try { if (pending.grading_status === 'failed') await post('/jobs/' + pending.job_id + '/retry', {}); setRefresh(v => v + 1); }
          catch (e) { setError(e.message); } finally { setBusy(false); }
        }}>{pending.grading_status === 'failed' ? 'Retry grading' : 'Check progress'}</Button>
        <Button asChild variant="outline" className="btn btn-secondary"><Link data-testid="grading-back-home" to="/home">Home</Link></Button>
      </div>
    </div>
  </div>;
  if (!r)
    return (
      <div className="container page">
        <ErrorBox error={error} retry={() => setRefresh(v => v + 1)} />
        {quick?.summary && <QuickScore summary={quick.summary} />}
        {!error && <Loading text="Opening your completed attempt…" />}
      </div>
    );
  const s = r.summary;
  const lateKey = `tejas-draft-${user.id}-${id}`;
  let late = {};
  try {
    late = JSON.parse(localStorage.getItem(lateKey) || "{}");
  } catch {}
  return (
    <QuestionReportsProvider attemptId={id}><div className="container page results-page">
      <Link className="breadcrumb" to={r.test_pass?'/test-pass':safeExamReturn(location.state?.returnTo,r.series_id?seriesPath(r.series_id)+(r.series_id===JEE_SERIES?'?tab=results':''):examPath(r.exam)+'/results')} data-testid="results-home">
        <ArrowLeft size={14} /> {r.test_pass?'Back to Aage ke AITS':r.series_id?(location.state?.returnTo?.includes('/analysis')?'Back to analysis':'Back to All India series'):location.state?.returnTo?.startsWith('/profile')?'Back to My Tests':`Back to ${r.exam} ${location.state?.returnTo?.includes('/results')?'results':'tests & results'}`}
      </Link>
      <PageTitle
        eyebrow={`${r.exam} · ${r.mode === "preview" ? "UNAPPROVED PRIVATE PREVIEW" : r.mode === 'series_live' ? 'ALL INDIA SERIES · LIVE ATTEMPT' : r.mode === 'series_practice' ? 'ALL INDIA SERIES · ARCHIVE PRACTICE' : "COMPLETED PRACTICE"}`}
        title={r.title}
        description="Your score, analysis and saved explanations—in one place."
      />
      <ResultSparkle id={id} enabled={scoreVersion === 'original' && r.mode !== 'preview' && !!s} />
      {r.mode === "preview" && (
        <div className="notice amber">
          Private content preview—not an approved academic result.
          Author-provided keys and solutions still require human verification.
        </div>
      )}
      {Object.keys(late).length > 0 && (
        <div className="notice amber" data-testid="late-draft-notice" role="status">
          <div>
            <strong>
              Late or unacknowledged local drafts were not scored.
            </strong>
            <p>
              {Object.keys(late).length} draft response(s) remain on this
              device. The result below uses only accepted server responses.
            </p>
            <details>
              <summary data-testid="late-drafts-view">
                View unaccepted drafts
              </summary>
              {Object.entries(late).map(([qid, v]) => (
                <p key={qid}>
                  Question {r.questions.find((q) => q.id === qid)?.number}:{" "}
                  {v.value || "Cleared response"} — not accepted
                </p>
              ))}
            </details>
          </div>
        </div>
      )}
      <ErrorBox error={error} />
      {r.grade_versions?.length > 0 && (
        <section className="grade-history">
          <h3>A reviewed scoring correction is available.</h3>
          {r.grade_versions.find(g=>g.score_changed)&&<p className="key-change-note" data-testid="key-change-note">{r.grade_versions.find(g=>g.score_changed).note}</p>}
          <p data-testid="score-version-help">{versionHelp(r.grade_versions, scoreVersion)}</p>
          <div className="button-row">
            <button
              className="btn btn-secondary score-version-button"
              data-testid="score-version-original"
              aria-pressed={scoreVersion === 'original'}
              disabled={scoreVersion === "original"}
              onClick={() => changeScoreVersion('original')}
            >
              Original score
            </button>
            {r.grade_versions.map((g) => (
              <button
                key={g.id}
                className="btn btn-secondary score-version-button"
                data-testid={"score-version-" + g.key_version}
                aria-pressed={scoreVersion === g.id}
                disabled={scoreVersion === g.id}
                onClick={() => changeScoreVersion(g.id)}
              >
                Key version {g.key_version} ·{" "}
                {new Date(g.created_at * 1000).toLocaleDateString()}
              </button>
            ))}
          </div>
        </section>
      )}
      {r.misfire&&<div className="result-misfire-card" data-testid="result-misfire-card"><Crosshair size={22}/><div><strong>Samajh gaya: <b data-testid="result-misfire-understood">{r.misfire.understood}</b> / <span data-testid="result-misfire-total">{r.misfire.total}</span></strong><p>Is mock ke sahi sawaal Misfire mein "Samajh gaya" mein chale gaye. Galat ya chhode sawaal waise hi khule hain.</p></div><Link className="btn btn-secondary" to="/misfire" data-testid="result-misfire-open">Misfire kholo</Link></div>}
      <div className="results-review-shortcuts" data-testid="results-review-shortcuts"><p data-testid="results-attempt-immutable-notice"><ShieldCheck size={16}/> Your submitted answers are sealed. Review notes won’t change your score.</p>{IN_BROWSER&&ARENA&&<a className="btn btn-secondary" href={arenaHref()} aria-label="Revise in Rapid Fire: play in your browser" data-testid="results-rapid-fire"><Zap size={16}/>Revise in Rapid Fire</a>}</div>
      {r.questions.every(q=>q.solution_kind==='answer_key_only')&&<p className="results-key-notice" data-testid="results-answer-keys-only-disclosure">The source supplies official keys, not worked solutions. Saved owner or auto-generated explanations appear in Solutions where available.</p>}
      <SubjectSplit subjects={s.subjects} order={subjects} correct={r.rules?.correct} counts={allQuestions.reduce((m, q) => ({ ...m, [q.subject]: (m[q.subject] || 0) + 1 }), {})} />
      {(view !== 'analysis' || !analysis.data || due) && <div className="results-summary" data-testid="results-summary-tiles">
        <div className="score-card feature-dark">
          <span>Your score</span>
          <strong data-testid="results-score-total">
            {s.score}
            <small> / {s.maximum}</small>
          </strong>
          <span className="score-percentage">
            {s.percentage === null
              ? "Percentage unavailable"
              : s.percentage < 0 ? "Below zero (negative marks)" : s.percentage + "%"}
            {PCT_WORDS && " · not a percentile"}
          </span>
          <p>
            +{r.rules.correct} correct · {r.rules.wrong} wrong · 0 skipped
          </p>
        </div>
        <div className="result-stat">
          <span>
            <CheckCircle2 size={18} /> Correct
          </span>
          <strong>{s.correct}</strong>
          <small>Matched the frozen supplied key</small>
        </div>
        <div className="result-stat">
          <span>
            <XCircle size={18} /> Incorrect
          </span>
          <strong>{s.incorrect}</strong>
          <small>Opportunities to review</small>
        </div>
        <div className="result-stat">
          <span>
            <MinusCircle size={18} /> Skipped
          </span>
          <strong>{s.skipped}</strong>
          <small>Worth another look</small>
        </div>
      </div>}
      {r.mode === 'series_live' && <SeriesRankCard id={id} />}
      <Tabs value={view} onValueChange={changeView} activationMode="manual" className="result-destinations" data-testid="result-view-navigation"><TabsList aria-label="Result sections">{[['analysis','Analysis',BarChart3,'maroon'],['progress','Progress',TrendingUp,'amber'],['accuracy','Confidence',Target,'emerald'],['rank',r.exam==='BITSAT'?'Branch matches':'Rank',Trophy,'sapphire'],['solutions','Solutions',BookOpen,'crimson']].map(([value,label,Icon,tone])=><TabsTrigger key={value} value={value} className={'tone-'+tone} data-testid={'result-view-'+value}><Icon size={16}/>{label}</TabsTrigger>)}</TabsList></Tabs>
      <section className="result-view-panel" hidden={view!=='analysis'} data-testid="result-analysis-panel" aria-label="Result analysis">
      {due ? <div className="result-analysis-door" data-testid="result-analysis-door"><div><strong>Aapka Analysis taiyaar hai</strong><small>Marks kahan gaye, kahan badh sakte hain, aur agle 3 kadam.</small></div><Button onClick={() => setPopup(true)} data-testid="result-open-analysis"><BarChart3 size={16} />Analysis dekho</Button></div> : <>
      <AnalysisWorkspace id={id} state={analysis} onOpen={openQuestion} onSolutions={() => changeView('solutions')} onRetry={s.incorrect || s.skipped ? () => setRetryOpen(true) : null}
        extra={r.report_allowed ? <SolutionsPdf key={`${id}-${scoreVersion}`} id={id} scoreVersion={scoreVersion} answerKeyOnly={r.questions.every(q=>q.solution_kind==='answer_key_only')} /> : null} />
      <details className="advanced-analysis a2-advanced" data-testid="advanced-result-analysis"><summary data-testid="advanced-result-analysis-toggle">Advanced · 60-metric ledger aur offline drafts</summary><ResultsAnalyticsWorkspace key={`${id}-${scoreVersion}`} analysis={r.analytics} questions={r.questions} userId={user.id} attemptId={id} onOpenQuestion={openQuestion} onRefresh={refreshAnalytics} confidenceThreshold={confidenceThreshold} review={r.review} /></details></>}
      </section>
      {popup && <MissionPopup onDone={seen} />}
      {view==='progress'&&<JourneyView data={meters.journey} retry={meters.retry}/>}
      {view==='accuracy'&&<ConfidenceView data={meters.journey} retry={meters.retry} latestAccuracy={s.accuracy}/>}
      {view==='rank'&&(r.test_kind==='misfire'?<section className="result-view-panel result-choice-no-rank" data-testid="result-misfire-no-rank"><Trophy size={22}/><h2>Is test par Rank nahi banta</h2><p>Misfire Mock aapke apne galat aur chhode sawaalon se bana hai, har student ka alag. Isliye ispe rank ya class se tulna nahi hoti, aur yeh Dream College meter mein full mock nahi ginta. Score, analysis aur solutions poore milte hain.</p></section>:r.test_kind==='matched'?<section className="result-view-panel result-choice-no-rank" data-testid="result-matched-no-rank"><Trophy size={22}/><h2>Is test par Rank nahi banta</h2><p>Matched paper par rank ya class se tulna nahi hoti. Poore paper jitna lamba (75 sawaal) Matched paper Dream College meter mein full mock ginta hai; chhota nahi. Score, analysis aur solutions poore milte hain; solutions mein har sawaal ke neeche {PROFILE.key} ka asli sawaal bhi.</p></section>:r.test_kind==='choice'||r.test_kind==='high_chance'?<section className="result-view-panel result-choice-no-rank" data-testid="result-choice-no-rank"><Trophy size={22}/><h2>Is test par Rank nahi banta</h2><p>{r.test_kind==='high_chance'?'High chance mock':'Student Choice ka paper'} aapka apna hai, har student ka alag. Isliye ispe rank ya class se tulna nahi hoti, aur yeh Dream College meter mein full mock nahi ginta. Score, analysis aur solutions poore milte hain.</p></section>:r.exam==='BITSAT'?<BitsatBranchView key={`${id}-${scoreVersion}`} data={meters.rank} retry={meters.retry}/>:<HistoricalRankView data={meters.rank} cohort={extras.cohort} retry={meters.retry}/>)}
      {view === 'solutions' && <section className="result-view-panel" data-testid="result-solutions-panel" aria-label="Question solutions">
      <SolutionNavigator subjects={subjects} subject={activeSubject} questions={qs} allQuestions={allQuestions} filter={filter} selected={activeQuestion?.id} onSubject={chooseSubject} onQuestion={openQuestion} tags={analysis.data?.copy?.tags}/>
      <div className="review-heading" id="results-review-heading">
        <div>
          <span className="eyebrow">UNDERSTAND THE WHY</span>
          <h2 data-testid="solution-review-heading">One question. A clearer understanding.</h2>
        </div>
        <span data-testid="solution-current-question-label">{activeQuestion ? `${activeSubject} · Question ${activeQuestion.number}` : 'Choose another filter'}</span>
      </div>
      {r.solution_seen?.count > 0 && (
        <p className="notice" data-testid="results-solution-seen-note">
          Paper ke dauraan {r.solution_seen.count} sawaal{r.solution_seen.count > 1 ? "on" : ""} ka solution dekha ({Math.round(r.solution_seen.seconds / 60)} min). Un sawaalon ka jawab wahi gina gaya jo solution kholne se pehle tha.
          {r.solution_seen.solution_time_over ? " Solution ka kul samay poora hone par paper apne-aap submit hua." : ""}
        </p>
      )}
      <div className="filter-tabs" data-testid="results-filter-tabs">
        {[
          ["all", "All questions"],
          ["incorrect", "Incorrect"],
          ["skipped", "Skipped"],
          ["correct", "Correct"],
          ["marked", "Marked for review"],
          ["dropped", "Dropped"],
          ["bonus", "Bonus-to-all"],
          ...(s.sections ? [["bonus-section", "Bonus section"]] : []),
          ...(analysis.data?.quality?.available ? [["careless", "Careless galti"], ["overtime", "Overtime"], ["confused", "Confused"]] : []),
          ...(r.solution_seen?.count > 0 ? [["solution-seen", "Solution dekha"]] : []),
        ].map(([v, l]) => (
          <button
            data-testid={"results-filter-" + v}
            className={filter === v ? "active" : ""}
            key={v}
            aria-pressed={filter === v}
            onClick={() => setFilter(v)}
          >
            {l}
          </button>
        ))}
      </div>
      {activeQuestion ? (
        [activeQuestion].map((q) => (
          <article
            className="card review-question focused-solution-card"
            id={'review-question-'+q.id}
            data-testid="results-question-review-item"
            key={q.id}
          >
            <div className="review-question-toggle" data-testid={'solution-question-heading-' + q.number}>
              <span className={"outcome-icon " + q.outcome}>
                {q.outcome === "correct" ? (
                  <CheckCircle2 />
                ) : q.outcome === "incorrect" ? (
                  <XCircle />
                ) : (
                  <MinusCircle />
                )}
              </span>
              <span>
                <strong>Question {q.number}</strong>
                <small>
                  {q.subject} ·{" "}
                  {q.type === "integer" ? "Integer answer" : "Single correct"}
                </small>
              </span>
              <Badge
                tone={
                  q.outcome === "correct"
                    ? "green"
                    : q.outcome === "incorrect"
                      ? "red"
                      : "neutral"
                }
              >
                {q.outcome}
              </Badge>
              {q.solution_seen_in_test && <span className="badge" data-testid={"results-solution-seen-" + q.number}>Solution dekha</span>}
              <strong className="review-marks">
                {q.marks > 0 ? "+" : ""}
                {q.marks} marks
              </strong>
            </div>
              <div className="review-expanded" data-testid="selected-question-solution-panel" aria-label={'Question ' + q.number + ' and solution'}>
                {analysis.data && <SolutionInsight q={insight[q.id]} an={analysis.data} />}
                {q.pieces?.length ? <PieceReview key={q.id} q={q} attemptId={id} gradeVersion={scoreVersion} /> : <QuestionContent
                  question={q}
                  base={`/attempts/${id}/questions/${q.id}`}
                  gradeVersion={scoreVersion}
                />}
                {q.render_mode !== "source" && q.type === "mcq" && (
                  <div className="review-options">
                    {Object.entries(q.options).map(([k, v]) => (
                        <div key={k} className="review-option-math" data-testid={'review-option-' + q.number + '-' + k}>
                          <strong>{k}.</strong> <MathText text={v} />
                        </div>
                    ))}
                  </div>
                )}
                {!q.pieces?.length && q.render_mode === "source" && q.type === "mcq" && Object.keys(q.typed_options || {}).length > 0 && (
                  <div className="review-options" data-testid={'review-typed-options-' + q.number}>
                    {Object.entries(q.typed_options).map(([k, v]) => (
                        <div key={k} className="review-option-math"><strong>{k}.</strong> <MathText text={v} /></div>
                    ))}
                  </div>
                )}
                <div className="response-comparison">
                  <div>
                    <span>Your response</span>
                    <strong data-testid={'result-response-' + q.number}>{q.source_option_labels?.[q.response] || q.response || "Unanswered"}</strong>
                  </div>
                  <div>
                    <span>Accepted answer(s)</span>
                    <strong>
                      {q.disposition === 'bonus_all' ? 'Full credit — source question withdrawn' : (q.accepted_answers || [q.answer]).map(value => q.source_option_labels?.[value] || value).join(", ")}
                    </strong>
                  </div>
                  <div>
                    <span>Awarded marks</span>
                    <strong>{q.marks}</strong>
                  </div>
                  {q.marked && (
                    <Badge>
                      <Flag size={13} /> Marked for review
                    </Badge>
                  )}
                </div>
                <section data-testid={'solution-content-'+q.number} aria-label={'Solution for question '+q.number}>
                {(q.solution_kind==='answer_key_only'||q.solution_kind==='supplied_key_only'||q.solution||q.s_refs?.length||q.solution_accessible_text)&&<div className="matched-solution">
                  <div className="solution-title"><FileIcon/><h3>{q.solution_kind==='answer_key_only'||q.solution_kind==='supplied_key_only'?'Supplied answer key':q.solution_kind==='ai_generated'?'Auto-generated explanation':'Supplied solution'} · Q{q.solution_number??q.number}</h3><Badge>Matched to this frozen version</Badge></div>
                  {q.solution_kind==='answer_key_only'&&<p className="import-fineprint" data-testid={'no-worked-solution-'+q.number}>{extras.ai[q.id]?.state==='ready'?'The source provides this key only. An auto-generated step-by-step solution is shown below.':'The source provides this key only. No worked solution was supplied.'}</p>}
                  {q.solution_kind==='supplied_key_only'&&<p className="import-fineprint" data-testid={'pyq-key-only-'+q.number}>The supplied PDF contains this answer or scoring note, but no worked explanation for this question.</p>}
                  {q.source_warning&&<p className="import-fineprint" role="note" data-testid={'pyq-source-warning-'+q.number}>{q.source_warning}</p>}
                  <QuestionContent question={q} solution base={`/attempts/${id}/questions/${q.id}`} gradeVersion={scoreVersion}/>
                </div>}
                {(!['ai_generated','supplied_worked','supplied_key_only'].includes(q.solution_kind)||(!q.solution&&!q.s_refs?.length)||extras.ai[q.id]?.state==='ready')&&<AiSolution item={extras.ai[q.id]} number={q.number}/>}
                </section>
                {!insight[q.id]?.class && <PeerQuestionStat p={extras.peer[q.id]} number={q.number} />}
                <div className="ledger-meta">
                  Scoring reason: {q.reason_code} · Exact marks: {q.marks_exact}{" "}
                  · Key version: {q.key_version}
                  <br />
                  {q.accepted_at
                    ? "Response acknowledged " +
                      new Date(q.accepted_at * 1000).toLocaleString()
                    : "No response acknowledged"}
                  {q.review_note && <p>Reviewer note: {q.review_note}</p>}
                </div>
                {solutionState[q.id]==='error'&&<div className="import-error" role="alert" data-testid={'solution-record-error-'+q.number}>Your solution is visible, but the review step could not be recorded. <Button variant="outline" onClick={()=>recordSolution(q.id)} data-testid={'solution-record-retry-'+q.number}>Retry review tracking</Button></div>}
                <ResultsReflectionStrip key={`${q.id}-${scoreVersion}`} attemptId={id} question={q} scoreVersion={scoreVersion}
                  state={r.review?.states?.[q.id]} categories={r.review?.categories} assigned={r.review?.assigned?.includes(q.id)}
                  confidence={r.confidence_observations?.[q.id]?.probability} excluded={r.confidence_changed_questions?.includes(q.id)}
                  solutionPending={solutionState[q.id]!=='saved'} onSaved={refreshAnalytics}/>
                <QuestionReport key={"solution-report-"+q.id} attemptId={id} questionId={q.id} number={q.number} context="solutions" />
              </div>
          </article>
        ))
      ) : (
        <Empty title="No questions in this filter.">
          Try another outcome to continue your review.
        </Empty>
      )}
      </section>}
      <div className="receipt" data-testid="result-receipt">
        <CheckCircle2 size={17} />
        <span className="min-w-0 [overflow-wrap:anywhere]">
          Submission receipt: <code>{r.receipt}</code>
          <br />
          {new Date(r.submitted_at * 1000).toLocaleString()} ·{" "}
          {r.reason === "time_limit"
            ? "Time limit reached"
            : "Submitted by you"}{" "}
          · Content version {r.version}
        </span>
      </div>
      <Confirm
        open={retryOpen}
        onClose={() => setRetryOpen(false)}
        title="Turn mistakes into revision."
        button="Start untimed retry"
        onConfirm={retry}
        busy={busy}
      >
        <p>
          Create a separate attempt with {s.incorrect + s.skipped} incorrect or
          skipped questions. Your original score and report will not change.
        </p>
        <p>
          This set is untimed. Its maximum marks reflect only the selected
          questions; it is not another full-paper simulation.
        </p>
      </Confirm>
    </div></QuestionReportsProvider>
  );
}
function FileIcon() {
  return <CheckCircle2 size={19} />;
}
