// The sign-out "Unsynced answers found" dialog, moved out of lib/auth.js unchanged; it loads the first time it is needed so the
// Radix dialog code stays off the first JS file (speed plan, 5 Dec).
import React from 'react';
import {AlertDialog,AlertDialogContent,AlertDialogHeader,AlertDialogTitle,AlertDialogDescription,AlertDialogFooter} from './ui/alert-dialog';
import {Button} from './ui/button';

export default function SignoutDraftDialog({drafts,choose}){
  return <AlertDialog open={!!drafts} onOpenChange={open=>!open&&choose('cancel')}><AlertDialogContent data-testid="signout-draft-dialog"><AlertDialogHeader><AlertDialogTitle>Unsynced answers found</AlertDialogTitle><AlertDialogDescription data-testid="signout-draft-warning">{drafts?.length} attempt draft(s) for this profile are saved on this device but not acknowledged. Keeping them allows recovery after signing in with the same number. A deadline still applies; late drafts cannot change a sealed score. On a shared device, discard only if you are sure.</AlertDialogDescription></AlertDialogHeader><AlertDialogFooter className="signout-draft-actions"><Button variant="outline" data-testid="signout-draft-cancel-button" onClick={()=>choose('cancel')}>Stay signed in</Button><Button className="btn btn-primary" data-testid="signout-draft-keep-button" onClick={()=>choose('keep')}>Keep drafts & sign out</Button><Button variant="ghost" data-testid="signout-draft-discard-button" onClick={()=>choose('discard')}>Discard my drafts & sign out</Button></AlertDialogFooter></AlertDialogContent></AlertDialog>;
}
