// Landing's FAQ (Radix accordion), moved out of features/Landing.js unchanged; Landing shows FaqStub (same closed list) until this
// arrives, so the accordion code stays off the first JS file (speed plan, 5 Dec).
import React from 'react';
import {Accordion,AccordionItem,AccordionTrigger,AccordionContent} from '../ui/accordion';

export default function LandingFaq({faqs,defaultValue}){
  return <Accordion type="single" collapsible defaultValue={defaultValue||undefined} className="free-faq-list">{faqs.map(([question,answer],i)=><AccordionItem key={question} value={'faq-'+i}><AccordionTrigger data-testid={'faq-'+i}>{question}</AccordionTrigger><AccordionContent data-testid={'faq-answer-'+i}>{answer}</AccordionContent></AccordionItem>)}</Accordion>;
}
