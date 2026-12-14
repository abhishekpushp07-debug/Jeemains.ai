import React from 'react';
import { Link } from 'react-router-dom';
import { ArrowLeft } from 'lucide-react';
import { usePageTitle } from '../../../lib/pageMeta';
import '../../../live-day.css';

const STEPS = [
  ['Din se ek raat pehle', ['Live day kholo, "Khulne se pehle" checklist us din ke liye chalao.', 'Koi bhi fail ho to uski wajah padho: picture nahi mili, key dikh rahi hai, ya samay galat hai. Theek karke dobara chalao.', 'Sab pass ho, tabhi so jao.']],
  ['Din khulne par (00:01)', ['"Abhi test mein" aur "Start (5 min)" badhte dikhne chahiye.', 'Errors 0 ke aas-paas rahein. Alerts khaali rahein.']],
  ['Errors ya dheemapan badhe', ['Pehle "PDF roko" aur "Share picture roko" On karo. Yeh sabse halke kaam hain jo rok sakte hain.', 'Phir bhi dheema ho to "Analysis baad mein" aur "Board baad mein" On karo. Students ko score dikhta rahega.', 'Banner lagao: "Server par kaam chal raha hai, aapke answers safe hain".', 'Incident log mein likho kya dekha aur kya dabaya.']],
  ['Bahut bura ho (server sambhal nahi raha)', ['"Naye start roko" On karo. Jo test chal rahe hain woh chalte rahenge, save aur submit nahi rukte.', 'Theek hote hi turant Off karo, taaki naye students shuru kar sakein.', 'Agar students ka samay barbaad hua ho to "Din ka samay badhao" se us din ko 10–30 minute do, wajah ke saath.']],
  ['Sab theek hone par', ['Switches ulte kram mein Off karo: pehle naye start, phir board, analysis, share, PDF.', 'Banner hatao. Incident log mein "theek ho gaya" likho.']],
  ['Din band hone ke baad', ['"Band hone ke baad" checklist chalao: sab submit, grading khaali, result ka samay set.', 'Roz ki integrity jaanch chalao. 0 mismatch hona chahiye. Koi mile to attempt id note karo; jaanch kuch badalti nahi.']],
  ['Yaad rakho', ['Har switch, banner, samay badhana aur checklist audit mein jaata hai: kisne aur kab.', 'Samay sirf badhta hai, kabhi ghatta nahi. Ek din ko kul 240 minute tak.', 'Email alerts abhi pending hain; alerts isi page par dikhte hain.']],
];

export default function LiveRunbook() {
  usePageTitle('Live day runbook');
  return <section className="ld-runbook" data-testid="live-runbook">
    <Link to="/super-admin/live-day" data-testid="live-runbook-back"><ArrowLeft size={15} aria-hidden="true" /> Live day</Link>
    <h1>Live day: kab kya dabana hai</h1>
    <p>Seedhi baat: pehle halka roko, students ka score aur answers kabhi mat roko, aur har kadam log mein likho.</p>
    {STEPS.map(([h, items], i) => <div key={h} data-testid={'live-runbook-step-' + i}><h2>{h}</h2><ul>{items.map(x => <li key={x}>{x}</li>)}</ul></div>)}
  </section>;
}
