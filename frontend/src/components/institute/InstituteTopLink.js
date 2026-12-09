import React from 'react';
import {Link,useLocation} from 'react-router-dom';
import {useInstituteState} from '../../lib/institute';

// "Run Your Institute" in the top bar: only while the owner's switch is open for this visitor; otherwise nothing renders.
export function InstituteTopLink({testId='header-nav-institute'}){
 const s=useInstituteState();const {pathname}=useLocation();
 if(!s?.open)return null;
 const on=pathname.startsWith('/institute');
 return <Link to="/institute" className={'header-institute-link'+(on?' is-active':'')} aria-current={on?'page':undefined} data-testid={testId}>Run Your Institute</Link>;
}
