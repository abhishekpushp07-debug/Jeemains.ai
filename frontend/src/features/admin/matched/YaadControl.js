// Matched › Yaad › Database ki padhai: the owner's "Padhai" switch (always here; Off = nothing is read, nothing starts by itself) and
// one toggle per type (read / not read) with its cards still to read and their price.
import React,{useState} from 'react';
import {Switch} from '../../../components/ui/switch';

const money=x=>'$'+Number(x||0).toFixed(2);
const slug=s=>s.toLowerCase().replace(/\s+/g,'-');

function Master({c,set}){
 const [sure,setSure]=useState(false);
 const flip=v=>{if(v){setSure(true);return;}set({on:false});};
 return <div className="ya-master" data-testid="padhai-master">
  <div className="ya-master-text"><span className="ya-master-title"><b>Padhai</b><span className={'ya-pill '+(c.on?'is-on':'is-off')} data-testid="padhai-master-state">{c.on?'Chalu':'Band'}</span></span>
   <small className="ch-muted">{c.on?'Chuni hui types apne aap padhi ja rahi hain (machine ki jaanch ke saath).':'Band: koi card nahi padha jayega, apne aap kuch shuru nahi hoga.'}</small></div>
  {sure?<span className="mt-row" data-testid="padhai-master-confirm">~{money(c.cost)} tak ({c.left} card) lag sakta hai.
   <button type="button" className="ch-btn" onClick={()=>{setSure(false);set({on:true});}} data-testid="padhai-master-yes">Haan, chalu karo</button>
   <button type="button" onClick={()=>setSure(false)} data-testid="padhai-master-no">Nahi</button></span>
   :<Switch checked={c.on} onCheckedChange={flip} aria-label="Padhai chalu ya band" data-testid="padhai-master-switch"/>}
 </div>;
}

export function YaadControl({c,set}){
 if(!c)return null;
 return <div className="yc-view ya-control" data-testid="padhai-control">
  <Master c={c} set={set}/>
  <ul className={'ya-types'+(c.on?'':' is-band')} data-testid="padhai-types">{c.types.map(t=><li key={t.name} data-testid={'padhai-type-'+slug(t.name)}>
   <span className="ya-type-text"><b>{t.name}</b><small className="ch-muted" data-testid={'padhai-type-left-'+slug(t.name)}>{t.left} card baaki · ~{money(t.cost)}</small></span>
   <span className="ya-type-act"><small className="ch-muted">{t.read?'Padho':'Na padho'}</small>
    <Switch checked={t.read} onCheckedChange={v=>set({section:t.name,read:v})} aria-label={`${t.name}: padho ya na padho`} data-testid={'padhai-type-switch-'+slug(t.name)}/></span>
  </li>)}</ul>
  <p className="ch-muted" style={{margin:0}} data-testid="padhai-types-total">Chuni types mein baaki: {c.left} card · ~{money(c.cost)} (ek card mein do type ho toh ek hi baar padha jata hai)</p>
 </div>;
}
