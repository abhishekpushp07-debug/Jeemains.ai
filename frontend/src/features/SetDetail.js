import { examPath, safeExamReturn, seriesPath, JEE_SERIES, SERIES } from '../lib/exams';
import React, { useEffect, useState, useRef } from 'react';
import { Link, useParams, useSearchParams, useNavigate, useLocation } from 'react-router-dom';
import { ArrowLeft, ArrowRight, Clock3, ShieldCheck, Loader2, FileQuestion, Flag, PlayCircle, BookOpenCheck, Rocket } from 'lucide-react';
import { api, postWhenFree } from '../lib/api';
import { rememberStartedAttempt } from '../lib/privateResources';
import { loadPack, PACK_HEADERS } from '../lib/pack';
import { useAuth } from '../lib/auth';
import { PageTitle, Loading, ErrorBox } from '../components/Shared';
import { LiveLater } from '../components/LiveBanner';
import { LIVE_DAY } from '../lib/liveStatus';
import { Button } from '../components/ui/button';
import { SavePaperButton } from '../components/SavePaperButton';
import { Card } from '../components/ui/card';
import {PROFILE} from '../lib/examProfile';

const STEPS = [
  [PlayCircle, 'Press Start test.'],
  [BookOpenCheck, 'Read 6 quick rules for 60 seconds while your whole paper loads.'],
  [Rocket, 'Press Begin now, or wait. Your clock starts only then.'],
];

function SeriesNote({ s }) {
  if (!s.series_id) return null;
  return <div className="series-preflight-note" data-testid="series-preflight-rules">
    <strong>{s.series_id === JEE_SERIES ? SERIES.short : 'All India series'} · {s.series_date} (IST)</strong>
    <p>{s.series_id === JEE_SERIES ? 'Live starts 12:01 AM–8:59 PM. ' : ''}One live attempt today; resuming keeps your deadline. Score and solutions open right after you submit. Your All India rank joins when the day closes at 11:59 PM.</p>
  </div>;
}

function MisfireNote({ s }) {
  if (s.test_kind !== 'misfire' || !s.misfire) return null;
  const sum = c => Object.values(c || {}).reduce((n, v) => n + (v || 0), 0), asked = sum(s.misfire.asked), given = sum(s.misfire.given);
  return <div className="series-preflight-note" data-testid="set-misfire-note">
    <strong data-testid="set-misfire-asked">Maange {asked}, mile {given}</strong>
    <p>{asked > given ? 'Chune hue chapters mein itne hi khule sawaal the, isliye mock mein utne hi hain. ' : ''}Har sahi jawab "Samajh gaya" mein chala jayega; galat ya chhode sawaal Misfire mein waise hi khule rahenge.</p>
  </div>;
}

function Facts({ s }) {
  const count = s.count ?? s.questions?.length, minutes = s.rules.minutes;
  return <>
    <div className="instruction-facts" data-testid="set-facts">
      <div><FileQuestion size={18} /><strong data-testid="set-question-count">{count}</strong><span>Questions</span></div>
      <div><Clock3 size={18} /><strong data-testid="set-duration">{minutes ? (minutes < 1 ? minutes * 60 : minutes) : 'No limit'}</strong><span>{minutes ? (minutes < 1 ? 'Seconds' : 'Minutes') : 'Untimed practice'}</span></div>
      <div><Flag size={18} /><strong data-testid="set-maximum-marks">{s.maximum ?? count * s.rules.correct}</strong><span>Maximum marks</span></div>
    </div>
    <p className="set-paper-line" data-testid="set-paper-line">{count} questions{minutes >= 1 ? ` · ${minutes} minutes` : ''} · maximum {s.maximum ?? count * s.rules.correct}</p>
    <div className="marks-rule" data-testid="set-marking-rule"><span>+{s.rules.correct} correct</span><span>{s.rules.wrong} incorrect</span><span>0 unanswered</span></div>
  </>;
}

export default function SetDetail() {
  const { id } = useParams();
  const [params] = useSearchParams();
  const preview = params.get('preview') === 'true';
  const { user, checking } = useAuth();
  const userId = user?.id;
  const nav = useNavigate();
  const location = useLocation();
  const backParam = params.get('back');
  const previewBack = location.state?.previewBack || (backParam && backParam.startsWith('/super-admin') ? backParam : null);
  const [s, setS] = useState(null);
  const [error, setError] = useState('');
  const [calm, setCalm] = useState(false);   // Phase 98 (NeetLive): a 429 on Start (paused starts, Phase 93 "Thoda ruko") is a calm note, not an error
  const [busy, setBusy] = useState(false);
  const [retry, setRetry] = useState(0);
  const key = useRef(null);
  const autoStarted = useRef(false);
  const choice = s?.test_kind === 'choice', misfire = s?.test_kind === 'misfire', high = s?.test_kind === 'high_chance', matched = s?.test_kind === 'matched', own = choice || misfire || high || matched, tp = !!s?.test_pass;
  const returnTo = tp ? '/test-pass' : safeExamReturn(location.state?.returnTo, s ? choice ? '/choice' : matched ? '/matched' : misfire ? '/misfire?tab=mock' : high ? '/high-chance' : s.series_id ? seriesPath(s.series_id) : s.catalog_path ? s.catalog_path+((s.chapter_book_id||s.test_kind==='chapter')&&s.chapter_subject?'?subject='+encodeURIComponent(s.chapter_subject):'') : examPath(s.exam)+(s.chapter_book_id||s.test_kind==='chapter'?'/chapters'+(s.chapter_subject?'?subject='+encodeURIComponent(s.chapter_subject):''):s.test_kind==='pyq'?'/pyq':'/mocks') : '/home');
  useEffect(() => {
    const controller = new AbortController();
    setS(null); setError('');
    if (!checking) {
      key.current = sessionStorage.getItem('tejas-start-' + id) || crypto.randomUUID();
      sessionStorage.setItem('tejas-start-' + id, key.current);
      const path = preview ? '/studio/sets/' + id : (userId ? '/my/sets/' : '/sets/') + id;
      api(path, { signal: controller.signal })
        .then(d => { if (!controller.signal.aborted) setS(d); })
        .catch(e => { if (!controller.signal.aborted) setError(e.message); });
    }
    return () => controller.abort();
  }, [id, preview, userId, checking, retry]);
  async function start() {
    setBusy(true); setError(''); setCalm(false);
    try {
      const a = await postWhenFree('/sets/' + id + '/start', { preview, start_key: key.current, get_ready: true }, 4, { headers: PACK_HEADERS });
      if (a.pack) loadPack(a.pack).catch(() => {});   // Phase 93: the shared pack starts loading while the player opens
      sessionStorage.removeItem('tejas-start-' + id);
      rememberStartedAttempt(userId, a);
      nav(a.status === 'completed' ? '/results/' + a.id : '/attempts/' + a.id, { state: { returnTo } });
    } catch (e) { setError(e.message); setCalm(LIVE_DAY && e.status === 429); setBusy(false); }
  }
  // A tap on a finished, unattempted series day starts its paper straight away (once).
  useEffect(() => {
    if (!s || !userId || preview || autoStarted.current || !location.state?.autoStart) return;
    autoStarted.current = true;
    nav(location.pathname + location.search, { replace: true, state: { ...location.state, autoStart: false } });
    start();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [s, userId]);
  if (!s) return <div className="container page"><ErrorBox error={error} retry={() => setRetry(v => v + 1)} />{!error && <Loading />}</div>;
  return (
    <div className="container page set-detail set-simple" data-testid="set-detail-page">
      <Link className="breadcrumb" data-testid="set-back" to={preview ? previewBack || '/studio/' + id : returnTo}><ArrowLeft size={15} /> {preview ? (previewBack ? 'Back to Master' : 'Back to Content Studio') : tp ? 'Back to Aage ke AITS' : choice ? 'Back to Student Choice' : misfire ? 'Back to Misfire' : high ? 'Back to High chance' : s.series_id ? 'Back to All India series' : 'Back to '+s.exam+' tests'}</Link>
      <PageTitle eyebrow={preview ? 'PRIVATE REVIEW · NOT APPROVED CONTENT' : choice ? `${s.exam.toUpperCase()} · STUDENT CHOICE` : misfire ? `${s.exam.toUpperCase()} · MISFIRE MOCK` : high ? `${s.exam.toUpperCase()} · HIGH CHANCE MOCK` : matched ? `${s.exam.toUpperCase()} · MATCHED PAPER` : s.series_id ? `${s.exam.toUpperCase()} · ALL INDIA TEST SERIES` : `${s.exam.toUpperCase()} · INDEPENDENT PRACTICE`} title={s.title} description={s.test_kind === 'pyq' ? `A complete dated ${PROFILE.key} paper. Original supplied solutions unlock after you submit.` : s.test_kind === 'shift' ? 'A real JEE Main 2027 January paper, shift by shift. Solutions unlock after you submit.' : choice ? `Aapka apna paper: ${PROFILE.key} ke chapter-wise sawaal. Result, analysis aur solutions har paper ki tarah milenge. Is test par Rank nahi banta.` : misfire ? 'Aapke apne khule Misfire sawaal, waise hi jaise paper mein dekhe the. Result, analysis aur solutions har paper ki tarah milenge. Is test par Rank nahi banta.' : high ? `Sabse zyada repeat hone wale concepts ke ${PROFILE.key} sawaal, aapka apna mock. Result, analysis aur solutions har paper ki tarah milenge. Is test par Rank nahi banta.` : matched ? `Hamare All India Test Series ke woh sawaal jo ${PROFILE.key === 'JEE Main' ? 'JEE Main 2027' : PROFILE.key} mein aaye. Solutions mein har sawaal ke neeche ${PROFILE.key === 'JEE Main' ? 'JEE' : PROFILE.key} ka asli sawaal bhi dikhta hai. Is test par Rank nahi banta.` : s.source} action={!preview&&user&&!own?<SavePaperButton setId={id}/>:null} />
      {preview && <div className="notice amber" data-testid="private-preview-notice">Private draft preview. Questions and solutions still require review. Starting does not approve or publish this paper.</div>}
      <SeriesNote s={s} />
      <MisfireNote s={s} />
      <Card className="card set-start-card" data-testid="set-instructions">
        <Facts s={s} />
        <h2 data-testid="set-before-start-heading">How it works</h2>
        <ol className="set-steps" data-testid="set-steps">{STEPS.map(([Icon, text], i) => <li key={i}><span className="set-step-icon"><Icon size={18} aria-hidden="true" /></span><span>{text}</span></li>)}</ol>
        {user
          ? <Button className="btn btn-primary full-width set-start-button" data-testid="set-preflight-start-button" disabled={busy} onClick={start}>{busy ? <Loader2 className="spin" size={18} /> : null}Start {preview ? 'private preview' : 'test'}<ArrowRight size={18} /></Button>
          : <Button asChild className="btn btn-primary full-width"><Link data-testid="preflight-login" to={'/login?next=' + encodeURIComponent('/sets/' + id)}>Sign in to start<ArrowRight size={17} /></Link></Button>}
        {calm && error ? <LiveLater kind="start" text={error} /> : <ErrorBox error={error} />}
        <small className="preflight-clock-note" data-testid="preflight-clock-notice"><Clock3 size={14} /> The clock starts only when your paper opens.</small>
        <small data-testid="preflight-profile-notice"><ShieldCheck size={14} /> Saved to this number’s practice profile.</small>
      </Card>
    </div>
  );
}
