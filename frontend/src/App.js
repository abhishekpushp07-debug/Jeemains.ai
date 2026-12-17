import { LiveBanner } from './components/LiveBanner';
import SITE from './exam-site.json';
import React, { lazy, Suspense, useEffect, useState } from "react";
import {
  BrowserRouter,
  Routes,
  Route,
  useLocation,
  useParams,
  Navigate,
} from "react-router-dom";
import { Toaster } from "./components/ui/sonner";
import { Button } from './components/ui/button';
import { AuthProvider, useAuth } from "./lib/auth";
import { captureSource, trackPage } from "./lib/track";
import { prefetchNext } from "./lib/prefetch";
import "./lib/theme";
import { BottomTabs } from './components/BottomTabs';
import { AppFirstGate, AppleRapidCard } from './components/AppFirst';
import { useGlimpse } from './lib/appFirst';
import { leavingHere } from './lib/signOutHome';
import { api } from './lib/api';
import { applySeriesWords } from './lib/exams';
import { HOME_EXAM, RETIRED_EXAMS, SERIES, SERIES_PATH, OLD_SERIES_SLUG } from './lib/exams';
import { PROFILE, SCORE_PATH } from './lib/examProfile';
import { ComingSoon } from './components/ComingSoon';
import { Header, Footer, Loading, Empty } from "./components/Shared";
import Landing from "./features/Landing";
import { RouteHead } from "./seo/Head";
import "./App.css";
import "./exam-refinement.css";
import "./simple-navigation.css";
import "./full-mocks.css";
import "./result-analysis.css";
const Auth = lazy(() => import("./features/Auth"));
const RapidFireContinue = lazy(() => import("./features/RapidFireContinue"));
const Exams = lazy(() => import("./features/Exams"));
const AdminWorkspace = lazy(() => import('./features/admin/AdminWorkspace'));
const BookSeries = lazy(() => import('./features/BookSeries'));
const Profile = lazy(() => import('./features/Profile'));
import './learning-workspace.css';
import './bitsat-branches.css';
import './live-series.css';
import './series-streak.css';
import './exam-light.css';
import './vibrant-ui.css';
import './pyq.css';
import './admin.css';
import './master.css';
import './cut-tool.css';
import './analysis2.css';
import './app-theme.css';
import './glow.css';
import './bitsat-look.css';
import './mytests-look.css';
import './result-look.css';
import './seo.css';
import './guides.css';
import './series-app.css';
import './neet-subjects.css';
import { WITCIRCLE } from './lib/witcircle';
const Rank = lazy(() => import('./features/Rank'));
const NeetRank = lazy(() => import('./features/NeetRank'));
const NeetRapidFire = lazy(() => import('./features/NeetRapidFire'));
const Matched = lazy(() => import('./features/Matched'));
const Mission = lazy(() => import('./features/Mission'));
const Misfire = lazy(() => import('./features/Misfire'));
const StudentChoice = lazy(() => import('./features/StudentChoice'));
const HighChance = lazy(() => import('./features/HighChance'));
const Score200Hub = lazy(() => import('./features/score200/Score200Hub'));
const Score200Series = lazy(() => import('./features/score200/Score200Series'));
const TestPass = lazy(() => import('./features/TestPass'));
const PyqCatalogue = lazy(() => import('./features/PyqCatalogue'));
const AttemptPapers = lazy(() => import('./features/AttemptPapers'));
const LiveSeries = lazy(() => import('./features/LiveSeries'));
const SeriesAnalysis = lazy(() => import('./features/SeriesAnalysis'));
const Home = lazy(() => import("./features/Home"));
const ExamHub = lazy(() => import("./features/ExamHub"));
const ExamSection = lazy(() => import("./features/ExamSection"));
const ExamHistory = lazy(() => import("./features/ExamHistory"));
const SavedDrafts = lazy(() => import("./features/SavedDrafts"));
const SetDetail = lazy(() => import("./features/SetDetail"));
const Player = lazy(() => import("./features/Player"));
const Results = lazy(() => import("./features/Results"));
const Competitions = lazy(() => import('./features/Competitions'));
const Compare = lazy(() => import('./features/Compare'));
const StudioImport = lazy(() => import('./features/StudioImport'));
const ChapterBookStudio = lazy(() => import('./features/ChapterBookStudio'));
const Info = lazy(() => import("./features/Info"));
const Contact = lazy(() => import("./features/Contact"));
const SeoPage = lazy(() => import("./features/SeoPage"));
const NeetPyqPage = lazy(() => import("./features/NeetPyqPage"));
const GuideIndex = lazy(() => import("./features/Guides").then(m => ({default: m.GuideIndex})));
const GuideArticle = lazy(() => import("./features/Guides").then(m => ({default: m.GuideArticle})));
const DeleteAccount = lazy(() => import("./features/DeleteAccount"));
const SectionPreview = lazy(() => import('./features/SectionPreview'));
const SeriesPage = lazy(() => import('./features/SeriesPage'));
/** An old series address (JeeLive's OLD_SERIES_SLUG path or the series id): students go to the same page on the home series path. */
function OldScore() {
  const loc = useLocation();
  return <Navigate to={SCORE_PATH + loc.pathname.slice('/score-200'.length) + loc.search} replace />;
}

function OldSeries({from = '/series/' + OLD_SERIES_SLUG}) {
  const loc = useLocation();
  return <Navigate to={SERIES_PATH + loc.pathname.slice(from.length) + loc.search} replace />;
}

function Protected({ children, staff = false }) {
  const { user, checking } = useAuth();
  const loc = useLocation();
  const glimpse = useGlimpse();
  if (checking) return <Loading />;
  if (!user && glimpse && !staff) return children;
  if (!user && !staff && leavingHere(loc.pathname + loc.search)) return <Navigate to="/" replace />;
  if (!user)
    return (
      <Navigate
        to={
          (staff ? "/owner-login?next=" : "/login?next=") +
          encodeURIComponent(loc.pathname + loc.search)
        }
        replace
      />
    );
  if (staff && !["owner", "reviewer"].includes(user.role))
    return (
      <Navigate
        to={
          "/owner-login?next=" + encodeURIComponent(loc.pathname + loc.search)
        }
        replace
      />
    );
  return children;
}
const STALE_RELOAD = 'tejas-stale-reload';
class Boundary extends React.Component {
  state = { error: false, reloading: false };
  static getDerivedStateFromError() {
    return { error: true };
  }
  componentDidCatch(error) {
    // A tab opened before a deploy asks for screen files that no longer exist: reload once to get the new ones.
    if (error?.name !== 'ChunkLoadError' && !/Loading (CSS )?chunk|dynamically imported module/i.test(error?.message || '')) return;
    if (Date.now() - Number(sessionStorage.getItem(STALE_RELOAD) || 0) < 60000) return;
    sessionStorage.setItem(STALE_RELOAD, String(Date.now()));
    this.setState({ reloading: true });
    window.location.reload();
  }
  render() {
    if (this.state.reloading) return <Loading />;
    return this.state.error ? (
      <div className="container section">
        <h1>We couldn’t open this screen.</h1>
        <p>Your saved attempts are retained. Reload to try again.</p>
        <Button
          className="btn btn-primary"
          data-testid="reload-app"
          onClick={() => window.location.reload()}
        >
          Reload screen
        </Button>
      </div>
    ) : (
      this.props.children
    );
  }
}
function PlayerRoute() {
  const {id} = useParams();
  const {user} = useAuth();
  return <Player key={`${user.id}:${id}`} />;
}
function LegacyUploads() {
  const loc = useLocation();
  return <Navigate to={'/super-admin/upload' + loc.search} replace />;
}
function StudioHome() {
  return <Navigate to="/super-admin" replace />;
}
// Phase 103b Z1: a site may give the 404 its own words (LOCAL "not_found" in exam-site.json; NeetLive Hinglish); JeeLive keeps its English.
const NF = {h1: 'Page not found', title: 'This page isn’t here', hint: 'Use Explore exams to find an available practice set.', exams: 'Explore exams', home: 'Home', ...SITE.not_found};
function NotFound() {
  return <div className="container page" data-testid="not-found-page"><h1 className="sr-only">{NF.h1}</h1><Empty title={NF.title} action={<div className="not-found-links">
    <Button asChild className="btn btn-primary"><a href="/exams" data-testid="not-found-exams">{NF.exams}</a></Button>
    <Button asChild variant="outline"><a href="/" data-testid="not-found-home">{NF.home}</a></Button>
    <Button asChild variant="outline"><a href="/neet-ug/free-mock-tests" data-testid="not-found-free-mocks">Free NEET UG mocks</a></Button></div>}>
    {NF.hint}
  </Empty></div>;
}
const SEO_PATHS = ['/about', '/how-we-check', '/neet-ug/2027', '/neet-ug/free-mock-tests', '/neet-ug/pyq', '/neet-ug/chapter-wise/physics',
  '/neet-ug/chapter-wise/chemistry', '/neet-ug/chapter-wise/botany', '/neet-ug/chapter-wise/zoology'];
// Phase 31: JeeLive's public pages are not NeetLive pages: each old address goes to its NEET page (never a broken JEE page).
const OLD_SEO = {'/jee-main/2027': '/neet-ug/2027', '/jee-main/free-mock-tests': '/neet-ug/free-mock-tests', '/jee-main/pyq': '/neet-ug/pyq',
  '/jee-main/chapter-wise/physics': '/neet-ug/chapter-wise/physics', '/jee-main/chapter-wise/chemistry': '/neet-ug/chapter-wise/chemistry',
  '/jee-main/chapter-wise/mathematics': '/neet-ug/2027', '/bitsat/free-mock-tests': '/neet-ug/free-mock-tests', '/jee-main/pyq/:paper': '/neet-ug/pyq',
  '/jee-main/pyq/:paper/:q': '/neet-ug/pyq'};
function Shell() {
  const loc = useLocation();
  const { user } = useAuth();
  const player = loc.pathname.startsWith("/attempts/");
  const glimpse = useGlimpse();
  const tabs = (!!user || glimpse) && !player;
  const [, setDays] = useState(0);   // Phase 55: the series date words from the one source (the owner's date editor); a new answer repaints
  useEffect(() => { api('/series/' + SERIES.slug + '/days').then(d => applySeriesWords(d?.words) && setDays(v => v + 1)).catch(() => {}); }, []);
  useEffect(() => {
    document.body.classList.toggle('has-tabs', tabs);
  }, [tabs]);
  useEffect(() => {
    if (!loc.hash) window.scrollTo(0, 0);
  }, [loc.pathname, loc.hash]);
  useEffect(() => { captureSource(); }, []);
  useEffect(() => { trackPage(loc.pathname); }, [loc.pathname]);
  useEffect(() => { if (user && user.role === 'student') prefetchNext(loc.pathname); }, [user, loc.pathname]);
  useEffect(() => { window.__nlAnalyticsRoute?.(); }, [loc.pathname]); // analytics: paused on question / answer screens (public/index.html)
  return (
    <>
      <a className="skip-link" href="#main" data-testid="skip-content">
        Skip to content
      </a>
      <RouteHead />
      {!player && <Header />}
      {user?.role === 'student' && <LiveBanner />}
      <main id="main" style={!player?{minHeight:'calc(100svh - 72px)'}:undefined}>
        <Suspense fallback={<div className="route-wait"><Loading /></div>}>
          <AppFirstGate>
          <Routes>
            <Route path="/" element={<Landing />} />
            <Route path={SERIES_PATH} element={<LiveSeries />} />
            <Route path={SERIES_PATH + '/analysis'} element={<Protected><SeriesAnalysis /></Protected>} />
            <Route path={SERIES_PATH + '/analysis/:attemptId'} element={<Protected><SeriesAnalysis /></Protected>} />
            {SERIES.slug !== OLD_SERIES_SLUG && <Route path={'/series/' + OLD_SERIES_SLUG + '/*'} element={<OldSeries />} />}
            {SERIES.slug !== OLD_SERIES_SLUG && <Route path={'/series/' + OLD_SERIES_SLUG} element={<OldSeries />} />}
            <Route path={'/series/' + SERIES.id} element={<OldSeries from={'/series/' + SERIES.id} />} />
            <Route path="/series/:seriesId" element={<SeriesPage />} />
            <Route path="/exams" element={<Exams />} />
            <Route path="/preview/s/:token" element={<SectionPreview />} />
            <Route path="/exams/:examSlug" element={<Protected><ExamHub /></Protected>} />
            {RETIRED_EXAMS.flatMap(slug=>[`/exams/${slug}`,`/exams/${slug}/:rest`,`/exams/${slug}/*`]).map(path=><Route key={path} path={path} element={<Navigate to={'/exams/'+HOME_EXAM} replace />} />)}
            {!RETIRED_EXAMS.includes('jee-main')&&<>
            <Route path="/exams/jee-main/pyq" element={<Protected><PyqCatalogue /></Protected>} />
            <Route path="/exams/jee-main/jan-2027" element={<Protected><AttemptPapers /></Protected>} />
            </>}
            <Route path="/exams/:examSlug/mocks" element={<Protected><ExamSection kind="mocks" /></Protected>} />
            <Route path="/exams/:examSlug/chapters" element={<Protected><ExamSection kind="chapters" /></Protected>} />
            <Route path="/exams/:examSlug/results" element={<Protected><ExamHistory /></Protected>} />
            <Route path="/exams/:examSlug/:sectionSlug" element={<Protected><ExamSection /></Protected>} />
            <Route path="/super-admin/uploads" element={<LegacyUploads />} />
            <Route path="/book-series" element={<Protected><BookSeries /></Protected>} />
            <Route path="/book-series/:id" element={<Protected><BookSeries /></Protected>} />
            <Route path="/super-admin/*" element={<Protected staff><AdminWorkspace /></Protected>} />
            <Route path="/profile" element={<Protected><Profile /></Protected>} />
            <Route path="/rank" element={WITCIRCLE ? <NeetRank /> : <Rank />} />
            {WITCIRCLE && <Route path="/rapid-fire" element={<Protected><NeetRapidFire /></Protected>} />}
            <Route path="/mission" element={<Protected><Mission /></Protected>} />
            <Route path="/misfire" element={<Protected><Misfire /></Protected>} />
            <Route path="/choice" element={<Protected><StudentChoice /></Protected>} />
            <Route path="/high-chance" element={<Protected><HighChance /></Protected>} />
            {SCORE_PATH !== "/score-200" && <Route path="/score-200/*" element={<OldScore />} />}
            <Route path={SCORE_PATH} element={<Protected>{PROFILE.score_ready ? <Score200Hub /> : <ComingSoon name={PROFILE.score_name} testId="score-coming-soon" body={`${PROFILE.score_name} ke papers (${PROFILE.paper} sawaal, ${PROFILE.score_max} mein se) NEET releases ke saath aayenge. Tab tak Mock Tests aur Chapter-wise se practice karo.`}/>}</Protected>} />
            <Route path={SCORE_PATH + "/:series"} element={<Protected>{PROFILE.score_ready ? <Score200Series /> : <ComingSoon name={PROFILE.score_name} testId="score-coming-soon" body={`${PROFILE.score_name} ke papers (${PROFILE.paper} sawaal, ${PROFILE.score_max} mein se) NEET releases ke saath aayenge. Tab tak Mock Tests aur Chapter-wise se practice karo.`}/>}</Protected>} />
            <Route path="/test-pass" element={<Protected><TestPass /></Protected>} />
            <Route path="/matched" element={<Matched />} />
            <Route path="/matched/:sid" element={<Matched />} />
            <Route path="/my-tests" element={<Navigate to="/profile" replace />} />
            <Route path="/saved-drafts" element={<Protected><SavedDrafts /></Protected>} />
            <Route path="/login" element={<Auth />} />
            <Route path="/signup" element={<Auth />} />
            <Route path="/forgot-pin" element={<Auth />} />
            <Route path="/owner-login" element={<Auth staff />} />
            <Route path="/rapid-fire/continue" element={<RapidFireContinue />} />
            <Route
              path="/home"
              element={
                <Protected>
                  <Home />
                </Protected>
              }
            />
            <Route path="/sets/:id" element={<SetDetail />} />
            <Route
              path="/attempts/:id"
              element={
                <Protected>
                  <PlayerRoute />
                </Protected>
              }
            />
            <Route
              path="/results/:id"
              element={
                <Protected>
                  <Results />
                </Protected>
              }
            />
            <Route
              path="/studio"
              element={
                <Protected staff>
                  <StudioHome />
                </Protected>
              }
            />
            <Route path="/competitions" element={<Protected><Competitions /></Protected>} />
            <Route path="/competitions/:id" element={<Protected><Competitions /></Protected>} />
            <Route path="/competitions/:id/compare/:key" element={<Protected><Compare /></Protected>} />
            <Route path="/studio/chapter-books/:id" element={<Protected staff><ChapterBookStudio /></Protected>} />
            <Route path="/studio/imports/:id" element={<Protected staff><StudioImport /></Protected>} />
            <Route
              path="/studio/:id"
              element={
                <Protected staff>
                  <StudioHome />
                </Protected>
              }
            />
            <Route path="/privacy" element={<Info />} />
            <Route path="/delete-account" element={<DeleteAccount />} />
            <Route path="/accessibility" element={<Info />} />
            <Route path="/contact" element={<Contact />} />
            {SEO_PATHS.map(p => <Route key={p} path={p} element={<SeoPage />} />)}
            {HOME_EXAM === 'neet-ug' && <Route path="/neet-ug/pyq/:year" element={<NeetPyqPage />} />}
            {HOME_EXAM === 'neet-ug' && <Route path="/neet-ug/pyq/:year/:q" element={<NeetPyqPage />} />}
            <Route path="/guides" element={<GuideIndex />} />
            <Route path="/guides/:slug" element={<GuideArticle />} />
            {Object.entries(OLD_SEO).map(([from, to]) => <Route key={from} path={from} element={<Navigate to={to} replace />} />)}
            {HOME_EXAM !== 'jee-main' && ['/jee-main/*', '/bitsat/*', '/comedk/*'].map(p => <Route key={p} path={p} element={<Navigate to="/neet-ug/free-mock-tests" replace />} />)}
            <Route path="*" element={<NotFound />} />
          </Routes>
          </AppFirstGate>
        </Suspense>
      </main>
      {!player && <Footer />}
      {tabs && <BottomTabs glimpse={glimpse} />}
      <AppleRapidCard />
      <Toaster position="top-center" visibleToasts={3} closeButton offset={{ top: 'var(--space-24)' }} mobileOffset={{ top: 'calc(var(--space-16) + var(--space-4))', left: 'var(--space-4)', right: 'var(--space-4)' }} />
    </>
  );
}
export default function App() {
  return (
    <Boundary>
      <BrowserRouter>
        <AuthProvider>
          <Shell />
        </AuthProvider>
      </BrowserRouter>
    </Boundary>
  );
}
