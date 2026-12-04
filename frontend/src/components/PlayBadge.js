// "Get it on Google Play" (seo2.pdf phase 4): home + footer + SEO pages. Kept tiny: it is in the first bundle with the footer.
import React from 'react';
import HUBS from '../seo/hubs.json';

export const PLAY_BADGE_URL = HUBS.play + '&utm_source=website&utm_medium=badge';

export function PlayBadge({testId = 'play-badge', className = ''}) {
  return <a className={'play-badge ' + className} href={PLAY_BADGE_URL} target="_blank" rel="noopener noreferrer" data-glimpse-free data-testid={testId}>
    <img src="/brand/google-play-badge.png" alt="Get it on Google Play" width="564" height="168" loading="lazy" decoding="async"/></a>;
}
