// The institute's tabs. Each pocket adds its own line here; a tab shows only to the roles listed. Pages load only when opened.
import {lazy} from 'react';
import {LayoutDashboard,Settings,Layers,UsersRound,CalendarDays,CalendarOff,Megaphone,ClipboardCheck,HardDrive,ListChecks,FileQuestion} from 'lucide-react';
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

export const TABS=[
 {path:'',label:'Today',icon:LayoutDashboard,roles:['owner','manager','teacher','student'],Page:InstituteOverview},
 {path:'timetable',label:'Timetable',icon:CalendarDays,roles:['owner','manager','teacher','student'],Page:TimetablePage},
 {path:'work',label:'Work',icon:ListChecks,roles:['owner','manager','teacher','student'],Page:WorkPage},
 {path:'cover',label:'Leave & cover',icon:CalendarOff,roles:['owner','manager','teacher'],Page:CoverPage},
 {path:'notices',label:'Notices',icon:Megaphone,roles:['owner','manager','teacher','student'],Page:NoticesPage},
 {path:'attendance',label:'Attendance',icon:ClipboardCheck,roles:['owner','manager','teacher'],Page:AttendancePage},
 {path:'drive',label:'Drive',icon:HardDrive,roles:['owner','manager','teacher','student'],Page:DrivePage},
 {path:'papers',label:'Papers',icon:FileQuestion,roles:['owner','manager','teacher'],Page:PapersPage},
 {path:'people',label:'People',icon:UsersRound,roles:['owner','manager'],Page:PeoplePage},
 {path:'setup',label:'Setup',icon:Layers,roles:['owner','manager','teacher'],Page:SetupPage},
 {path:'settings',label:'Settings',icon:Settings,roles:['owner'],Page:InstituteSettings},
];
