import React,{useState} from 'react';
import {Link} from 'react-router-dom';
import {AlertTriangle,CalendarDays,ClipboardCheck,Inbox,IndianRupee,Megaphone,NotebookPen,PhoneCall,UserX,UsersRound} from 'lucide-react';
import {Button} from '../../../components/ui/button';
import {ClassCard,dayLabel} from '../timetable/ttParts';
import {ClassFileLinks} from '../drive/ClassFiles';
import {NewLectures,OnlineFor} from '../lectures/olToday';
import {AttendanceSheet} from './AttendanceSheet';

const AT=s=>new Date(s*1000).toLocaleString('en-IN',{timeZone:'Asia/Kolkata',day:'numeric',month:'short',hour:'numeric',minute:'2-digit'});

function Tile({icon:I,label,value,tone,to,testId}){
 const body=<><I size={18} aria-hidden="true"/><span>{label}</span><strong data-testid={testId+'-value'}>{value}</strong></>;
 return to?<Link to={to} className={'td-tile is-link'+(tone?' is-'+tone:'')} data-testid={testId}>{body}</Link>:<div className={'td-tile'+(tone?' is-'+tone:'')} data-testid={testId}>{body}</div>;
}

function MarkLine({c,onMark}){
 const n=c.attendance_count;
 return <li className="cv-row td-class" data-testid={'td-class-'+c.id}>
  <span className="cv-row-main"><ClassCard c={c}/></span>
  {c.marked?<span className="td-marked" data-testid={'td-marked-'+c.id}><ClipboardCheck size={15}/>{n?`${n.present+n.late} of ${n.present+n.late+n.absent+n.excused} came`:'Marked'}
    {onMark&&<Button size="sm" variant="ghost" onClick={()=>onMark(c.id)} data-testid={'td-remark-'+c.id}>Change</Button>}</span>
   :c.can_mark&&onMark?<Button size="sm" className="btn btn-primary" onClick={()=>onMark(c.id)} data-testid={'td-mark-'+c.id}>Mark attendance</Button>
   :c.state==='scheduled'&&<span className="inst-muted inst-small">Opens 15 min before</span>}
 </li>;
}

function Classes({items,onMark,empty,testId}){
 return <ul className="cv-list" data-testid={testId}>{items.length?items.map(c=><MarkLine key={c.id} c={c} onMark={onMark}/>):<li className="inst-muted" data-testid={testId+'-none'}>{empty}</li>}</ul>;
}

function Notices({n,base}){
 return <section className="inst-card cv-card" data-testid="td-notices">
  <h3><Megaphone size={18}/>Notices{n.unread?<span className="nt-new" data-testid="td-notices-unread">{n.unread} new</span>:''}</h3>
  {n.latest.length?<ul className="td-notice-list">{n.latest.map(x=><li key={x.id}><strong>{x.title}</strong><small>{AT(x.at)}</small></li>)}</ul>:<p className="inst-muted">No notices yet.</p>}
  <Link to={base+'/notices'} className="inst-step-open" data-testid="td-notices-open">Open notices</Link>
 </section>;
}

export function StaffDesk({iid,base,d,reload}){
 const [sheet,setSheet]=useState(null);
 const scheduled=d.classes.filter(c=>c.state==='scheduled');
 return <div className="td-desk" data-testid="td-staff">
  <div className="td-tiles">
   <Tile icon={CalendarDays} label="Classes today" value={scheduled.length} to={base+'/timetable'} testId="td-tile-classes"/>
   <Tile icon={AlertTriangle} label="Without a teacher" value={d.uncovered_ahead} tone={d.uncovered_ahead?'bad':''} to={base+'/cover'} testId="td-tile-uncovered"/>
   <Tile icon={UserX} label="Teachers away today" value={d.away.length?d.away.map(a=>a.name).join(', '):'None'} testId="td-tile-away"/>
   <Tile icon={ClipboardCheck} label="Attendance not marked" value={d.unmarked.length} tone={d.unmarked.length?'warn':''} testId="td-tile-unmarked"/>
   {d.followups&&<Tile icon={PhoneCall} label="Follow-ups due" value={d.followups.due} tone={d.followups.due?'warn':''} to={base+'/followups'} testId="td-tile-followups"/>}
   {d.homework&&<Tile icon={NotebookPen} label="Homework to check" value={d.homework.to_check} tone={d.homework.to_check?'warn':''} to={base+'/homework'} testId="td-tile-homework"/>}
   <EnquiryTile d={d} base={base}/>
  </div>
  {d.unmarked.length>0&&<section className="inst-card cv-card"><h3>Attendance not marked yet</h3><Classes items={d.unmarked.map(c=>({...c,can_mark:true}))} onMark={setSheet} testId="td-unmarked"/></section>}
  <section className="inst-card cv-card"><h3>Today, {dayLabel(d.date)}</h3><Classes items={d.classes} onMark={setSheet} empty="No classes today." testId="td-today"/></section>
  <Notices n={d.notices} base={base}/>
  {sheet&&<AttendanceSheet iid={iid} classId={sheet} onClose={()=>setSheet(null)} onSaved={reload}/>}
 </div>;
}

const DESK={counsellor:[['people','Students and parents',UsersRound],['attendance','Attendance',ClipboardCheck]],
 front_desk:[['people','Students and parents',UsersRound],['timetable','Timetable',CalendarDays]],accounts:[['fees','Fees and dues',IndianRupee,'fees'],['people','Students',UsersRound,'fees']]};

function EnquiryTile({d,base}){
 if(!d.enquiries)return null;
 const {new:n,due}=d.enquiries;
 return <Tile icon={Inbox} label="New enquiries" value={due?`${n} · ${due} to call`:n} tone={n||due?'warn':''} to={base+'/enquiries'} testId="td-tile-enquiries"/>;
}

// Counsellor, front desk, accounts: the doors of their own area, then notices.
export function OfficeDay({base,d,parts}){
 const doors=DESK[d.role].filter(([,,,part])=>!part||parts?.[part]);
 return <div className="td-desk" data-testid="td-office">
  <div className="td-tiles">
   {d.followups&&<Tile icon={PhoneCall} label="Follow-ups due" value={d.followups.due} tone={d.followups.due?'warn':''} to={base+'/followups'} testId="td-tile-followups"/>}
   <EnquiryTile d={d} base={base}/>
   {doors.map(([p,label,I])=><Tile key={p} icon={I} label={label} value="Open" to={base+'/'+p} testId={'td-office-'+p}/>)}
  </div>
  {!doors.length&&<p className="inst-muted" data-testid="td-office-closed">Your part of the institute is not open yet.</p>}
  <Notices n={d.notices} base={base}/>
 </div>;
}

export function TeacherDay({iid,base,d,reload}){
 const [sheet,setSheet]=useState(null);
 const ahead=d.week.filter(w=>w.classes.length);
 return <div className="td-desk" data-testid="td-teacher">
  {d.followups?.due>0&&<Link to={base+'/followups'} className="inst-card td-fu-link" data-testid="td-followups"><PhoneCall size={18} aria-hidden="true"/><strong data-testid="td-followups-value">{d.followups.due} follow-up{d.followups.due===1?'':'s'}</strong><span>to do</span></Link>}
  {d.homework?.to_check>0&&<Link to={base+'/homework'} className="inst-card td-fu-link" data-testid="td-homework"><NotebookPen size={18} aria-hidden="true"/><strong data-testid="td-homework-value">{d.homework.to_check} homework</strong><span>to check</span></Link>}
  {d.unmarked.length>0&&<section className="inst-card cv-card"><h3>Attendance not marked yet</h3><Classes items={d.unmarked.map(c=>({...c,can_mark:true}))} onMark={setSheet} testId="td-unmarked"/></section>}
  <section className="inst-card cv-card"><h3>My classes today, {dayLabel(d.date)}</h3><Classes items={d.classes} onMark={setSheet} empty="No classes for you today." testId="td-today"/></section>
  <section className="inst-card cv-card" data-testid="td-week"><h3>This week</h3>
   {ahead.length?ahead.map(w=><div key={w.date} className="td-week-day"><strong>{dayLabel(w.date)}</strong>{w.classes.map(c=><ClassCard key={c.id} c={c}/>)}</div>)
    :<p className="inst-muted">No more classes this week.</p>}</section>
  <Notices n={d.notices} base={base}/>
  {sheet&&<AttendanceSheet iid={iid} classId={sheet} onClose={()=>setSheet(null)} onSaved={reload}/>}
 </div>;
}

function MyAttendance({a}){
 return <section className="inst-card cv-card" data-testid="td-my-attendance">
  <h3><ClipboardCheck size={18}/>My attendance{a.overall!=null&&<span className={'td-pct'+(a.overall<75?' is-low':'')} data-testid="td-my-overall">{a.overall}%</span>}</h3>
  {a.items.length?<ul className="td-pcts">{a.items.map(i=><li key={i.batch+i.subject}><span>{i.subject}<small>{i.batch}</small></span>
   <strong className={i.percent!=null&&i.percent<75?'is-low':''}>{i.percent==null?'—':i.percent+'%'}</strong></li>)}</ul>
   :<p className="inst-muted">Your attendance shows here once your teachers start marking it.</p>}
 </section>;
}

const RS=p=>'₹'+(p/100).toLocaleString('en-IN',{maximumFractionDigits:2});

function FeeLine({f,base}){
 const next=f.next&&new Date(f.next.due_on+'T00:00:00+05:30').toLocaleDateString('en-IN',{timeZone:'Asia/Kolkata',day:'numeric',month:'short'});
 return <Link to={base+'/fees'} className={'inst-card td-fee'+(f.overdue?' is-overdue':'')} data-testid="td-fees">
  <IndianRupee size={18} aria-hidden="true"/><span><strong data-testid="td-fees-balance">{f.balance?RS(f.balance)+' fees still to pay':'Fees all paid'}</strong>
   <small>{f.overdue?RS(f.overdue)+' overdue':next?`Next: ${RS(f.next.left)} by ${next}`:''}{f.reminder?' · '+f.reminder.text:''}</small></span></Link>;
}

export function StudentDay({iid,base,d}){
 return <div className="td-desk" data-testid="td-student">
  <section className="inst-card cv-card"><h3>Today, {dayLabel(d.date)}</h3>
   {d.classes.length?<div className="td-student-classes" data-testid="td-today">{d.classes.map(c=><div key={c.id} className="td-student-class"><ClassCard c={c}/><ClassFileLinks files={c.files} testId={'td-files-'+c.id}/><OnlineFor iid={iid} c={c} online={d.online}/></div>)}</div>
    :<p className="inst-muted" data-testid="td-today-none">No classes today.</p>}
   <Link to={base+'/timetable'} className="inst-step-open" data-testid="td-open-week">See the week</Link></section>
  <Notices n={d.notices} base={base}/>
  <NewLectures online={d.online} base={base}/>
  {d.fees&&<FeeLine f={d.fees} base={base}/>}
  {d.homework?.due>0&&<Link to={base+'/homework'} className="inst-card td-fu-link" data-testid="td-homework"><NotebookPen size={18} aria-hidden="true"/><strong data-testid="td-homework-value">{d.homework.due} homework to hand in</strong>
   <span>{d.homework.next?`Next: ${d.homework.next.title}, due ${AT(d.homework.next.due_at)}`:'Late hand-ins are still open'}</span></Link>}
  <MyAttendance a={d.attendance}/>
  {d.parents?.length>0&&<p className="inst-muted inst-small" data-testid="td-parents">Parents who can see your classes, attendance and results: {d.parents.join(', ')}. Ask your institute to remove a link.</p>}
 </div>;
}
