// The four levels a question's card gives (Difficulty 0–37, 38–50, 51–59, 60–100). The server decides the level; this only draws it.
import React from 'react';
import '../levels.css';

export const LEVEL_NAME = { easy: 'Easy', medium: 'Medium', hard: 'Hard', extremely_hard: 'Extremely hard' };
export const LEVEL_CLASS = { easy: 'lvl-easy', medium: 'lvl-medium', hard: 'lvl-hard', extremely_hard: 'lvl-extreme' };
export const LEVEL_TONE = { easy: 'lvl-easy', medium: 'lvl-medium', hard: 'lvl-hard', extremely_hard: 'lvl-extreme', unrated: 'mute' };

export const LevelChip = ({ level, name, testId }) => (
  <span className={'lvl-chip ' + (LEVEL_CLASS[level] || '')} data-level={level || 'none'} data-testid={testId}>{name || LEVEL_NAME[level] || 'Baaki'}</span>
);
