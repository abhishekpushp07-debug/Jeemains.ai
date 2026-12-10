// Level aur Tags › the home exam's syllabus from its pack: four subjects, each chapter with its Class 11 / 12 (NEET UG: 82 chapters).
import React from 'react';

export function SyllabusCard({s}){
 if(!s?.chapters?.length)return null;
 const subjects=[...new Set(s.chapters.map(c=>c.subject))];
 return <section className="lt-panel" data-testid="level-syllabus">
  <p className="lt-sub">Syllabus (pack v{s.version}): {s.chapters.length} chapters. Class har chapter-wise test par neeche badal sakte hain.</p>
  <div className="lt-syllabus">{subjects.map(sub=>{const rows=s.chapters.filter(c=>c.subject===sub);return <details key={sub} data-testid={'level-syllabus-'+sub.toLowerCase()}>
   <summary><b>{sub}</b> · {rows.length} chapters · Class 11: {rows.filter(c=>c.class===11).length} · Class 12: {rows.filter(c=>c.class===12).length}</summary>
   <ol>{rows.map(c=><li key={c.key}>{c.name} <small>Class {c.class}</small></li>)}</ol></details>;})}</div>
 </section>;
}
