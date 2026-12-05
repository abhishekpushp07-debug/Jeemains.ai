// The Apple "Rapid Fire abhi sirf Android par hai" card, moved out of AppFirst.js unchanged; it loads the first time it opens so
// the Radix dialog code stays off the first JS file (speed plan, 5 Dec).
import React from 'react';
import {AlertDialog,AlertDialogAction,AlertDialogContent,AlertDialogDescription,AlertDialogFooter,AlertDialogHeader,AlertDialogTitle} from './ui/alert-dialog';

export default function AppleRapidDialog({open,setOpen}){
 return <AlertDialog open={open} onOpenChange={setOpen}><AlertDialogContent className="apple-rapid-card" data-testid="apple-rapid-card">
  <AlertDialogHeader><AlertDialogTitle data-testid="apple-rapid-title">Rapid Fire abhi sirf Android par hai.</AlertDialogTitle>
   <AlertDialogDescription>Website par baaki sab aaj jaisa chalta hai.</AlertDialogDescription></AlertDialogHeader>
  <AlertDialogFooter><AlertDialogAction data-testid="apple-rapid-close">Theek hai</AlertDialogAction></AlertDialogFooter>
 </AlertDialogContent></AlertDialog>;
}
