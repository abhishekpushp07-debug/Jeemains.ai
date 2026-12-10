// Once per attempt, when the student opens Analysis: the Mission card with "Share karo" and "Abhi nahi, Analysis dikhao".
// Both (and closing it) open the Analysis; nothing is ever locked behind it.
import React, { useRef, useState } from 'react';
import { Heart, Share2 } from 'lucide-react';
import { MissionCard, ShareCta, useMissionShare } from './MissionCard';
import { useMissionStats } from './missionApi';
import { Button } from '../ui/button';
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle } from '../ui/dialog';
import '../../mission.css';

export function MissionPopup({ onDone }) {
  const card = useRef(null);
  const mission = useMissionStats();
  const [thanks, setThanks] = useState(false);
  const { busy, note, share } = useMissionShare(card, mission.caption, () => { setThanks(true); setTimeout(onDone, 900); }, !mission.loading);
  return <Dialog open onOpenChange={v => { if (!v) onDone(); }}>
    <DialogContent className="ms-pop" data-testid="mission-popup">
      <DialogHeader><DialogTitle data-testid="mission-popup-title">Analysis khulne se pehle, ek chhoti si baat</DialogTitle>
        <DialogDescription>NeetLive.ai sab students ke liye free hai. Aapka ek share kisi aur student tak bhi ise pahunchata hai.</DialogDescription></DialogHeader>
      <div className="ms-card-wrap ms-pop-card"><MissionCard ref={card} helped={mission.stats?.helped} name={mission.name} /></div>
      {thanks
        ? <div className="ms-thanks-btn" role="status" data-testid="mission-popup-thanks"><Heart size={20} />Shukriya! Analysis khul raha hai…</div>
        : <ShareCta testId="mission-popup-share" title="Share karo" busy={busy} onClick={() => share(true)} />}
      {note && <p className="ms-note light" role="status" data-testid="mission-popup-note">{note}</p>}
      <button type="button" className="ms-more light" onClick={() => share(false)} disabled={busy || thanks} data-testid="mission-popup-more"><Share2 size={16} />Doosre app se share karo</button>
      <Button variant="outline" className="ms-pop-skip" onClick={onDone} disabled={thanks} data-testid="mission-popup-skip">Abhi nahi, Analysis dikhao</Button>
    </DialogContent>
  </Dialog>;
}
