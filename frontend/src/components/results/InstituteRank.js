import React,{useEffect,useState} from 'react';
import {Trophy} from 'lucide-react';
import {api} from '../../lib/api';

// Results of a Run Your Institute paper: its rank is inside that institute only, never an All India estimate.
export function InstituteRank({iid,rid}){
 const [d,setD]=useState(null),[error,setError]=useState('');
 useEffect(()=>{api(`/institutes/${iid}/work/${rid}`).then(setD).catch(e=>setError(e.message));},[iid,rid]);
 const r=d?.ranks;
 return <section className="result-view-panel result-choice-no-rank" data-testid="result-institute-rank"><Trophy size={22}/>
  <h2>Rank in your institute</h2>
  <p data-testid="result-institute-rank-text">{error||(!d?'Loading…':r?`${r.institute.rank} of ${r.institute.of} in the institute · ${r.batch.rank} of ${r.batch.of} in your batch.`:'Ranks open together with the answers.')}</p>
  <p>Only your institute sees these ranks. Institute papers do not count in JeeLive ranks, Dream College or All India estimates.</p>
 </section>;
}
