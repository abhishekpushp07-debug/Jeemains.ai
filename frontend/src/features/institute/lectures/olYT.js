import React,{useEffect,useRef,useState} from 'react';

// YouTube's own player script, loaded once and only when a YouTube lecture opens; it reports time, pause and the end.
let loading=null;
function loadYT(){
 if(window.YT?.Player)return Promise.resolve(window.YT);
 if(!loading)loading=new Promise((ok,fail)=>{
  const before=window.onYouTubeIframeAPIReady;
  window.onYouTubeIframeAPIReady=()=>{before?.();ok(window.YT);};
  const s=document.createElement('script');
  s.src='https://www.youtube.com/iframe_api';s.async=true;
  s.onerror=()=>{loading=null;fail(new Error('YouTube did not load'));};
  document.head.appendChild(s);
 });
 return loading;
}

// The video id from the server's own address (https://www.youtube.com/watch?v=ID), never from pasted text.
export const ytId=url=>{try{const v=new URL(url).searchParams.get('v');return /^[A-Za-z0-9_-]{11}$/.test(v||'')?v:null;}catch{return null;}};

export const clockOf=s=>{const h=Math.floor(s/3600),m=Math.floor(s%3600/60),x=String(Math.floor(s%60)).padStart(2,'0');return h?`${h}:${String(m).padStart(2,'0')}:${x}`:`${m}:${x}`;};

// onTime(at, length, why): why is tick (every 15 s while playing), pause, end or close. start is read once, when the player is made.
export function YTFrame({vid,start,title,onTime,onEnd,fallback}){
 const box=useRef(null),cb=useRef({});
 const first=useRef(start);
 const [failed,setFailed]=useState(false);
 cb.current={onTime,onEnd};
 useEffect(()=>{
  let p=null,timer=null,dead=false;
  const tell=why=>{try{const len=p.getDuration();if(len>0)cb.current.onTime?.(Math.floor(p.getCurrentTime()),Math.floor(len),why);}catch{/* the player is already gone */}};
  const slow=setTimeout(()=>{if(!p&&!dead)setFailed(true);},12000);
  loadYT().then(YT=>{
   if(dead||!box.current)return;
   const host=document.createElement('div');box.current.appendChild(host);
   p=new YT.Player(host,{videoId:vid,host:'https://www.youtube-nocookie.com',width:'100%',height:'100%',
    playerVars:{rel:0,start:first.current||0,playsinline:1,autoplay:1,modestbranding:1},
    events:{onStateChange:e=>{
     if(e.data===YT.PlayerState.PLAYING&&!timer)timer=setInterval(()=>tell('tick'),15000);
     if(e.data===YT.PlayerState.PAUSED)tell('pause');
     if(e.data===YT.PlayerState.ENDED){clearInterval(timer);timer=null;tell('end');cb.current.onEnd?.();}
    }}});
  }).catch(()=>{if(!dead)setFailed(true);});
  const el=box.current;
  return ()=>{dead=true;clearTimeout(slow);clearInterval(timer);if(p){tell('close');try{p.destroy();}catch{/* already gone */}}if(el)el.innerHTML='';};
 },[vid]);
 if(failed)return fallback;
 return <div className="ol-frame ol-yt" ref={box} title={title} data-testid="ol-yt"/>;
}
