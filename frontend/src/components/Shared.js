import React, { lazy, Suspense, useEffect, useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import {
  ArrowUpRight,
  ArrowRight,
  UserRound,
  Loader2,
  BookOpen,
  CheckCircle2,
  AlertCircle,
} from "lucide-react";
import { useAuth } from "../lib/auth";
import { useTheme } from '../lib/theme';
import { ThemeToggle } from './ThemeToggle';
import { RapidFireMark } from './BottomTabs';
import { HEADER_MID, HEADER_ORB, warmArena } from '../lib/rapidFire';
import '../rapidfire.css';
import { useGlimpse } from '../lib/appFirst';
import { leaving, stay } from '../lib/signOutHome';
import { PlayBadge } from './PlayBadge';
import { useWitcircle } from '../lib/witcircle';
import HUBS from '../seo/hubs.json';
import { toast } from "sonner";
import { Button } from './ui/button';
import { Input } from './ui/input';
import { Skeleton } from './ui/skeleton';
import BRAND from '../brand.json';
const AccountMenu = lazy(() => import('./AccountMenu'));
// The same button stands in while the menu's code arrives; a tap meanwhile opens the menu as soon as it is there.
function AccountSlot({role,onSignOut}){
  const [want,setWant]=useState(false);
  const stub=<Button type="button" variant="outline" className="account-trigger" aria-label="Open account menu" aria-haspopup="menu" aria-expanded="false" data-state="closed" data-testid="app-header-profile-menu" onClick={()=>setWant(true)}><UserRound size={20}/></Button>;
  return <Suspense fallback={stub}><AccountMenu role={role} onSignOut={onSignOut} defaultOpen={want}/></Suspense>;
}
export const Logo = ({testId='brand-home',onDark=false,lazy=false}) => {
  const {user}=useAuth();const theme=useTheme();
  return <Link to={user?'/home':'/'} className="logo simple-brand official-brand" aria-label={BRAND.name+' home'} data-testid={testId}><img className="official-logo" src={onDark||theme==='dark'?BRAND.logoDark:BRAND.logoLight} alt={BRAND.name} width={BRAND.logoWidth} height={BRAND.logoHeight} decoding="async" loading={lazy?'lazy':undefined} data-testid={testId+'-image'}/></Link>;
};
const NAV=[
  ['/home','Home','header-nav-home',p=>p==='/home'||/^\/(exams|series|sets|competitions)/.test(p)],
  ['/rank','Rank','header-nav-rank',p=>p.startsWith('/rank')],
  ['/profile','My Tests','header-my-tests',p=>/^\/(profile|results|saved-drafts)/.test(p)],
  ['/mission','Mission','header-nav-mission',p=>p.startsWith('/mission')],
];
const HeaderNav=()=>{
  const {pathname}=useLocation();
  const wc=useWitcircle();
  return <nav className="header-nav" aria-label="Main" data-testid="header-nav">{NAV.filter(([to])=>to!=='/rank'||wc?.rank).map(([to,label,id,match])=><Link key={to} to={to} className={match(pathname)?'is-active':''} aria-current={match(pathname)?'page':undefined} data-testid={id}>{label}</Link>)}{HEADER_ORB?<RapidFireMark className="header-rapid header-rapid-orb" testId="header-rapid-fire" label="Quiz" orb orbId="header-quiz-orb"/>:<RapidFireMark className={'header-rapid'+(HEADER_MID?' header-rapid-mid':'')} testId="header-rapid-fire"/>}</nav>;
};
export function Header() {
  const {user,logout}=useAuth();const nav=useNavigate();const loc=useLocation();const glimpse=useGlimpse();
  useEffect(()=>{warmArena(!!user);},[user]);
  useEffect(()=>{if(user||loc.pathname==='/')stay();},[user,loc.pathname]);
  async function signOut(){leaving(loc.pathname+loc.search);try{if(await logout())nav('/');else stay();}catch(e){stay();toast.error(e.message)}}
  return <header className="site-header simple-header" data-testid="simple-header"><div className="container header-inner"><Logo testId={user?'app-header-logo':'public-header-logo'}/>{(user||glimpse)&&<HeaderNav/>}{!user&&!glimpse&&<nav className="header-hubs" aria-label="Free practice" data-testid="header-hubs">{HUBS.hubs.slice(0,3).concat([['Chapter-wise',HUBS.hubs[3][1]]]).map(([n,to])=><Link key={to} to={to} data-testid={'header-hub-'+to.replace(/[^a-z0-9]+/g,'-').replace(/^-/,'')}>{n.replace(/^Free .* mock tests$/,'Free mocks').replace(/^NEET UG PYQ$/,'PYQ')}</Link>)}</nav>}<div className="header-actions simple-header-actions">{!user&&!glimpse&&<span className="header-free-label" data-testid="header-free-label">100% free</span>}<ThemeToggle/>{user?<AccountSlot role={user.role} onSignOut={signOut}/>:glimpse?<Button asChild variant="outline" className="account-trigger"><Link to="/login" aria-label="Sign in" data-testid="glimpse-header-profile"><UserRound size={20}/></Link></Button>:<><Button asChild variant="ghost" className="public-login-link"><Link to="/login" data-testid="public-header-login-link">Log in</Link></Button><Button asChild className="btn btn-primary"><Link to="/login" data-testid="public-header-start-free-button">Start free<ArrowUpRight size={16}/></Link></Button></>}</div></div></header>;
}
export const Footer = () => {
 const {user}=useAuth();
 return <footer className={'simple-footer '+(!user?'simple-footer-public':'')} data-testid="site-footer"><div className="container">{!user&&<div className="simple-footer-top"><Logo testId="footer-brand-home" lazy/><p data-testid="footer-free-description">Big ambitions. Zero fees.<br/>100% free for all students.</p><Button asChild variant="ghost"><Link to="/owner-login" data-testid="footer-studio">Content Studio<ArrowUpRight size={15}/></Link></Button></div>}{!user&&<nav aria-label="Free practice" data-testid="footer-hubs"><ul className="footer-hubs">{HUBS.hubs.map(([n,to])=><li key={to}><Link to={to} data-testid={'footer-hub-'+to.replace(/[^a-z0-9]+/g,'-').replace(/^-/,'')}>{n}</Link></li>)}</ul><PlayBadge testId="footer-play-badge"/></nav>}<div className="simple-footer-bottom"><span data-testid="footer-copyright">© {new Date().getFullYear()} {BRAND.name}</span><nav aria-label="Legal information"><Link to="/guides" data-testid="footer-guides">NEET Guides</Link><Link to="/contact" data-testid="footer-contact">Contact us</Link><Link to="/privacy" data-testid="footer-privacy">Privacy</Link><Link to="/accessibility" data-testid="footer-accessibility">Accessibility</Link></nav></div>{!user&&<p className="simple-footer-disclosure" data-testid="footer-independent-notice">Independent practice. Not affiliated with NTA or the National Medical Commission. Preparation targets are not prediction guarantees.</p>}</div></footer>;
};
export const Loading = ({ text = "Loading your workspace…" }) => (
  <div className="loading" role="status" data-testid="workspace-loading">
    <Loader2 className="spin" aria-hidden="true" />
    <span>{text}</span>
    <Skeleton className="loading-skeleton" />
  </div>
);
export const ErrorBox = ({ error, retry, home }) =>
  error ? (
    <div className="error-box" role="alert" data-testid="request-error">
      <AlertCircle size={19} />
      <div>
        {typeof error === "string" ? error : error.message}
        {retry && (
          <Button
            data-testid="retry-error"
            className="text-button"
            onClick={retry}
          >
            Try again <ArrowRight size={15} />
          </Button>
        )}
        {(error?.status === 404 || home) && (
          <Link className="text-button" to="/home" data-testid="error-home">
            Home par jao <ArrowRight size={15} />
          </Link>
        )}
      </div>
    </div>
  ) : null;
export const Empty = ({ title, children, action }) => (
  <div className="empty-state">
    <span className="empty-icon">
      <BookOpen size={30} />
    </span>
    <h3>{title}</h3>
    <p>{children}</p>
    {action}
  </div>
);
export const Badge = ({ children, tone = "", className = "", ...rest }) => (
  <span className={["badge", tone, className].filter(Boolean).join(" ")} {...rest}>{children}</span>
);
export const PageTitle = ({ eyebrow, title, description, action }) => (
  <div className="page-title">
    <div>
      {eyebrow && <span className="eyebrow">{eyebrow}</span>}
      <h1>{title}</h1>
      {description && <p>{description}</p>}
    </div>
    {action}
  </div>
);
export function Field({ label, id, children, hint, ...props }) {
  return (
    <label className="field" htmlFor={id}>
      <span>{label}</span>
      {children || <Input id={id} data-testid={id} {...props} />}{" "}
      {hint && <small>{hint}</small>}
    </label>
  );
}
export const CheckLine = ({ children }) => (
  <span className="check-line">
    <CheckCircle2 size={16} />
    {children}
  </span>
);
