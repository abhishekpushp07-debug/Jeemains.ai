import React,{useState} from 'react';
import {Loader2,Printer} from 'lucide-react';
import {toast} from 'sonner';
import {downloadFile} from '../../../lib/api';
import {Button} from '../../../components/ui/button';
import {DropdownMenu,DropdownMenuContent,DropdownMenuItem,DropdownMenuLabel,DropdownMenuSeparator,DropdownMenuTrigger} from '../../../components/ui/dropdown-menu';

const KINDS=[['questions','Question paper','For students'],['key','Answer key','Staff only'],['solutions','Solutions','Staff only']];

export function PrintMenu({on,base,title}){
 const [busy,setBusy]=useState('');
 if(!on)return null;
 async function get(what,label){setBusy(what);try{await downloadFile(`${base}/print/${what}`,`${title} - ${label}.pdf`);toast.success(label+' downloaded.');}catch(e){toast.error(e.message);}finally{setBusy('');}}
 return <DropdownMenu><DropdownMenuTrigger asChild><Button variant="outline" disabled={!!busy} data-testid="pp-print">{busy?<Loader2 size={15} className="spin"/>:<Printer size={15}/>}Print</Button></DropdownMenuTrigger>
  <DropdownMenuContent align="end" data-testid="pp-print-menu"><DropdownMenuLabel>A4 PDF, black and white</DropdownMenuLabel><DropdownMenuSeparator/>
   {KINDS.map(([k,label,note])=><DropdownMenuItem key={k} onSelect={()=>get(k,label)} data-testid={'pp-print-'+k}><span className="pp-print-item"><strong>{label}</strong><small>{note}</small></span></DropdownMenuItem>)}
  </DropdownMenuContent></DropdownMenu>;
}
