// Breadcrumbs on every public page (seo2.pdf phase 4): real links, the same trail as the page's BreadcrumbList JSON-LD.
import React from 'react';
import {Link} from 'react-router-dom';

const id = s => s.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');

export function Crumbs({crumbs}) {
  if (!crumbs || crumbs.length < 2) return null;
  return <nav className="seo-crumbs" aria-label="Breadcrumb" data-testid="seo-breadcrumbs"><ol>{crumbs.map(([n, to], i) => <li key={n}>
    {i < crumbs.length - 1 ? <Link to={to} data-testid={'crumb-' + id(n)}>{n}</Link> : <span aria-current="page">{n}</span>}</li>)}</ol></nav>;
}
