import React from 'react';
import { Link } from 'react-router-dom';
import { Hourglass } from 'lucide-react';

// A calm placeholder for a NEET feature whose machinery lands in a later phase (no API call, no crash).
export const ComingSoon = ({ name, body, back = '/home', testId }) =>
  <section className="coming-soon-card" role="status" data-testid={testId || 'coming-soon'}>
    <Hourglass size={26} aria-hidden="true" />
    <h1>{name} jald aa raha hai</h1>
    <p>{body}</p>
    <Link className="btn btn-secondary" to={back} data-testid={(testId || 'coming-soon') + '-back'}>Wapas jao</Link>
  </section>;
