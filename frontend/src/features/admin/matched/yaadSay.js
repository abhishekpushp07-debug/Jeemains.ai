// Where a card field came from, in the owner's words (Matched › Yaad card screens).
import {nl} from '../../../lib/examProfile';
export const SAY={formula:'formula (sheet ke score)','sheet:AITS':nl('AITS sheet'),'owner:AITS':'aapka badlaav',owner:'aapka badlaav','ai:AITS':nl('AITS ki padhai'),
 'ai:PYQ':'PYQ ki padhai','ai:Yaad':'Yaad ki padhai','sheet:High Chance':'High Chance sheet','sheet:Score 200 DNA':'Score 200 DNA','sheet:Card sheet':'card ki Excel sheet',website:'website ka chapter',khaali:'khaali'};
export const say=k=>SAY[k]||k||'—';
export const MISSING={path:'raasta',tags:'tags',level:'level'};
export const AI={done:'padha',failed:'nahi padh saka',held:'picture nahi mili'};
