// Super Admin › Google pages card: IndexNow (SEO Phase 1 · pocket 9). The live site tells Bing about new pages once an hour by itself;
// this line shows the last send and "Abhi bhejo" sends now. The preview never sends.
import React,{useEffect,useState} from 'react';
import {toast} from 'sonner';
import {api,post} from '../../lib/api';
import {Button} from '../ui/button';

const when=t=>t?new Date(t*1000).toLocaleString('en-IN',{dateStyle:'medium',timeStyle:'short'}):'';

export function SeoIndexNow(){
 const [d,setD]=useState(null),[busy,setBusy]=useState(false),[error,setError]=useState(''),[refused,setRefused]=useState('');
 const load=()=>api('/admin/seo/indexnow',{cache:'no-store'}).then(r=>{setD(r);setError('');}).catch(e=>setError(e.message));
 useEffect(()=>{load();},[]);
 async function go(){setBusy(true);try{const r=await post('/admin/seo/indexnow');setRefused(r.refused||'');r.refused?toast.message(`${r.status} (${r.refused})`):toast.success(r.status);await load();}catch(e){toast.error(e.message);}finally{setBusy(false);}}
 if(!d)return error?<p className="admin-note seo-indexnow" data-testid="seo-indexnow-error">Bing (IndexNow): {error}</p>:null;
 return <div className="seo-indexnow" data-testid="seo-indexnow">
  <p className="admin-note"><b>Bing (IndexNow):</b> <span data-testid="seo-indexnow-status">{d.status}</span>{d.at?` · ${when(d.at)}`:''}{d.last_sent?` · ${d.last_sent} pages bheje`:''}{!d.live?' · preview se nahi bhejta':''}</p>
  <p className="admin-note">Live site har ghante khud naye pages Bing ko batati hai. Google sitemap se padhta hai (Search Console).</p>
  <Button type="button" variant="outline" size="sm" disabled={busy} onClick={go} data-testid="seo-indexnow-send">{busy?'Bhej rahe hain…':'Abhi bhejo'}</Button>
  {refused&&<p className="admin-note" role="status" data-testid="seo-indexnow-refused">Refused: {refused}. Kuch nahi bheja.</p>}
 </div>;
}
