import React,{useState} from 'react';
import {BookOpen,CalendarDays,DoorOpen,Layers} from 'lucide-react';
import {ErrorBox,Loading} from '../../../components/Shared';
import {useInstitute} from '../instituteContext';
import {useSetup} from './setupParts';
import SetupBatches from './SetupBatches';
import SetupSubjects from './SetupSubjects';
import SetupRooms from './SetupRooms';
import SetupCalendar from './SetupCalendar';

const PANES=[['batches','Courses and batches',Layers,SetupBatches],['subjects','Subjects and teachers',BookOpen,SetupSubjects],
 ['rooms','Rooms',DoorOpen,SetupRooms],['calendar','Year and holidays',CalendarDays,SetupCalendar]];

// The Setup tab: courses, batches, subjects, teachers, rooms, year and holidays. Owner and managers change it; teachers only read.
export default function SetupPage(){
 const {inst}=useInstitute();const {data,error,reload}=useSetup(inst.id);const [pane,setPane]=useState('batches');
 if(!data)return error?<ErrorBox error={error} retry={reload}/>:<Loading/>;
 const [, , , Pane]=PANES.find(p=>p[0]===pane);
 return <div className="inst-setup" data-testid="institute-setup">
  <div className="inst-subnav" role="tablist" aria-label="Setup">{PANES.map(([k,label,Icon])=><button key={k} type="button" role="tab" aria-selected={pane===k} className={pane===k?'is-on':''} onClick={()=>setPane(k)} data-testid={'setup-pane-'+k}><Icon size={15} aria-hidden="true"/>{label}</button>)}</div>
  {!data.can_manage&&<p className="inst-note" data-testid="setup-read-only">Only the owner and managers can change the setup.</p>}
  <Pane iid={inst.id} data={data} reload={reload}/>
 </div>;
}
