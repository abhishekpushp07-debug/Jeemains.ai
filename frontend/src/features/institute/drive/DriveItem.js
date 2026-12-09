import React,{useState} from 'react';
import {Download,Eye,FolderInput,MoreVertical,Pencil,Share2,Trash2,Users} from 'lucide-react';
import {post} from '../../../lib/api';
import {Button} from '../../../components/ui/button';
import {DropdownMenu,DropdownMenuContent,DropdownMenuItem,DropdownMenuTrigger} from '../../../components/ui/dropdown-menu';
import {run} from '../people/peopleParts';
import {MoveDialog,NameDialog,ShareDialog} from './driveDialogs';
import {TypeIcon,openFile,saveFile,sizeText} from './driveParts';

function Meta({item,staff,names}){
 const bits=[item.kind==='file'?`${item.type} · ${sizeText(item.size)}`:'Folder'];
 return <small className="dv-meta">{bits.join(' · ')}
  {staff&&item.batch_ids.length>0&&<span className="dv-tag" data-testid={'dv-shared-'+item.id}><Users size={12}/>{item.batch_ids.map(b=>names[b]||'Batch').join(', ')}</span>}
  {item.view_only&&<span className="dv-tag" data-testid={'dv-view-only-'+item.id}><Eye size={12}/>View only</span>}
 </small>;
}

export function DriveItem({iid,item,data,names,onFolder,onChanged}){
 const [open,setOpen]=useState('');
 const staff=data.staff,mayChange=staff&&(data.can_manage||item.mine);
 const role=data.can_manage?'manager':'teacher';
 const canSave=staff||!item.view_only;
 const toBin=()=>run(()=>post(`/institutes/${iid}/drive/items/${item.id}/bin`),onChanged);
 const main=item.kind==='folder'
  ?<button type="button" className="dv-name" onClick={()=>onFolder(item.id)} data-testid={'dv-open-folder-'+item.id}><TypeIcon type="Folder"/><span><strong>{item.name}</strong><Meta item={item} staff={staff} names={names}/></span></button>
  :<button type="button" className="dv-name" onClick={()=>openFile(iid,item)} data-testid={'dv-open-'+item.id}><TypeIcon type={item.type}/><span><strong>{item.name}</strong><Meta item={item} staff={staff} names={names}/></span></button>;
 return <li className={'dv-item is-'+item.kind} data-testid={'dv-item-'+item.id}>
  {main}
  <span className="dv-actions">
   {item.kind==='file'&&canSave&&<Button size="icon" variant="ghost" onClick={()=>saveFile(iid,item)} aria-label={'Download '+item.name} data-testid={'dv-download-'+item.id}><Download size={16}/></Button>}
   {mayChange&&<DropdownMenu><DropdownMenuTrigger asChild><Button size="icon" variant="ghost" aria-label={'More for '+item.name} data-testid={'dv-more-'+item.id}><MoreVertical size={16}/></Button></DropdownMenuTrigger>
    <DropdownMenuContent align="end">
     <DropdownMenuItem onSelect={()=>setOpen('share')} data-testid={'dv-share-'+item.id}><Share2 size={15}/>Share with batches</DropdownMenuItem>
     <DropdownMenuItem onSelect={()=>setOpen('name')} data-testid={'dv-rename-'+item.id}><Pencil size={15}/>Rename</DropdownMenuItem>
     <DropdownMenuItem onSelect={()=>setOpen('move')} data-testid={'dv-move-'+item.id}><FolderInput size={15}/>Move</DropdownMenuItem>
     <DropdownMenuItem onSelect={toBin} className="dv-danger" data-testid={'dv-bin-'+item.id}><Trash2 size={15}/>Move to bin</DropdownMenuItem>
    </DropdownMenuContent></DropdownMenu>}
  </span>
  {open==='name'&&<NameDialog iid={iid} item={item} onClose={()=>setOpen('')} onSaved={onChanged}/>}
  {open==='move'&&<MoveDialog iid={iid} item={item} onClose={()=>setOpen('')} onSaved={onChanged}/>}
  {open==='share'&&<ShareDialog iid={iid} item={item} role={role} onClose={()=>setOpen('')} onSaved={onChanged}/>}
 </li>;
}
