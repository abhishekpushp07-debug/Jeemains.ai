import React from 'react';
import {NavLink,Navigate,Route,Routes,useLocation,useSearchParams} from 'react-router-dom';
import {LayoutGrid,Archive,UsersRound,ShieldCheck,ListChecks,Target,SlidersHorizontal,Flame,ClipboardCheck,Crosshair,BookOpenCheck,Newspaper,Palette,Radio,Activity,Server,ClipboardList,BookOpen,KeyRound} from 'lucide-react';
import {useAuth} from '../../lib/auth';
import MasterHome from './master/MasterHome';
import MasterExam from './master/MasterExam';
import MasterType from './master/MasterType';
import WriteEditor from './master/WriteEditor';
import FixList from './master/FixList';
import FixMock from './master/FixMock';
import KeyPicker from './master/KeyPicker';
import ReportsPage from './master/ReportsPage';
import ChapterSplit from './master/ChapterSplit';
import AdminStudents from './AdminStudents';
import AdminTeam from './AdminTeam';
import AdminLibrary from './AdminLibrary';
import AdminChoice from './AdminChoice';
import AdminHighChance from './AdminHighChance';
import AdminSolution from './AdminSolution';
import AdminGuides from './AdminGuides';
import MatchedHome from './matched/MatchedHome';
import LevelAurTags from './levels/LevelAurTags';
import FinalCheck from './FinalCheck';
import Score200Admin from './score200/Score200Admin';
import {PROFILE} from '../../lib/examProfile';
import {ComingSoon} from '../../components/ComingSoon';
import AdminBrand from './AdminBrand';
import AdminWitcircle from './AdminWitcircle';
import LiveDay from './live/LiveDay';
import LiveRunbook from './live/LiveRunbook';
import AdminInfra from './AdminInfra';
import ContentCheck from './ContentCheck';
import Handbook from './Handbook';
import AdminAppConnection from './AdminAppConnection';
import SITE_FLAGS from '../../exam-site.json';
import {LIVE_DAY} from '../../lib/liveStatus';
import BookPublishing from '../BookPublishing';
import {StorageBadge} from '../../components/master/StorageBadge';
import {useNoIndex,usePageTitle} from '../../lib/pageMeta';
import '../../book-publishing.css';
import '../../owner-desk.css';

const LINKS=[['library','Library',Archive],['students','Students',UsersRound],['team','Team',ShieldCheck],['choice','Student Choice',ListChecks],['high-chance','High chance',Flame],['solution','Solution button',BookOpenCheck],['matched','Matched',Target],['score-200',PROFILE.score_name,Crosshair],['levels','Level aur Tags',SlidersHorizontal],['final-check','Final check',ClipboardCheck],['guides','Guides',Newspaper],['brand','Brand',Palette],...(PROFILE.witcircle_feed?[['witcircle','Witcircle feed',Radio]]:[]),...(LIVE_DAY?[['live-day','Live day',Activity]]:[]),...(SITE_FLAGS.infra_card?[['infra','Infra',Server]]:[]),...(SITE_FLAGS.content_check?[['content-check','Content check',ClipboardList],['handbook','Handbook',BookOpen]]:[]),...(SITE_FLAGS.app_keys?[['app-connection','App connection',KeyRound]]:[])];

function BookRepair(){
 const [params]=useSearchParams();
 usePageTitle('PDF ke pages');
 return params.get('book')?<BookPublishing/>:<Navigate to="/super-admin" replace/>;
}

function TopBar({owner}){
 const loc=useLocation();
 return <div className="master-topbar" data-testid="super-admin-topbar">
  <NavLink to="/super-admin" end className={()=>'master-home-link'+(['/super-admin','/super-admin/'].includes(loc.pathname)||loc.pathname.includes('/exam/')||loc.pathname.includes('/write/')?' is-active':'')} data-testid="admin-nav-master"><LayoutGrid size={17} aria-hidden="true"/><span>SUPER ADMIN</span><strong>Master</strong></NavLink>
  {owner?<nav className="master-links" aria-label="Super Admin">{LINKS.map(([to,label,Icon])=><NavLink key={to} to={'/super-admin/'+to} data-testid={'admin-nav-'+to}><Icon size={15} aria-hidden="true"/>{label}</NavLink>)}<StorageBadge/></nav>:<p className="master-scope" data-testid="reviewer-scope-note">Reviewer: fix karne wale mock aur students ki reports.</p>}
 </div>;
}

export default function AdminWorkspace(){
 const {user}=useAuth();const owner=user.role==='owner';
 useNoIndex();
 const gate=el=>owner?el:<Navigate to="/super-admin" replace/>;
 return <div className="container page master-shell" data-testid="super-admin-page">
  <TopBar owner={owner}/>
  <section className="admin-main">
   <Routes>
    <Route index element={<MasterHome/>}/>
    <Route path="exam/:slug" element={gate(<MasterExam/>)}/>
    <Route path="exam/:slug/:sid" element={gate(<MasterType/>)}/>
    <Route path="write/:id" element={<WriteEditor/>}/>
    <Route path="fix" element={<FixList/>}/>
    <Route path="fix/:bookId/:mockId" element={<FixMock/>}/>
    <Route path="key/:setId" element={<KeyPicker/>}/>
    <Route path="reports" element={<ReportsPage/>}/>
    <Route path="chapters/:id" element={gate(<ChapterSplit/>)}/>
    <Route path="upload" element={gate(<BookRepair/>)}/>
    <Route path="library" element={gate(<AdminLibrary/>)}/>
    <Route path="students" element={gate(<AdminStudents/>)}/>
    <Route path="team" element={gate(<AdminTeam/>)}/>
    <Route path="choice" element={gate(<AdminChoice/>)}/>
    <Route path="high-chance" element={gate(<AdminHighChance/>)}/>
    <Route path="solution" element={gate(<AdminSolution/>)}/>
    <Route path="guides" element={gate(<AdminGuides/>)}/>
    <Route path="matched" element={gate(<MatchedHome/>)}/>
    <Route path="levels" element={gate(PROFILE.levels_ready?<LevelAurTags/>:<ComingSoon name="Level aur Tags" testId="levels-coming-soon" back="/super-admin" body={`${PROFILE.key} ke chapters aur levels NEET syllabus ke saath aayenge.`}/>)}/>
    <Route path="final-check" element={gate(<FinalCheck/>)}/>
    <Route path="score-200" element={gate(PROFILE.score_admin_ready?<Score200Admin/>:<ComingSoon name={PROFILE.score_name} testId="score-admin-coming-soon" back="/super-admin" body={`${PROFILE.score_name} ki NEET releases (${PROFILE.paper} sawaal, ${PROFILE.per_subject} har subject) aate hi yahan dikhengi.`}/>)}/>
    <Route path="brand" element={gate(<AdminBrand/>)}/>
    {PROFILE.witcircle_feed&&<Route path="witcircle" element={gate(<AdminWitcircle/>)}/>}
    {LIVE_DAY&&<Route path="live-day" element={gate(<LiveDay/>)}/>}
    {LIVE_DAY&&<Route path="live-day/runbook" element={gate(<LiveRunbook/>)}/>}
    {SITE_FLAGS.content_check&&<Route path="content-check" element={gate(<ContentCheck/>)}/>}
    {SITE_FLAGS.content_check&&<Route path="handbook" element={gate(<Handbook/>)}/>}
    {SITE_FLAGS.app_keys&&<Route path="app-connection" element={gate(<AdminAppConnection/>)}/>}
    {SITE_FLAGS.infra_card&&<Route path="infra" element={gate(<AdminInfra/>)}/>}
    <Route path="*" element={<Navigate to="/super-admin" replace/>}/>
   </Routes>
  </section>
 </div>;
}
