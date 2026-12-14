import React, { useState } from 'react';
import { Download, Share2, Loader2 } from 'lucide-react';
import { toast } from 'sonner';
import { fetchWithSession } from '../../lib/api';
import { token } from '../../lib/colours';
import { useLiveStatus, LIVE_WORDS } from '../../lib/liveStatus';

const save = (blob, name) => {
  const url = URL.createObjectURL(blob), a = document.createElement('a');
  a.href = url; a.download = name; a.click();
  setTimeout(() => URL.revokeObjectURL(url), 5000);
};

export function useReportFiles(id, an) {
  const [busy, setBusy] = useState('');
  const named = () => {
    const day = new Date((an.submitted_at || 0) * 1000).toLocaleDateString('en-CA', { timeZone: 'Asia/Kolkata' });
    return `NeetLive_${(an.title || 'Mock').replace(/[^A-Za-z0-9]+/g, '_').replace(/^_|_$/g, '').slice(0, 60) || 'Mock'}_${day}`;
  };
  const fetchFile = async path => {
    const res = await fetchWithSession(path);
    if (!res.ok) throw new Error('File abhi nahi ban paayi. Thodi der mein dobara try karo.');
    return res.blob();
  };
  const run = async (kind, work) => {
    setBusy(kind);
    try { await work(); } catch (e) { if (e.name !== 'AbortError') toast.error(e.message); } finally { setBusy(''); }
  };
  const shown = '?score_version=' + encodeURIComponent(an?.score_version || 'latest');   // Phase 46 T1: the version on screen, always named (the server default is the latest key)
  const report = () => run('pdf', async () => {
    save(await fetchFile(`/attempts/${id}/analysis/report.pdf${shown}`), named() + '.pdf');
  });
  const share = () => run('png', async () => {
    const name = named();
    const file = new File([await fetchFile(`/attempts/${id}/analysis/share.png${shown}`)], name + '.png', { type: 'image/png' });
    const o = an.overview;
    if (navigator.canShare?.({ files: [file] })) await navigator.share({ files: [file], title: an.title, text: `Mera Score ${o.score}/${o.maximum} · NeetLive.ai` });
    else { save(file, file.name); toast.success('Scorecard download ho gaya. Ab WhatsApp par bhej sakte ho.'); }
  });
  return { busy, report, share };
}

const Gate = () => <svg className="a2-report-gate" viewBox="0 0 160 110" aria-hidden="true"><g fill="none" stroke={token('--ui-amber')} strokeOpacity=".42" strokeWidth="1.4">
  <path d="M18 108V40h124v68M18 40l8-12h108l8 12M30 28V18h100v10M44 18l6-8h60l6 8"/><path d="M56 108V72a24 24 0 0148 0v36"/>
  <path d="M28 52h18v56M114 108V52h18M28 64h18M114 64h18M62 40v-6h36v6M68 52h24"/></g></svg>;

// The app's report card (5 Dec): crimson with a double gold edge, a PDF badge, India Gate lines and a gold download button.
export function ReportCard({ files }) {
  const { busy, report } = files;
  const paused = useLiveStatus().pdf;   // Phase 98 F: "PDF roko" (Off: as before)
  return <div className="a2-report-wrap"><span className="a2-report-tab" aria-hidden="true" /><button type="button" className="a2-report d6-face" data-testid="a2-download-report" disabled={!!busy || paused} onClick={report} aria-label="Report download: poora analysis ek PDF mein">
    <span className="a2-report-pdf" aria-hidden="true"><b>PDF</b></span>
    <span className="a2-report-text"><strong>Report download</strong><small data-testid={paused ? 'live-paused-pdf' : undefined}>{paused ? LIVE_WORDS.pdf : 'Poora analysis ek PDF mein'}</small></span>
    <Gate />
    <span className="a2-report-go" aria-hidden="true">{busy === 'pdf' ? <Loader2 size={20} className="spin" /> : <Download size={20} />}</span>
  </button></div>;
}

export function ReportActions({ files }) {
  const { busy, share } = files;
  const paused = useLiveStatus().share;   // Phase 98 F: "Share picture roko"
  return <button type="button" className="btn btn-secondary" data-testid="a2-share-scorecard" disabled={!!busy || paused} onClick={share}>{busy === 'png' ? <Loader2 size={16} className="spin" /> : <Share2 size={16} />} {paused ? <span data-testid="live-paused-share">{LIVE_WORDS.share}</span> : 'Scorecard share'}</button>;
}
