import {useEffect,useState} from 'react';

const KEY='jeelive-theme',EVENT='jeelive-theme';
// The one source of the page ground / browser-bar colour per theme (NeetLive Phases 12 / 13: white / navy).
export const BROWSER_BAR={light:'#FFFFFF',dark:'#0B122B'};
export const storedTheme=()=>{try{return localStorage.getItem(KEY)==='dark'?'dark':'light';}catch{return 'light';}};
export function applyTheme(theme){
 const root=document.documentElement,dark=theme==='dark';
 root.classList.toggle('dark',dark);root.classList.toggle('light',!dark);root.classList.remove('exam-light');
 const bar=BROWSER_BAR[dark?'dark':'light'];
 root.style.background=bar;root.style.colorScheme=dark?'dark':'light';
 document.querySelector('meta[name="theme-color"]')?.setAttribute('content',bar);
}
export function setTheme(theme){
 try{localStorage.setItem(KEY,theme);}catch{}
 applyTheme(theme);window.dispatchEvent(new CustomEvent(EVENT,{detail:theme}));
}
export function useTheme(){
 const [theme,set]=useState(storedTheme);
 useEffect(()=>{const on=e=>set(e.detail);window.addEventListener(EVENT,on);return()=>window.removeEventListener(EVENT,on);},[]);
 return theme;
}
applyTheme(storedTheme());
