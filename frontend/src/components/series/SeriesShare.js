import React from 'react';
import {Share2} from 'lucide-react';
import {useShareLink} from '../mission/missionApi';
import {shareWhatsApp} from '../rank/rankApi';

// Same words as the app's share captions; every number is the website's own (streak / whole-series board).
const tail=link=>['',`Tum bhi roz ka All India mock do 👉 ${link}`];
const n=x=>Number(x).toLocaleString('en-IN');

export const streakText=(s,link)=>['Meri streak chal rahi hai! Tum bhi aao, dekhte hain kiski lambi chalti hai.','','🔥 JEELIVE.AI All India Test Series',
  s.current_streak?`Meri streak: ${s.current_streak} din lagataar`:`Meri best streak: ${s.best_streak} din`,`${s.completed_count}/${s.total_days} din poore · Best streak ${s.best_streak} din`,...tail(link)].join('\n');

export const rankText=(you,total,days,link)=>['Mera All India Rank dekho! Tum bhi aao, saath mein race karte hain.','',`🏆 JEELIVE.AI All India Test Series · ${days} din`,
  `Poori series ka Rank: #${n(you.rank)} (${n(total)} students mein)`,`Kul marks ${you.score} · ${you.days} din diye`,...tail(link)].join('\n');

export function ShareButton({text,testid,label}){
  return <button type="button" className="sh-share" onClick={()=>shareWhatsApp(text)} data-testid={testid}><Share2 size={15}/>{label}</button>;
}

function StreakShareOn({streak}){
  const link=useShareLink();
  return <ShareButton text={streakText(streak,link)} testid="streak-share" label="Streak share karo"/>;
}

// The share link is asked only when there is something to share.
export const StreakShare=({streak})=>streak.completed_count?<StreakShareOn streak={streak}/>:null;

export function RankShare({d}){
  const link=useShareLink();
  return <ShareButton text={rankText(d.you,d.n,d.days_counted,link)} testid="series-board-share" label="Rank share karo"/>;
}
