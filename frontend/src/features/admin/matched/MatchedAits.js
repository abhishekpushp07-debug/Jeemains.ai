// Matched's first page: where the AITS mocks stand on the website (how many are there, how many cards joined, is the Jod fresh) and "Dobara jodo".
import {nl} from '../../../lib/examProfile';
import React,{useState} from 'react';
import {Link2,Loader2} from 'lucide-react';
import {toast} from 'sonner';
import {post} from '../../../lib/api';
import {HAS_SHIFTS,PROFILE,SERIES_SECTION} from '../../../lib/examProfile';

const when=t=>new Date(t*1000).toLocaleString('en-IN',{day:'numeric',month:'short',hour:'numeric',minute:'2-digit'});

export default function MatchedAits({a,cards,refresh}){
 const [busy,setBusy]=useState(false);
 const jod=a.jod.running?'ban raha hai':!a.jod.made?'abhi bana nahi':a.jod.fresh?'taaza':'purana';
 async function join(){
  setBusy(true);
  try{const r=await post('/admin/matched/join');toast.success(`${r.attached} card jude · ${r.review} lock par ruke · ${r.held||0} par sawaal badla (card ruke) · ${r.waiting} paper ke intezaar mein`);refresh();}
  catch(e){toast.error(e.message);}finally{setBusy(false);}
 }
 return <div className="mt-aits" data-testid="matched-aits-line">
  <p><b>{SERIES_SECTION}:</b> <span data-testid="matched-aits-mocks">{a.mocks_site} / {a.mocks_total}</span> mock website par · <span data-testid="matched-aits-attached">{cards.attached||0}</span> card jude · {cards.review||0} lock par ruke · <span data-testid="matched-aits-held">{cards.held||0}</span> par sawaal badla (card ruke) · Jod <b data-testid="matched-aits-jod">{jod}</b>
   {a.joined_at?<small className="ch-muted"> · cards aakhri baar {when(a.joined_at)} ko mile</small>:null}
   {!a.jod.fresh&&!a.jod.running&&a.sources>0&&<small className="ch-muted" data-testid="matched-aits-stale"> · upload badle hain: {HAS_SHIFTS?nl('Master › JEE Main › All India Test Series'):`Master › ${PROFILE.key} › All India series`} mein "Jod banao" dabaiye; cards uske baad apne aap mil jaate hain</small>}</p>
  <button type="button" className="ch-btn ghost" disabled={busy} onClick={join} data-testid="matched-aits-join">{busy?<Loader2 size={15} className="spin"/>:<Link2 size={15}/>}Dobara jodo</button>
 </div>;
}
