import React,{useCallback,useEffect,useMemo,useState} from 'react';
import {FileSpreadsheet,Search,UserPlus,UsersRound,GraduationCap,Hourglass} from 'lucide-react';
import {api,put} from '../../../lib/api';
import {useAuth} from '../../../lib/auth';
import {ErrorBox,Loading} from '../../../components/Shared';
import {Button} from '../../../components/ui/button';
import {Input} from '../../../components/ui/input';
import {Switch} from '../../../components/ui/switch';
import {Select,SelectContent,SelectItem,SelectTrigger,SelectValue} from '../../../components/ui/select';
import {useInstitute} from '../instituteContext';
import {MemberRow,run,usePeople} from './peopleParts';
import {AddStaffDialog,AddStudentDialog} from './AddPeople';
import {ImportDialog} from './ImportDialog';
import {Pending} from './Pending';

function useBatches(iid){
 const [list,setList]=useState(null);
 useEffect(()=>{api(`/institutes/${iid}/setup`).then(s=>{const c=Object.fromEntries(s.courses.map(x=>[x.id,x.name]));setList(s.batches.filter(b=>b.status==='active').map(b=>({id:b.id,name:b.name,course:c[b.course_id]||''})));}).catch(()=>setList([]));},[iid]);
 return list;
}

function List({iid,kind,batches,me,bump}){
 const parentsOn=!!useInstitute()?.inst?.parts?.parents;
 const feesOn=!!useInstitute()?.inst?.parts?.fees;
 const [q,setQ]=useState(''),[batch,setBatch]=useState('all'),[status,setStatus]=useState('active'),[page,setPage]=useState(1);
 const query=useMemo(()=>({kind,q,status,page:String(page),...(batch!=='all'?{batch}:{})}),[kind,q,status,page,batch]);
 const {data,error,reload}=usePeople(iid,query);
 useEffect(()=>{if(bump)reload();},[bump,reload]);
 return <div className="inst-setup-pane" data-testid={'people-'+kind}>
  <div className="inst-admin-filters"><label className="student-search"><Search size={18} aria-hidden="true"/><Input type="search" placeholder="Search by name" maxLength={60} value={q} onChange={e=>{setQ(e.target.value);setPage(1);}} data-testid={'people-search-'+kind}/></label>
   {kind==='students'&&<Select value={batch} onValueChange={v=>{setBatch(v);setPage(1);}}><SelectTrigger className="inst-select" aria-label="Batch" data-testid="people-batch-filter"><SelectValue/></SelectTrigger>
    <SelectContent><SelectItem value="all">All batches</SelectItem>{batches.map(b=><SelectItem key={b.id} value={b.id} data-testid={'people-batch-filter-'+b.id}>{b.name} · {b.course}</SelectItem>)}</SelectContent></Select>}
   <Button size="sm" variant={status==='removed'?'default':'outline'} onClick={()=>{setStatus(s=>s==='active'?'removed':'active');setPage(1);}} data-testid={'people-removed-'+kind}>{status==='removed'?'Showing removed':'Removed'}</Button></div>
  <ErrorBox error={error} retry={reload}/>
  {!data?<Loading/>:<>
   <p className="inst-muted" data-testid={'people-total-'+kind}>{data.total} {kind==='students'?(data.total===1?'student':'students'):'staff'}</p>
   <ul className="inst-items">{data.items.map(m=><MemberRow key={m.user_id} iid={iid} member={m} me={me} batches={batches} onChanged={reload} parentsOn={parentsOn} feesOn={feesOn}/>)}</ul>
   {!data.items.length&&<p className="inst-empty" data-testid={'people-empty-'+kind}>{q?'Nobody matches.':kind==='students'?'No students yet. Share a batch join code, or add them by number or Excel.':'Only you so far.'}</p>}
   {data.pages>1&&<div className="flex items-center justify-between gap-3"><Button variant="outline" disabled={page===1} onClick={()=>setPage(p=>p-1)} data-testid="people-prev">Previous</Button><span>{page} / {data.pages}</span><Button variant="outline" disabled={page>=data.pages} onClick={()=>setPage(p=>p+1)} data-testid="people-next">Next</Button></div>}
  </>}
 </div>;
}

function Approval({iid,on,reload}){
 return <label className="inst-switch-row" data-testid="people-approval"><Switch checked={on} onCheckedChange={v=>run(()=>put(`/institutes/${iid}/people/settings`,{join_approval:v}),reload)} data-testid="people-approval-switch"/>
  <span><strong>Approve each join</strong><small>{on?'Students who use a code wait until you let them in.':'Students with a code join at once.'}</small></span></label>;
}

// The People tab: owner and managers see students, staff and who is waiting; counsellor and front desk see the students' side only.
export default function PeoplePage(){
 const {inst}=useInstitute();const {user}=useAuth();const batches=useBatches(inst.id);
 const manage=['owner','manager'].includes(inst.role),desk=inst.role!=='accounts';
 const [pane,setPane]=useState('students'),[dialog,setDialog]=useState(''),[bump,setBump]=useState(0),[pend,setPend]=useState(null);
 const loadPending=useCallback(()=>desk?api(`/institutes/${inst.id}/people/pending`).then(setPend).catch(()=>{}):Promise.resolve(),[inst.id,desk]);
 useEffect(()=>{loadPending();},[loadPending,bump]);
 if(!batches)return <Loading/>;
 const changed=()=>setBump(v=>v+1);const me={role:inst.role,id:user?.id};
 const waiting=pend?pend.requests.length+pend.invites_total:0;
 const PANES=[['students','Students',GraduationCap],...(manage?[['staff','Staff',UsersRound]]:[]),...(desk?[['pending',`Waiting${waiting?` (${waiting})`:''}`,Hourglass]]:[])];
 return <div className="inst-setup" data-testid="institute-people">
  {desk?<div className="inst-people-actions">
   <Button className="btn btn-primary" onClick={()=>setDialog('student')} data-testid="people-add-student"><UserPlus size={16}/>Add student</Button>
   <Button variant="outline" onClick={()=>setDialog('import')} data-testid="people-import"><FileSpreadsheet size={16}/>Excel list</Button>
   {manage&&<Button variant="outline" onClick={()=>setDialog('staff')} data-testid="people-add-staff"><UserPlus size={16}/>Add staff</Button>}
  </div>:<p className="inst-muted inst-small" data-testid="people-accounts-note">Your students, to open each one's fees. Adding students and batches is done by the front desk or a manager.</p>}
  {pend&&manage&&<Approval iid={inst.id} on={pend.join_approval} reload={loadPending}/>}
  <div className="inst-subnav" role="tablist" aria-label="People">{PANES.map(([k,label,Icon])=><button key={k} type="button" role="tab" aria-selected={pane===k} className={pane===k?'is-on':''} onClick={()=>setPane(k)} data-testid={'people-pane-'+k}><Icon size={15} aria-hidden="true"/>{label}</button>)}</div>
  {pane==='pending'?(pend?<Pending iid={inst.id} data={pend} reload={()=>{loadPending();changed();}}/>:<Loading/>):<List key={pane} iid={inst.id} kind={pane} batches={batches} me={me} bump={bump}/>}
  {dialog==='staff'&&<AddStaffDialog iid={inst.id} owner={inst.role==='owner'} more={!!inst.parts?.roles} onClose={()=>setDialog('')} onSaved={changed}/>}
  {dialog==='student'&&<AddStudentDialog iid={inst.id} batches={batches} onClose={()=>setDialog('')} onSaved={changed}/>}
  {dialog==='import'&&<ImportDialog iid={inst.id} batches={batches} onClose={()=>setDialog('')} onSaved={changed}/>}
  {!batches.length&&desk&&<ErrorBox error="Add a course and a batch in Setup first, so students have somewhere to sit."/>}
 </div>;
}
