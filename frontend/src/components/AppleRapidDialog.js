// The Apple card for a Google Play link (moved out of AppFirst.js; it loads the first time it opens, speed plan 5 Dec). Since
// 5 Dec Rapid Fire itself plays in the browser on iPhone / iPad, so the card now says the app is Android-only, not Rapid Fire.
import React from 'react';
import {AlertDialog,AlertDialogAction,AlertDialogContent,AlertDialogDescription,AlertDialogFooter,AlertDialogHeader,AlertDialogTitle} from './ui/alert-dialog';

export default function AppleRapidDialog({open,setOpen}){
 return <AlertDialog open={open} onOpenChange={setOpen}><AlertDialogContent className="apple-rapid-card" data-testid="apple-rapid-card">
  <AlertDialogHeader><AlertDialogTitle data-testid="apple-rapid-title">NeetLive.ai app abhi sirf Android par hai.</AlertDialogTitle>
   <AlertDialogDescription>Rapid Fire aur baaki sab yahin website par chalta hai.</AlertDialogDescription></AlertDialogHeader>
  <AlertDialogFooter><AlertDialogAction data-testid="apple-rapid-close">Theek hai</AlertDialogAction></AlertDialogFooter>
 </AlertDialogContent></AlertDialog>;
}
