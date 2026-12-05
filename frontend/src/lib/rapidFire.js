// Rapid Fire on the website (owner, 5 Dec 2026): on a laptop, desktop, iPhone or iPad every Rapid Fire link opens the app's own
// browser Rapid Fire in the same tab (app book Part 5: a plain link, no ticket, nothing of the session in it). Every Android phone
// and tablet keeps Google Play exactly as before.
import {ANDROID} from './appFirst';

export const PLAY_STORE='https://play.google.com/store/apps/details?id=com.emergent.jeelivemobile.kt2g15';
export const ARENA='https://jeelive-mobile.emergent.host/api/arena';
export const IN_BROWSER=!ANDROID;

const BROWSER={href:ARENA,'aria-label':'Rapid Fire: play in your browser'};
const PLAY={href:PLAY_STORE,target:'_blank',rel:'noopener noreferrer','aria-label':'Rapid Fire: JEELIVE.AI app on Google Play'};
export const rapidLink=()=>IN_BROWSER?BROWSER:PLAY;
export const rapidTitle=()=>IN_BROWSER?'Rapid Fire · play in your browser':'Rapid Fire · app on Google Play';
