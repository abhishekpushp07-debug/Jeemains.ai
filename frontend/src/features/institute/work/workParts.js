import React from 'react';
import {BookOpen,ClipboardList,FileCheck2,Timer} from 'lucide-react';

export const KIND={notes:{label:'Notes',Icon:BookOpen},worksheet:{label:'Worksheet',Icon:FileCheck2},dpp:{label:'DPP',Icon:ClipboardList},test:{label:'Timed test',Icon:Timer}};
export const PAPER=k=>k==='dpp'||k==='test';
export const FAR=4102444800;
export const istAt=t=>t?new Date(t*1000).toLocaleString('en-IN',{day:'numeric',month:'short',hour:'numeric',minute:'2-digit',hour12:true,timeZone:'Asia/Kolkata'}):'';
// 'YYYY-MM-DDTHH:mm' for a datetime-local box, read and written as IST.
export const toInput=t=>new Date((t+19800)*1000).toISOString().slice(0,16);
export const fromInput=v=>v?Math.round(new Date(v+':00+05:30').getTime()/1000):null;
export const SOLUTIONS={dpp:[['after_submit','As soon as each student submits'],['after_due','After the due time'],['by_hand','When I show them']],
 test:[['after_close','After the test closes'],['at_time','At a time I pick'],['by_hand','When I show them']]};
export const STATUS={not_started:'Not started',in_progress:'Taking it',submitted:'Submitted',grading:'Checking',done:'Done',not_done:'Not done'};

export function whenText(r){
 if(r.kind==='dpp')return 'Due '+istAt(r.due_at)+(r.minutes?` · ${r.minutes} min`:'');
 if(r.kind==='test')return `Starts ${istAt(r.start_at)} · ${r.minutes} min`;
 return r.file?.name||'';
}
export function opensText(r){
 if(r.opens_at>=FAR)return 'Answers, solutions and ranks open when your teacher shows them.';
 if(!r.opens_at)return 'Answers open as soon as you submit.';
 return 'Answers, solutions and ranks open '+istAt(r.opens_at)+'.';
}
export function KindTag({kind}){
 const k=KIND[kind];
 return <span className="wk-kind" data-kind={kind}><k.Icon size={13} aria-hidden="true"/>{k.label}</span>;
}
