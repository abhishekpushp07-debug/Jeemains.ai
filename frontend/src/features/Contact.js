// Contact page (owner, 6 Dec): the owner, the company and email (no phone number: owner, 6 Dec). Text from src/seo/pages.json, the same
// text the build writes into this page's HTML for search engines.
import React,{useState} from 'react';
import {useLocation} from 'react-router-dom';
import {Building2,Check,Copy,Mail} from 'lucide-react';
import {toast} from 'sonner';
import {Button} from '../components/ui/button';
import {Crumbs} from '../components/Crumbs';
import {Loading} from '../components/Shared';
import {cleanPath,useSeoData} from '../seo/Head';
import './contact.css';

function Way({icon:Icon,label,value,href,testId}){
 const [done,setDone]=useState(false);
 const [name,at]=value.split('@');  // an email may wrap only before its @, never inside a word
 async function copy(){
  try{await navigator.clipboard.writeText(value);setDone(true);toast.success(label+' copied');setTimeout(()=>setDone(false),1800);}
  catch{toast.error('Copy did not work. Press and hold the text to copy it.');}
 }
 return <div className="ct-way" data-testid={testId}>
  <a className="ct-way-link" href={href} data-testid={testId+'-link'}><span className="ct-way-icon" aria-hidden="true"><Icon size={20}/></span><span><small>{label}</small><b>{at===undefined?value:<>{name}<wbr/>@{at}</>}</b></span></a>
  <Button type="button" variant="ghost" size="icon" className="ct-copy" aria-label={'Copy '+label.toLowerCase()} data-testid={testId+'-copy'} onClick={copy}>{done?<Check size={17}/>:<Copy size={17}/>}</Button>
 </div>;
}

export default function Contact(){
 const S=useSeoData();const path=cleanPath(useLocation().pathname);
 const p=S&&S.pages.find(x=>x.path===path);
 if(!S)return <Loading text="Loading…"/>;
 if(!p)return null;
 const c=p.contact,initials=c.person.split(' ').map(w=>w[0]).join('').slice(0,2);
 return <div className="container page seo-page ct-page" data-testid="contact-page">
  <Crumbs crumbs={p.crumbs}/>
  <header className="seo-hero"><span className="eyebrow" data-testid="contact-kicker">{p.kicker}</span><h1 data-testid="contact-h1">{p.h1}</h1>{p.intro.map(t=><p key={t}>{t}</p>)}</header>
  <section className="ct-card card" aria-labelledby="contact-owner-name" data-testid="contact-card">
   <div className="ct-who"><span className="ct-mark" aria-hidden="true">{initials}</span>
    <div><h2 id="contact-owner-name" data-testid="contact-owner-name">{c.person}</h2><p data-testid="contact-owner-role">{c.role}</p></div></div>
   <p className="ct-company" data-testid="contact-company"><Building2 size={17} aria-hidden="true"/>{c.company}</p>
   <div className="ct-ways">
    <Way icon={Mail} label="Email" value={c.email} href={'mailto:'+c.email} testId="contact-email"/>
   </div>
  </section>
 </div>;
}
