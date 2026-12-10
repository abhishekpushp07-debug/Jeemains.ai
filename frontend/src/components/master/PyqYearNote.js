import React from 'react';
import {AlertTriangle} from 'lucide-react';

// One PYQ a year: a second paper of the same year is only a warning (it says whether the first is Draft or Live); the owner may still save.
export const PyqYearNote=({year,years,testId})=>{
 if(!/^\d{4}$/.test(String(year||'')))return null;
 const same=(years||[]).map(y=>typeof y==='object'?y:{year:y}).filter(y=>String(y.year)===String(year));
 if(!same.length)return null;
 const live=same.some(y=>y.status==='live');
 return <p className="admin-note warn" role="status" data-testid={testId} data-state={live?'live':'draft'}><AlertTriangle size={14} aria-hidden="true"/> {year} ka ek PYQ paper is type mein pehle se hai ({live?'Live':'Draft'}). Phir bhi save kar sakte hain.</p>;
};
