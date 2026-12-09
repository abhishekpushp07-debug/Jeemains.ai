import React,{useState} from 'react';
import {patch,post} from '../../../lib/api';
import {Input} from '../../../components/ui/input';
import {AddRow,Archived,ItemRow,act} from './setupParts';

function Capacity({room,manage,onSave}){
 const [v,setV]=useState(room.capacity??'');
 if(!manage)return room.capacity?<span className="inst-muted-chip">{room.capacity} seats</span>:null;
 return <label className="inst-capacity">Seats<Input type="number" min="0" max="5000" value={v} onChange={e=>setV(e.target.value)} onBlur={()=>{const n=Number(v||0);if(n!==(room.capacity||0))onSave(n);}} aria-label={'Seats in '+room.name} data-testid={'room-capacity-'+room.id}/></label>;
}

export default function SetupRooms({iid,data,reload}){
 const [showArchived,setShowArchived]=useState(false);
 const base=`/institutes/${iid}/setup/rooms`;
 const list=data.rooms.filter(r=>showArchived||r.status==='active');
 return <div className="inst-setup-pane" data-testid="setup-rooms">
  <p className="inst-muted">Rooms are checked for clashes in the timetable. Online classes can use a room named "Online".</p>
  <ul className="inst-items">{list.map(r=><ItemRow key={r.id} item={r} manage={data.can_manage} testId={'room-row-'+r.id}
   onRename={name=>act(()=>patch(base+'/'+r.id,{name}),reload)} onArchive={archived=>act(()=>patch(base+'/'+r.id,{archived}),reload)}>
   {r.status==='active'&&<Capacity room={r} manage={data.can_manage} onSave={capacity=>act(()=>patch(base+'/'+r.id,{capacity}),reload)}/>}
  </ItemRow>)}</ul>
  {!list.length&&<p className="inst-empty" data-testid="setup-rooms-empty">No rooms yet.</p>}
  {data.can_manage&&<AddRow placeholder="New room, e.g. Room 101" testId="room-add" onAdd={name=>act(()=>post(base,{name}),reload)}/>}
  <Archived count={data.rooms.filter(r=>r.status==='archived').length} open={showArchived} onToggle={()=>setShowArchived(v=>!v)} testId="setup-rooms-archived-toggle"/>
 </div>;
}
