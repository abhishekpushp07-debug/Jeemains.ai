// Score 200: the app's look (art, the notched "Why" box, stat tiles and mock rows), shared by the hub and both series pages.
import React,{useEffect,useState} from 'react';
import {Link} from 'react-router-dom';
import {ChevronRight,Lock} from 'lucide-react';
import {token} from '../../lib/colours';
import {PROFILE} from '../../lib/examProfile';

const JEE_LOOK={
 bloodline:{name:'Bloodline',tag:'Push to 160',target:'160+',correct:'40+',why:'Lock in the scoring questions.',
  text:'For students who want the questions that score: easier-to-crack question types and the concepts the exam repeats again and again. Every mock is precisely designed to get you at least 40 correct.'},
 wingfire:{name:'WingFire',tag:'Fly to 200',target:'200+',correct:'50+',why:'Only the questions that matter.',
  text:'High-frequency questions, picked with precision for a 200+ score. Every mock is precisely designed to get you at least 50 correct.'},
};
const NEET_LOOK={
 bloodline:{name:'Bloodline',tag:'Push to 520',target:'520+',correct:'130+',why:'Lock in the scoring questions.',
  text:'For students who want the questions that score: easier-to-crack question types and the concepts NEET repeats again and again. Every mock is precisely designed to get you at least 130 correct.'},
 wingfire:{name:'WingFire',tag:'Fly to 650',target:'650+',correct:'163+',why:'Only the questions that matter.',
  text:'High-frequency questions, picked with precision for a 650+ score. Every mock is precisely designed to get you at least 163 correct.'},
};
export const LOOK=PROFILE.key==='JEE Main'?JEE_LOOK:NEET_LOOK;
export const PAPER_LINE=`${PROFILE.paper} Qs · 3 hrs`;

const BloodArt=()=><svg className="s2-art" viewBox="0 0 390 290" preserveAspectRatio="xMaxYMid slice" aria-hidden="true">
 <defs><linearGradient id="s2b1" x1="0" x2="1"><stop offset="0" stopColor="#fff" stopOpacity="0"/><stop offset="1" stopColor="#fff" stopOpacity=".45"/></linearGradient></defs>
 <path d="M228 0 L390 250" stroke="#fff" strokeOpacity=".18" strokeWidth="26"/><path d="M390 10 L250 290" stroke="#fff" strokeOpacity=".12" strokeWidth="18"/>
 <path d="M40 290 C140 230 250 170 390 120" stroke="url(#s2b1)" strokeWidth="46" fill="none" strokeOpacity=".5"/>
 <path d="M90 290 C190 245 280 200 390 175" stroke="url(#s2b1)" strokeWidth="22" fill="none" strokeOpacity=".7"/>
 <polyline points="120,236 232,236 244,204 257,262 270,188 283,236 390,236" fill="none" stroke={token('--blue-on-dark')} strokeWidth="2.2"/>
</svg>;

// WingFire, as the app draws it: a fan of slim gold blades opening up-left from one point low on the right, and a wide cream
// swoosh rising from the left with a thin one below it. Two plain paths (even / odd blades), no .map inside the svg.
const BLADES=[96,106,116,126,136,146,156,166,175].map((t,i)=>{const r=t*Math.PI/180,L=228-i*11,w=15+(i%2)*4,px=352,py=284;
 const tx=px+L*Math.cos(r),ty=py-L*Math.sin(r),mx=(px+tx)/2,my=(py+ty)/2,nx=Math.sin(r)*w,ny=Math.cos(r)*w;
 return `M${px} ${py}Q${(mx+nx).toFixed(1)} ${(my+ny).toFixed(1)} ${tx.toFixed(1)} ${ty.toFixed(1)}Q${(mx-nx).toFixed(1)} ${(my-ny).toFixed(1)} ${px} ${py}Z`;});
const BLADES_A=BLADES.filter((_,i)=>i%2===0).join(''),BLADES_B=BLADES.filter((_,i)=>i%2===1).join('');
const FireArt=()=><svg className="s2-art" viewBox="0 0 390 290" preserveAspectRatio="xMaxYMid slice" aria-hidden="true">
 <defs><linearGradient id="s2f2" x1="0" x2="1"><stop offset="0" stopColor="#ffe2a8" stopOpacity="0"/><stop offset=".55" stopColor="#f4c27a" stopOpacity=".45"/><stop offset="1" stopColor="#ffe9bf" stopOpacity=".9"/></linearGradient></defs>
 <path d={BLADES_A} fill="#f6c46a" fillOpacity=".2" stroke="#ffe3a6" strokeOpacity=".14" strokeWidth=".6"/>
 <path d={BLADES_B} fill="#f6c46a" fillOpacity=".3" stroke="#ffe3a6" strokeOpacity=".14" strokeWidth=".6"/>
 <path d="M70 290C170 262 268 222 390 118L390 150C276 246 180 280 104 290Z" fill="url(#s2f2)"/>
 <path d="M150 290C238 274 318 252 390 226" stroke="#ffd08a" strokeOpacity=".38" strokeWidth="5" fill="none"/>
</svg>;

export const Art=({series})=>series==='wingfire'?<FireArt/>:<BloodArt/>;

// BITSAT (Beyond JEE): a glowing planet in two orbits, an arrow with a warm trail, a wave below; the app's card.
export const BitsatArt=()=><svg className="s2-art" viewBox="0 0 390 230" preserveAspectRatio="xMaxYMid slice" aria-hidden="true">
 <defs>
  <radialGradient id="s2p1" cx=".4" cy=".35" r=".7"><stop offset="0" stopColor="#ecfeff"/><stop offset=".35" stopColor="#67e8f9"/><stop offset="1" stopColor="#0e7490"/></radialGradient>
  <radialGradient id="s2p2" r=".5"><stop offset="0" stopColor="#67e8f9" stopOpacity=".55"/><stop offset="1" stopColor="#67e8f9" stopOpacity="0"/></radialGradient>
  <linearGradient id="s2p3" x1="0" x2="1"><stop offset="0" stopColor="#f97316" stopOpacity="0"/><stop offset="1" stopColor="#fdba74" stopOpacity=".9"/></linearGradient>
  <linearGradient id="s2p4" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#38bdf8" stopOpacity=".35"/><stop offset="1" stopColor="#0369a1" stopOpacity=".05"/></linearGradient>
 </defs>
 <path d="M120 230 C210 196 300 176 390 150 L390 230 Z" fill="url(#s2p4)"/>
 <circle cx="300" cy="86" r="62" fill="url(#s2p2)"/>
 <circle cx="300" cy="86" r="30" fill="url(#s2p1)"/>
 <ellipse cx="300" cy="86" rx="62" ry="20" transform="rotate(-24 300 86)" fill="none" stroke="#e0f7ff" strokeOpacity=".7" strokeWidth="1.6"/>
 <ellipse cx="300" cy="86" rx="56" ry="22" transform="rotate(38 300 86)" fill="none" stroke="#e0f7ff" strokeOpacity=".55" strokeWidth="1.4"/>
 <path d="M244 210 L262 176" stroke="url(#s2p3)" strokeWidth="6" strokeLinecap="round"/>
 <path d="M262 176 L284 108" stroke="#f0fdff" strokeWidth="2.4" strokeLinecap="round"/>
 <path d="M286 101 l-10 12 l12 2 Z" fill="#7cf2ff"/>
 <path d="M338 42 l6 -8 l-2 7 l6 -2 l-7 9" fill="none" stroke="#bff6ff" strokeWidth="1.3"/>
 <circle cx="350" cy="124" r="2.2" fill="#bff6ff"/><circle cx="318" cy="150" r="1.6" fill="#bff6ff" fillOpacity=".7"/>
</svg>;

export const WhyBox=({look,testId})=><div className="s2-shape" data-testid={testId}><div>
 <p className="s2-kick">— Why {look.name}</p><h2>{look.why}</h2><p>{look.text}</p>
</div></div>;

export const Stats=({done,best,look,total})=><div className="s2-stats" data-testid="s2-stats">
 <div><strong data-testid="s2-stat-done">{done}/{PROFILE.paper>100?(total||0):24}</strong><span>Done</span></div>
 <div><strong data-testid="s2-stat-best">{best==null?'—':`${best}/${PROFILE.score_max}`}</strong><span>Best</span></div>
 <div><strong>{look.target}</strong><span>Target</span></div>
</div>;

function useLeft(deadline,offset){
 const [now,setNow]=useState(()=>Date.now()/1000+offset);
 useEffect(()=>{const t=setInterval(()=>setNow(Date.now()/1000+offset),1000);return()=>clearInterval(t);},[offset]);
 const s=Math.max(0,Math.floor(deadline-now));
 return `${Math.floor(s/3600)}:${String(Math.floor(s/60)%60).padStart(2,'0')}:${String(s%60).padStart(2,'0')}`;
}

const Left=({deadline,offset})=><span className="s2-left">{useLeft(deadline,offset)} LEFT</span>;

// What a row offers: Resume (time still running), Result (done) or Start.
export function rowState(m,now){
 const a=m.mine;
 if(a&&a.status==='active'&&a.deadline>now)return 'resume';
 if(a&&(a.status==='completed'||a.status==='active'))return 'result';
 return 'start';
}

export function MockAction({m,st,offset,back,testId}){
 const a=m.mine;
 if(st==='resume')return <><Link className="s2-btn ghost" to={'/attempts/'+a.attempt_id} data-testid={testId+'-resume'}>Resume</Link><Left deadline={a.deadline} offset={offset}/></>;
 if(st==='result')return <Link to={'/results/'+a.attempt_id} data-testid={testId+'-result'}>
  {a.best!=null&&<span className="s2-score">{a.best}<em>/{PROFILE.score_max}</em></span>}<span className="s2-res">RESULT<ChevronRight size={13}/></span></Link>;
 return <Link className="s2-btn" to={'/sets/'+m.paper_id} state={{returnTo:back}} data-testid={testId+'-start'}>Start</Link>;
}

export function MockRow({m,label,sub,next,offset,now,back,testId,tile}){
 const st=m.open?rowState(m,now):null;
 return <div className={'s2-row'+(next?' is-next':'')+(m.open?'':' is-locked')} data-testid={testId}>
  <span className="s2-num">{tile}</span>
  <div className="s2-row-main">{next&&<small>NEXT UP</small>}<b>{label}</b><span>{sub}</span></div>
  <div className="s2-act">{m.open?<MockAction m={m} st={st} offset={offset} back={back} testId={testId}/>:<span className="s2-soon"><Lock size={13}/>Coming soon</span>}</div>
 </div>;
}
