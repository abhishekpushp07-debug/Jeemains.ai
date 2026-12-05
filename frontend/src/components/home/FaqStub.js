// Landing's FAQ list drawn closed exactly as Radix draws it (same classes, data-state and testids), shown for the moment before
// components/home/LandingFaq.js (the accordion) arrives. Kept in its own file so the accordion stays off the first JS file.
import React from 'react';
import {ChevronDown} from 'lucide-react';

export const FaqStub=({faqs,onPick})=><div className="free-faq-list" data-orientation="vertical">{faqs.map(([question],i)=><div key={question} data-state="closed" data-orientation="vertical" className="border-b"><h3 data-orientation="vertical" data-state="closed" className="flex"><button type="button" data-state="closed" data-orientation="vertical" aria-expanded="false" className="flex flex-1 items-center justify-between py-4 text-sm font-medium transition-all hover:underline text-left [&[data-state=open]>svg]:rotate-180" data-testid={'faq-'+i} onClick={()=>onPick('faq-'+i)}>{question}<ChevronDown className="h-4 w-4 shrink-0 text-muted-foreground transition-transform duration-200"/></button></h3></div>)}</div>;
