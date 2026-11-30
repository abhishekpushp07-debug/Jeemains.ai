// JEE Main chapter-wise: Sab · Class 11 · Class 12 over one subject's chapters (each chapter's class_level from the catalogue).
import React from 'react';

const TABS = [['', 'Sab'], ['11', 'Class 11'], ['12', 'Class 12']];

export const byClass = (items, cls) => (cls ? items.filter(s => String(s.class_level) === cls) : items);

export function ClassTabs({ items, value, onChange }) {
  if (!items.some(s => s.class_level)) return null;
  return <div className="class-tabs" role="tablist" aria-label="Class" data-testid="chapters-class-tabs">
    {TABS.map(([k, label]) => {
      const n = byClass(items, k).length;
      return <button key={k || 'all'} type="button" role="tab" aria-selected={value === k} className={value === k ? 'is-on' : ''}
        onClick={() => onChange(k)} data-testid={'chapters-class-tab-' + (k || 'all')}>{label} <small>{n}</small></button>;
    })}
  </div>;
}
