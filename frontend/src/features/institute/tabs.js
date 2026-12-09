// The institute's tabs. Each pocket adds its own line here; a tab shows only to the roles listed (and, with `part`, only while that Super Admin switch is On). Pages load only when opened.
import {lazy} from 'react';
import {LayoutDashboard,Settings,Layers,UsersRound,CalendarDays,CalendarOff,Megaphone,ClipboardCheck,HardDrive,ListChecks,FileQuestion,PhoneCall,IndianRupee,NotebookPen,ClipboardList} from 'lucide-react';
import InstituteOverview from './InstituteOverview';

const InstituteSettings=lazy(()=>import('./InstituteSettings'));
const SetupPage=lazy(()=>import('./setup/SetupPage'));
const PeoplePage=lazy(()=>import('./people/PeoplePage'));
const TimetablePage=lazy(()=>import('./timetable/TimetablePage'));
const CoverPage=lazy(()=>import('./cover/CoverPage'));
const NoticesPage=lazy(()=>import('./notices/NoticesPage'));
const AttendancePage=lazy(()=>import('./today/AttendancePage'));
const DrivePage=lazy(()=>import('./drive/DrivePage'));
const WorkPage=lazy(()=>import('./work/WorkPage'));
const PapersPage=lazy(()=>import('./papers/PapersPage'));
const FollowupPage=lazy(()=>import('./followups/FollowupPage'));
const FeesPage=lazy(()=>import('./fees/FeesPage'));
const HomeworkPage=lazy(()=>import('./homework/HomeworkPage'));
const OfflinePage=lazy(()=>import('./offline/OfflinePage'));

export const TABS=[
 {path:'',label:'Today',icon:LayoutDashboard,roles:['owner','manager','teacher','student'],Page:InstituteOverview},
 {path:'timetable',label:'Timetable',icon:CalendarDays,roles:['owner','manager','teacher','student'],Page:TimetablePage},
 {path:'work',label:'Work',icon:ListChecks,roles:['owner','manager','teacher','student'],Page:WorkPage},
 {path:'homework',label:'Homework',icon:NotebookPen,roles:['owner','manager','teacher','student'],part:'homework',Page:HomeworkPage},
 {path:'offline',label:'Offline tests',icon:ClipboardList,roles:['owner','manager','teacher','student'],part:'omr',Page:OfflinePage},
 {path:'cover',label:'Leave & cover',icon:CalendarOff,roles:['owner','manager','teacher'],Page:CoverPage},
 {path:'notices',label:'Notices',icon:Megaphone,roles:['owner','manager','teacher','student'],Page:NoticesPage},
 {path:'attendance',label:'Attendance',icon:ClipboardCheck,roles:['owner','manager','teacher'],Page:AttendancePage},
 {path:'drive',label:'Drive',icon:HardDrive,roles:['owner','manager','teacher','student'],Page:DrivePage},
 {path:'papers',label:'Papers',icon:FileQuestion,roles:['owner','manager','teacher'],Page:PapersPage},
 {path:'followups',label:'Follow-ups',icon:PhoneCall,roles:['owner','manager','teacher'],part:'followup',Page:FollowupPage},
 {path:'fees',label:'Fees',icon:IndianRupee,roles:['owner','manager','student'],part:'fees',Page:FeesPage},
 {path:'people',label:'People',icon:UsersRound,roles:['owner','manager'],Page:PeoplePage},
 {path:'setup',label:'Setup',icon:Layers,roles:['owner','manager','teacher'],Page:SetupPage},
 {path:'settings',label:'Settings',icon:Settings,roles:['owner'],Page:InstituteSettings},
];
