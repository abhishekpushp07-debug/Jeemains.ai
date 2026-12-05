// The signed-in account menu (Radix dropdown), moved out of Shared.js's Header unchanged and loaded right after the first paint,
// so the dropdown + popper code stays off the first JS file (speed plan, 5 Dec). Header shows the same button until it arrives.
import React from 'react';
import {Link} from 'react-router-dom';
import {LogOut,UserRound} from 'lucide-react';
import {Button} from './ui/button';
import {DropdownMenu,DropdownMenuTrigger,DropdownMenuContent,DropdownMenuLabel,DropdownMenuItem,DropdownMenuSeparator} from './ui/dropdown-menu';

export default function AccountMenu({role,onSignOut,defaultOpen=false}){
  return <DropdownMenu defaultOpen={defaultOpen}><DropdownMenuTrigger asChild><Button variant="outline" className="account-trigger" aria-label="Open account menu" data-testid="app-header-profile-menu"><UserRound size={20}/></Button></DropdownMenuTrigger><DropdownMenuContent align="end" className="account-menu" data-testid="account-menu"><DropdownMenuLabel data-testid="account-menu-label">Your space</DropdownMenuLabel><DropdownMenuItem asChild><Link to="/profile" data-testid="nav-profile">Profile · My Tests</Link></DropdownMenuItem><DropdownMenuItem asChild><Link to="/home" data-testid="nav-home">Home</Link></DropdownMenuItem><DropdownMenuItem asChild><Link to="/saved-drafts" data-testid="nav-saved-drafts">Saved drafts</Link></DropdownMenuItem><DropdownMenuItem asChild><Link to="/competitions" data-testid="nav-competitions">Competitions</Link></DropdownMenuItem>{['owner','reviewer'].includes(role)&&<DropdownMenuItem asChild><Link to="/super-admin" data-testid="nav-super-admin">{role==='owner'?'Super Admin':'Super Admin · Review'}</Link></DropdownMenuItem>}<DropdownMenuSeparator/><DropdownMenuItem asChild><Link to="/privacy" data-testid="nav-privacy">Privacy</Link></DropdownMenuItem><DropdownMenuItem asChild><Link to="/accessibility" data-testid="nav-accessibility">Accessibility</Link></DropdownMenuItem><DropdownMenuSeparator/><DropdownMenuItem data-testid="logout" onSelect={onSignOut}><LogOut size={16}/>Sign out</DropdownMenuItem></DropdownMenuContent></DropdownMenu>;
}
