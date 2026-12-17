import { examPath, safeExamReturn, seriesPath } from '../lib/exams';
import React, { useEffect, useLayoutEffect, useMemo, useState } from "react";
import { useParams } from "react-router-dom";
import {
  ArrowLeft,
  ArrowRight,
  Flag,
  Check,
  CheckCircle2,
  CloudOff,
  Clock3,
  Send,
  Loader2,
  RotateCcw,
  ChevronDown,
} from "lucide-react";
import { useAuth } from "../lib/auth";
import { Logo, Loading, ErrorBox, Badge } from "../components/Shared";
import { Confirm } from "../components/SharedHeavy";
import { QuestionContent, MathText } from "../components/QuestionContent";
import { PieceScaleProvider, PieceStem, PieceOptions, PieceImage } from "../components/QuestionPieces";
import { useAttempt } from "./practice/useAttempt";
import { PlayerConfidencePanel } from '../components/player/PlayerConfidencePanel';
import { BonusGate, BonusConfirm } from '../components/player/BonusGate';
import {QuestionReport, QuestionReportsProvider} from '../components/QuestionReport';
import { useLocation, useNavigate } from 'react-router-dom';
import {Button} from '../components/ui/button';
import {Input} from '../components/ui/input';
import {preloadPaper} from '../lib/privateResources';
import { GetReady } from '../components/player/GetReady';
import { SolutionButton } from '../components/player/SolutionButton';
import { SolutionSheet } from '../components/player/SolutionSheet';
import { SolutionRuleCard } from '../components/player/SolutionRuleCard';
import { SubjectTabs, subjectParts } from '../components/player/SubjectTabs';
import { subjectSlug, MCQ_ONLY } from '../lib/examProfile';

export default function Player() {
  const { id } = useParams();
  const nav = useNavigate();
  const location = useLocation();
  const [exitOpen, setExitOpen] = useState(false);
  const { user } = useAuth();
  const {
    attempt: a,
    pending,
    error,
    setError,
    saving,
    online,
    seconds,
    ready,
    begin,
    conflict,
    load,
    edit,
    confidencePreferences,
    chooseConfidence,
    visit,
    watch,
    discard,
    submit,
    enterBonus,
    solution: solutionAction,
    serverNow,
  } = useAttempt(id, user);
  const [index, setIndex] = useState(0),
    [confirm, setConfirm] = useState(false),
    [submitting, setSubmitting] = useState(false),
    [navOpen, setNavOpen] = useState(false),
    [blocked, setBlocked] = useState({}),
    [bonusConfirm, setBonusConfirm] = useState(false),
    [enteringBonus, setEnteringBonus] = useState(false),
    [loaded, setLoaded] = useState({ done: 0, total: 0 }),
    [solContent, setSolContent] = useState(null);
  const readying = ready > 0;
  const bonusRule = a?.rules?.bonus_rule;
  const bonusOpen = !!a?.bonus_unlocked_at;
  const qs = !a ? [] : bonusRule ? a.questions.filter((x) => !!x.bonus === bonusOpen) : a.questions;
  const q = qs[index] || qs[0];
  const questionId = q?.id;
  const renderStart = performance.now();
  const parts = useMemo(() => subjectParts(qs), [a?.questions, bonusRule, bonusOpen]);   // eslint-disable-line react-hooks/exhaustive-deps
  useLayoutEffect(() => { if (qs.length) window.__paletteRender = { items: qs.length, ms: Math.round((performance.now() - renderStart) * 10) / 10 }; }, [qs.length]);   // eslint-disable-line react-hooks/exhaustive-deps
  useEffect(()=>{
    if(!a||a.status!=='active')return;
    // A cut question loads its pieces (the question and each option); every other question loads its whole picture.
    const paths=a.questions.filter(x=>!(x.bonus&&!a.bonus_unlocked_at)).flatMap(x=>Array.from({length:x.pieces?.length||x.asset_count||0},(_,i)=>`/attempts/${id}/questions/${x.id}/asset/${x.pieces?.length?'piece':'question'}/${i}`));
    setLoaded({done:0,total:paths.length});
    return preloadPaper(id,paths,(done,total)=>setLoaded({done,total}),{cut:a.questions.some(x=>x.pieces?.length)});
  },[id,a?.id,a?.status,a?.bonus_unlocked_at]);
  useEffect(() => {
    if(!a)return;
    try { setIndex(Math.max(0,Math.min(qs.length-1,Number(sessionStorage.getItem(`test-question-${id}-${bonusOpen}`))||0))); }
    catch { setIndex(0); }
  }, [a?.id, bonusOpen]);
  useEffect(()=>{if(a&&qs.length)try{sessionStorage.setItem(`test-question-${id}-${bonusOpen}`,String(index))}catch{}},[id,a?.id,bonusOpen,index]);
  useEffect(() => {
    if (questionId && !readying) { visit(questionId); watch(questionId); }
  }, [questionId, visit, watch, online, readying]);
  useEffect(() => {
    if (!a || !q || readying) return;
    function shortcut(e) {
      if (e.repeat || e.altKey || e.ctrlKey || e.metaKey || e.isComposing || confirm || bonusConfirm || navOpen || document.querySelector('[role="dialog"]')) return;
      const held=e.target.closest('input, textarea, select, button, a, canvas, [contenteditable="true"], [role="slider"], [role="radio"], [role="tab"]');
      if (held && !held.matches('[data-player-nav]')) return;   // Phase 46 T3: right after Previous / Next the letter keys answer (Enter / Space still press the button)
      const key=e.key.toUpperCase();
      if (MCQ_ONLY && /^[0-9]$/.test(key)) return;   // NEET: digit keys do nothing
      if (key==='ARROWRIGHT' || key==='ARROWLEFT') {
        e.preventDefault();setIndex(i=>Math.max(0,Math.min(qs.length-1,i+(key==='ARROWRIGHT'?1:-1))));return;
      }
      if (seconds===0 || conflict || Object.keys(blocked).some(k=>k.startsWith(q.id+':'))) return;
      const response=pending[q.id]||a.answers[q.id]||{};
      const optionKey = Object.entries(q.source_option_labels || {}).find(([, label]) => label === key)?.[0] || key;
      if (q.type==='mcq' && Object.hasOwn(q.options||{},optionKey)) {e.preventDefault();edit(q.id,{value:optionKey});}
      if (key==='M') {e.preventDefault();edit(q.id,{marked:!response.marked});}
    }
    document.addEventListener('keydown',shortcut);
    return()=>document.removeEventListener('keydown',shortcut);
  },[a,q,qs.length,pending,seconds,conflict,blocked,confirm,bonusConfirm,navOpen,edit,readying]);

  async function doEnterBonus() {
    setEnteringBonus(true);
    try {
      await enterBonus();
      setBonusConfirm(false);
    } catch (e) {
      setError(e.message);
      setBonusConfirm(false);
    } finally {
      setEnteringBonus(false);
    }
  }

  async function doSubmit() {
    setSubmitting(true);
    try {
      await submit();
    } catch (e) {
      setError(e.message);
      setConfirm(false);
    } finally {
      setSubmitting(false);
    }
  }
  if (!a || !q)
    return (
      <div className="container page">
        <ErrorBox error={error} retry={load} home />
        {!error && <Loading />}
      </div>
    );
  if (readying) return <GetReady attempt={a} seconds={ready} loaded={loaded} onBegin={begin} />;
  const current = pending[q.id] || a.answers[q.id] || {},
    all = { ...a.answers, ...pending };
  const committed = a.questions.filter((x) =>
    String(a.answers[x.id]?.value || "").trim(),
  ).length;
  const mainCommitted = bonusRule ? a.questions.filter((x) => !x.bonus && String(a.answers[x.id]?.value || "").trim()).length : 0;
  const sectionCommitted = qs.filter((x) => String(a.answers[x.id]?.value || "").trim()).length;
  const gate = bonusRule && <BonusGate rule={bonusRule} open={bonusOpen} answered={mainCommitted} pending={nPendingCount(pending)} ended={seconds === 0} online={online} onEnter={() => setBonusConfirm(true)} />;
  const marked = qs.filter((x) => all[x.id]?.marked).length,
    nPending = Object.keys(pending).length;
  const sheet = a.solution?.offered ? a.solution.open : null;
  const time =
    seconds === null
      ? "Untimed"
      : sheet && sheet.paper_left != null ? clock(Math.ceil(sheet.paper_left))
      : clock(a.rules.minutes ? Math.min(seconds, a.rules.minutes * 60) : seconds);
  const assetBlocked = Object.keys(blocked).some((k) =>
    k.startsWith(q.id + ":"),
  );
  const locked = seconds === 0 || conflict || assetBlocked;
  const seenLock = !!a.solution?.questions?.[q.id]?.locked;
  const solFrozen = !!sheet || seenLock;
  async function openSolution(qid) {
    setError("");
    try { const r = await solutionAction("open", qid); setSolContent(r.solution); } catch (e) { setError(e.message); }
  }
  async function closeSolution(auto) {
    const at = qs.findIndex((x) => x.id === sheet.question_id);
    try { await solutionAction("close", sheet.question_id); } catch (e) { setError(e.message); } finally { setSolContent(null); }
    if (auto && at >= 0) { if (at < qs.length - 1) setIndex(at + 1); else setNavOpen(true); }   // 10 minutes up: on to the next question (last one: the navigator)
  }
  function assetState(i, failed) {
    setBlocked((old) => {
      const b = { ...old };
      if (failed) b[q.id + ":" + i] = true;
      else delete b[q.id + ":" + i];
      return b;
    });
  }
  // New look: the question area shows only the question; each option's own picture sits on its button.
  const cut = q.pieces?.length ? q.pieces : null;
  const drawPiece = (i, p, width) => (
    <PieceImage key={i} path={`/attempts/${id}/questions/${q.id}/asset/piece/${i}`} alt={p.part === "q" ? `Question ${q.number}` : `Option ${p.part}`}
      width={width} ratio={p.w / p.h} testId={`player-piece-${i}`} onError={() => assetState(i, true)} onLoad={() => assetState(i, false)} />
  );
  return (
    <QuestionReportsProvider attemptId={id}><div className="player-layout">
      <header className="player-header feature-dark" data-testid="player-header">
        <div onClickCapture={e=>{e.preventDefault();setExitOpen(true)}}><Logo testId="player-logo" onDark /></div>
        <div className="player-title">
          <strong>{a.title}</strong>
          <span>
            {a.exam} ·{" "}
            {a.mode === "preview"
              ? "Unapproved private preview"
              : a.mode === "retry"
                ? "Untimed revision · repeated exposure"
                : "Nonofficial practice"}
          </span>
        </div>
        <span className="player-light-label" data-testid="player-light-mode">Original source pages</span>
        <div
          className={
            "player-timer " +
            (seconds !== null && seconds < 300 ? "urgent" : "")
          }
        >
          <Clock3 size={18} />
          <span data-testid="player-timer">{time}</span>
          {sheet && seconds !== null && <span className="timer-paused" data-testid="player-timer-paused">Ruki hai</span>}
        </div>
      </header>
      <div className="player-savebar">
        <Button variant="link" onClick={()=>setExitOpen(true)} data-testid="player-home">
          <ArrowLeft size={14} /> Leave test
        </Button>
        <span
          data-testid="player-save-state-indicator"
          role="status"
          className={nPending ? "pending" : "saved"}
        >
          {!online ? (
            <CloudOff size={16} />
          ) : saving ? (
            <Loader2 size={16} className="spin" />
          ) : nPending ? (
            <Clock3 size={16} data-testid="player-save-pending-icon" />
          ) : (
            <CheckCircle2 size={16} />
          )}{" "}
          {!online
            ? `Offline · ${nPending} pending`
            : saving
              ? "Saving…"
              : nPending
                ? `${nPending} pending · not yet acknowledged`
                : "All responses saved"}
        </span>
        <span className="player-progress">
          {bonusRule ? `${sectionCommitted} / ${qs.length} saved answers · ${bonusOpen ? "Bonus section" : "Main section"}` : `${committed} / ${a.count} saved answers`}
        </span>
      </div>
      <p className="compact-practice-note">
        Compact mobile practice · Server time controls the deadline
      </p>
      <SubjectTabs parts={parts} current={q?.subject} onPick={setIndex}
        answered={p => qs.slice(p.first, p.first + p.count).filter(x => all[x.id]?.value?.trim()).length} />
      <div className="player-body">
        <aside className={"question-navigator " + (navOpen ? "open" : "")}>
          <Button variant="ghost"
            className="navigator-heading"
            data-testid="player-navigator-toggle"
            onClick={() => setNavOpen(!navOpen)}
            aria-expanded={navOpen}
          >
            <strong>Question navigator</strong>
            <ChevronDown size={18} />
          </Button>
          <div className="navigator-content">
            {Array.from(new Set(qs.map((x) => x.subject))).map(
              (subject) => (
                <div className={"nav-subject" + (subject === q?.subject ? " current-part" : "")} key={subject} data-testid={"player-nav-part-" + String(subject).toLowerCase()}>
                  <h4>{subject}</h4>
                  <div className="number-grid">
                    {qs.map((x, i) =>
                      x.subject !== subject ? null : (
                        <Button variant="ghost"
                          key={x.id}
                          data-testid={"player-question-nav-" + x.number}
                          className={
                            (index === i ? "current " : "") +
                            (all[x.id]?.value?.trim() ? "answered " : "") +
                            (all[x.id]?.marked ? "marked " : "") +
                            (a.visited?.includes(x.id) ? "visited " : "") +
                            (pending[x.id] ? "pending-answer" : "")
                          }
                          aria-label={`Question ${x.number}, ${all[x.id]?.value?.trim() ? "answered" : a.visited?.includes(x.id) ? "visited, unanswered" : "not visited"}${all[x.id]?.marked ? ", marked for review" : ""}${pending[x.id] ? ", pending save" : ""}`}
                          aria-current={index === i ? "step" : undefined}
                          onClick={() => {
                            setIndex(i);
                            setNavOpen(false);
                          }}
                        >
                          {x.number}
                          {all[x.id]?.marked ? (
                            <Flag size={8} />
                          ) : all[x.id]?.value?.trim() ? (
                            <Check size={9} />
                          ) : null}
                        </Button>
                      ),
                    )}
                  </div>
                </div>
              ),
            )}
            <div className="nav-legend">
              <span>
                <i />
                Not visited
              </span>
              <span>
                <i className="legend-visited" />
                Visited · blank
              </span>
              <span>
                <i className="legend-answered" />✓ Answered
              </span>
              <span>
                <i className="legend-marked" />⚑ For review
              </span>
              <span>
                <i className="legend-both" />✓ + ⚑ Both
              </span>
              <span>
                <i className="legend-pending" />
                Pending save
              </span>
            </div>
            {gate}
            <Button variant="ghost"
              className="btn btn-primary full-width"
              data-testid="player-submit-button"
              onClick={() => setConfirm(true)}
              disabled={seconds === 0 || !online}
            >
              <Send size={17} /> Review & submit
            </Button>
            <p className="navigator-note">
              Free navigation · Original order preserved. Skipped questions
              receive 0 marks.
            </p>
          </div>
        </aside>
        <section className="player-question-area">
          <ErrorBox error={error} />
          {bonusRule && <div className="bonus-gate-inline">{React.cloneElement(gate, { testId: 'player-bonus-gate-inline' })}</div>}
          {conflict && (
            <div className="notice amber">
              <span>
                Another saved version exists. Local drafts are retained until
                you choose to discard them.
              </span>
              <Button variant="ghost"
                className="btn btn-secondary"
                data-testid="discard-conflicting-drafts"
                onClick={discard}
              >
                Use server-saved answers
              </Button>
            </div>
          )}
          {seconds === 0 && (
            <div className="notice amber">
              Time has ended. Pending drafts cannot be scored. Reconnect to
              retrieve your result.
            </div>
          )}
          <SolutionRuleCard block={a.solution} attemptId={a.id} compact />
          <article className="card question-card">
            <div className="question-topline">
              <Badge className={'subject-badge subject-tone-' + subjectSlug(q.subject)} data-testid="player-question-subject">{q.subject}</Badge>
              <span>
                {q.type === "integer" ? "Integer answer" : "Single correct"} · +
                {a.rules.correct} / {a.rules.wrong}
              </span>
            </div>
            <div className="question-heading">
              <h2 data-testid="player-question-heading">Question {q.number}</h2>
              <div className="question-heading-actions">
              <Button variant="ghost"
                className={
                  "btn btn-quiet " + (current.marked ? "review-active" : "")
                }
                data-testid="player-mark-review-toggle"
                aria-pressed={!!current.marked}
                disabled={locked}
                onClick={() => edit(q.id, { marked: !current.marked })}
              >
                <Flag size={17} />
                {current.marked ? "Marked for review" : "Mark for review"}
              </Button>
              <SolutionButton block={a.solution} qid={q.id} onOpen={openSolution} disabled={locked} online={online} />
              </div>
            </div>
            <PieceScaleProvider key={"pieces-" + q.id} pieces={cut || NO_PIECES}>
            <div data-testid="player-question-stem">
              {cut ? <PieceStem pieces={cut} draw={drawPiece} testId="player-piece-stem" /> : <QuestionContent
                question={q}
                readable
                base={`/attempts/${id}/questions/${q.id}`}
                onAssetError={(i) => assetState(i, true)}
                onAssetLoad={(i) => assetState(i, false)}
              />}
            </div>
            {assetBlocked && (
              <div className="notice amber">
                A required source image did not load. Retry it above before
                answering; do not guess missing content.
              </div>
            )}
            {!cut&&q.type==='mcq'&&q.render_mode==='source'&&<p className="source-options-hint" data-testid="player-source-options-hint">{Object.keys(q.typed_options||{}).length ? 'Read the options in the picture above. Options the picture does not show are typed below.' : q.source_option_labels ? 'Read options 1–4 in the original image above, then select the matching number.' : 'Read options A–D in the original image above, then select the matching letter.'}</p>}
            {seenLock && (
              <div className="notice solution-seen-note" data-testid="player-solution-locked-note">
                Is sawaal ka solution dekh liya hai, isliye jawab pakka hai. Sirf “Mark for review” badal sakte hain.
              </div>
            )}
            <fieldset disabled={(cut && q.type === "mcq" ? seconds === 0 || conflict : locked) || solFrozen} className={"answer-fieldset" + (seenLock ? " is-solution-locked" : "")}>
              <legend>
                {q.type === "mcq" || MCQ_ONLY
                  ? "Select one answer"
                  : "Enter your integer answer"}
              </legend>
              {q.type === "mcq" && cut ? (
                <PieceOptions pieces={cut} options={Object.keys(q.options || {})} labels={q.source_option_labels || {}} typed={q.typed_options || {}}
                  draw={drawPiece} name={q.id} value={current.value} disabled={locked || solFrozen} onPick={(key) => edit(q.id, { value: key })} />
              ) : q.type === "mcq" ? (
                <div className={'answer-options ' + (q.render_mode==='source'?'answer-options-source'+(Object.keys(q.typed_options||{}).length?' has-typed':''):'')}>
                  {Object.entries(q.options || {}).map(([key, value]) => (
                    <label
                      key={key}
                      className={
                        "answer-option " +
                        (current.value === key ? "selected" : "")
                      }
                    >
                      <input
                        type="radio"
                        name={q.id}
                        value={key}
                        checked={current.value === key}
                        onChange={() => edit(q.id, { value: key })}
                        data-testid={"player-option-" + key}
                      />
                      <span className="option-index" data-testid={'player-option-label-' + key}>{q.source_option_labels?.[key] || key}</span>
                      <div className="option-copy" data-testid={'player-option-math-' + key}>
                        {q.render_mode === 'source'
                          ? (q.typed_options?.[key] ? <MathText text={q.typed_options[key]} /> : `Option ${q.source_option_labels?.[key] || key} (as shown above)`)
                          : <MathText text={value} />}
                      </div>
                      {current.value === key && (
                        <span className="selected-tick">
                          <Check size={16} />
                        </span>
                      )}
                    </label>
                  ))}
                </div>
              ) : MCQ_ONLY ? (
                <p className="muted-text" data-testid="player-mcq-only-note">Is sawaal ke options nahi mile. Isse chhod kar aage badhiye.</p>
              ) : (
                <>
                  <Input
                    className="numerical-input"
                    type="text"
                    inputMode="text"
                    aria-label="Integer answer"
                    data-testid="player-numerical-input"
                    onFocus={e => { const input = e.currentTarget; if (window.innerWidth <= 640) window.setTimeout(() => { if (document.activeElement === input) input.scrollIntoView({block:'center', behavior:'auto'}); }, 250); }}
                    placeholder="e.g. 13440"
                    maxLength={30}
                    value={current.value || ""}
                    onChange={(e) => edit(q.id, { value: e.target.value })}
                  />
                  <p className="input-hint">
                    Exact integer. Zero, negatives, leading zeros and five-digit
                    answers are accepted. No decimal rounding.
                  </p>
                </>
              )}
            </fieldset>
            </PieceScaleProvider>
            <Button variant="ghost"
              className={"text-button clear-answer" + (solFrozen ? " is-frozen" : "")}
              data-testid="player-clear-response-button"
              disabled={!current.value || locked || solFrozen}
              onClick={() => edit(q.id, { value: "" })}
            >
              <RotateCcw size={14} /> Clear response
            </Button>
            <QuestionReport key={"report-"+q.id} attemptId={id} questionId={q.id} number={q.number} context="attempt" />
            <PlayerConfidencePanel
              key={q.id}
              questionId={q.id}
              preference={confidencePreferences[q.id]}
              observation={a.confidence_observations?.[q.id]}
              changed={a.confidence_changed_questions?.includes(q.id)}
              answerChosen={!!String(current.value || '').trim()}
              disabled={locked || solFrozen}
              onSave={chooseConfidence}
              online={online}
            />
            <div className="question-navigation">
              <Button variant="ghost"
                className="btn btn-secondary"
                data-testid="player-previous"
                data-player-nav=""
                disabled={index === 0}
                onClick={() => setIndex(index - 1)}
              >
                <ArrowLeft size={17} /> Previous
              </Button>
              <span>
                {index + 1} of {qs.length}
              </span>
              {index < qs.length - 1 ? (
                <Button variant="ghost"
                  className="btn btn-primary"
                  data-testid="player-next"
                  data-player-nav=""
                  onClick={() => setIndex(index + 1)}
                >
                  Next question <ArrowRight size={17} />
                </Button>
              ) : (
                <Button variant="ghost"
                  className="btn btn-primary"
                  data-testid="player-finish"
                  disabled={seconds === 0 || !online}
                  onClick={() => setConfirm(true)}
                >
                  Review & submit <Send size={17} />
                </Button>
              )}
            </div>
            <div className="player-shortcuts" data-testid="player-shortcuts-help"><span><kbd>←</kbd> <kbd>→</kbd> Navigate</span><span><kbd>{q.source_option_labels ? '1–4' : 'A–D'}</kbd> Answer</span><span><kbd>M</kbd> Mark for review</span><span>Shortcuts pause while a control has focus.</span></div>
          </article>
          <p className="practice-note">
            Focus on the question. This is home practice, not a proctored
            examination or an official readiness prediction.
          </p>
        </section>
      </div>
      <Confirm
        open={confirm}
        onClose={() => setConfirm(false)}
        title="Ready to submit your attempt?"
        button="Submit & see results"
        busy={submitting}
        onConfirm={doSubmit}
      >
        <p>
          Submission is final. {a.mode==='series_live'?'Your score and solutions open right away. Your All India rank joins at 11:59 PM IST.':'Your result and available solutions are released afterward.'}
        </p>
        <div className="submission-stats">
          <span>
            <strong>{committedOrDraft(a, all)}</strong>Answered
          </span>
          <span>
            <strong>{a.count - committedOrDraft(a, all)}</strong>Unanswered
          </span>
          <span>
            <strong>{marked}</strong>For review
          </span>
        </div>
        <p>
          <strong>{nPending}</strong> unsaved draft(s). {committed} answers are
          currently acknowledged by the server.
        </p>
        {nPending > 0 && (
          <p className="warning-text">
            Pending responses must be acknowledged before submission.{MCQ_ONLY ? "" : " Invalid integer drafts need correction."}
          </p>
        )}
        <p>
          Unanswered questions earn 0 marks. Marked questions are scored using
          their saved response.
        </p>
      </Confirm>
      {bonusRule && <BonusConfirm open={bonusConfirm} onClose={() => setBonusConfirm(false)} onConfirm={doEnterBonus} busy={enteringBonus} rule={bonusRule} marking={a.rules} />}
      <Confirm open={exitOpen} onClose={()=>setExitOpen(false)} title="Leave this test for now?" button="Leave test" onConfirm={()=>nav(a.test_pass?'/test-pass':safeExamReturn(location.state?.returnTo,a.series_id?seriesPath(a.series_id):examPath(a.exam)+'/results'))}>
        <p>Your original timer keeps running. Server-saved answers remain; {nPending} local draft(s) are not yet acknowledged. Resume this same attempt from My Tests.</p>
      </Confirm>
      {sheet && <SolutionSheet key={sheet.question_id + ':' + sheet.opened_at} attemptId={id} open={sheet} number={a.questions.find((x) => x.id === sheet.question_id)?.number}
        initial={solContent} serverNow={serverNow} onClose={closeSolution} />}
    </div></QuestionReportsProvider>
  );
}

const NO_PIECES = [];
const nPendingCount = (pending) => Object.keys(pending).length;
const clock = (n) => [Math.floor(n / 3600), Math.floor((n % 3600) / 60), n % 60].map((v) => String(v).padStart(2, "0")).join(":");
const committedOrDraft = (a, all) => a.questions.filter((x) => String(all[x.id]?.value || "").trim()).length;
