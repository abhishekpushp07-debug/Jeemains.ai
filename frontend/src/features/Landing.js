import React,{lazy,Suspense,useState} from 'react';
import {Link} from 'react-router-dom';
import {ArrowUpRight,ArrowRight,Check,GraduationCap,BookOpen,ClipboardList,ChartNoAxesCombined,Download,Target} from 'lucide-react';
import {useAuth} from '../lib/auth';
import {Button} from '../components/ui/button';
import {Card} from '../components/ui/card';
import {useSeriesSchedule} from '../components/LiveSeriesBanner';
import {SeriesFeatureCard,PracticeGrid} from '../components/home/HomeParts';
import {FaqStub} from '../components/home/FaqStub';
import {PlayBadge} from '../components/PlayBadge';
import {RapidFireCard} from '../components/home/RapidFireCard';
import {SignInNudge} from '../components/home/SignInNudge';
const LandingFaq=lazy(()=>import('../components/home/LandingFaq'));  // the accordion arrives after the first paint (speed plan)

const faqs=[
 ['Is it really 100% free?','Yes. Student access to published practice tests, results and saved solutions is free. No subscription or payment details are required.'],
 ['Do you predict my real-exam rank?','Only an approved, compatible historical dataset can support a range. If evidence is unavailable, we say so. Platform rank, admission cutoffs and national rank are different measures.'],
 ['Are worked solutions available?','Where the owner has explicitly generated and saved an automatic explanation, it is labelled Auto-generated. Owner-provided solutions are kept separately. Student activity never starts automatic generation.'],
 ['How do I get started?','Create an account with your mobile number and a 4-digit PIN, then open NEET UG. Open PYQ papers, Mock Tests, Chapter-wise Tests or Results. Only published content appears.'],
 ['How is my practice saved?','Sign in with your mobile number and PIN to reopen saved practice. You can change your PIN from your signed-in Profile without OTP. Pending answers stay on your device during a disconnect; only server-acknowledged answers before the deadline count.'],
];

// Phase 31: NEET default words with the official tagline; the owner's final landing words are PENDING (PENDING_OWNER.md).
export default function Landing(){
 const {user}=useAuth();const entry=user?'/home':'/login';const series=useSeriesSchedule();
 const [faqOpen,setFaqOpen]=useState('');   // a row tapped before the accordion arrives opens as soon as it is there
 return <div className="free-landing polished-home" data-testid="free-landing-page">
  <div className="container flagship-home"><SeriesFeatureCard series={series}/></div>
  <section className="container direct-home-hero" data-testid="poster-free"><span className="free-label" data-testid="landing-free-label"><GraduationCap size={17}/>100% FREE FOR ALL STUDENTS</span><h1 data-testid="landing-hero-heading">Crack NEET with Live Power.<br/><span>Free NEET UG mock tests.</span></h1><p data-testid="landing-hero-description">Go straight to your practice. Full mocks, chapter tests and clear results—one colourful, focused space.</p><PracticeGrid/><RapidFireCard testId="landing-rapid-fire-card"/><div className="landing-play" data-testid="landing-play"><PlayBadge testId="landing-play-badge"/></div></section>
  <section className="free-feature-ribbon" aria-label="Practice features"><div className="container">{[[ClipboardList,'Full mock tests'],[BookOpen,'Chapter-wise practice'],[ChartNoAxesCombined,'Results & answer review'],[Target,'Personal progress']].map(([Icon,label],i)=><span key={label} data-testid={'landing-feature-'+i}><Icon size={19}/>{label}</span>)}</div></section>
  <section className="container free-process-section" id="how-it-works" data-testid="poster-how-it-works"><header className="free-section-heading"><div><span className="eyebrow">LESS NAVIGATION. MORE LEARNING.</span><h2 data-testid="landing-process-title">Pick. Practise. Understand.</h2></div></header><div className="free-process-grid">{[['01','Open NEET UG','Physics, Chemistry, Botany and Zoology. Your own focused space.'],['02','Find your practice','Live full mocks or subject-wise chapter tests. Check the rules and begin.'],['03','Learn from your attempt','Submit, see your marks and review every question with the available answers and solutions.']].map(([n,title,description])=><article key={n} data-testid={'landing-process-'+n}><span>{n}</span><h3>{title}</h3><p>{description}</p></article>)}</div></section>
  <section className="container free-faq-section"><div><span className="eyebrow">STRAIGHT ANSWERS</span><h2 data-testid="landing-faq-title">Before you begin.</h2></div><Suspense fallback={<FaqStub faqs={faqs} onPick={setFaqOpen}/>}><LandingFaq faqs={faqs} defaultValue={faqOpen}/></Suspense></section>
  <section className="container free-final-section"><Card className="free-final-card"><div><span className="free-label" data-testid="landing-final-free">100% FREE. FOR ALL STUDENTS.</span><h2 data-testid="landing-final-title">Your effort is the only investment.</h2></div><Button asChild className="btn btn-primary btn-large"><Link to={entry} data-testid="landing-final-cta">Let's get started<ArrowUpRight size={19}/></Link></Button></Card></section>
  <SignInNudge/>
 </div>;
}
