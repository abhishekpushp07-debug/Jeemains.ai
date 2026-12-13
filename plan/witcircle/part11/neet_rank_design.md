# NEET Rank Tab - Pearl Droplet Glass Design Spec

This specification provides the exact colour and material tokens for the NEET Rank tab, adapting the existing JEE structure into a beautiful "Pearl Droplet Glass" NEET-Blue theme.

```typescript
export const NeetRankTokens = {
  page: {
    background: '#040B1A', // Deepest NEET Navy (near-black blue)
    title: '#FFFFFF',
    eyebrow: '#8FA6D6',
    subline: '#8FA6D6',
  },
  tiles: { // The 6 Jewels
    rankWorld: { // Sapphire Core
      from: '#163FA6', to: '#0B1A3A', ink: '#FFFFFF', soft: '#8FA6D6',
      chip: '#124ED9', line: '#2F6BFF', badge: '#163FA6',
      edge: ['#2F6BFF', '#7FDBFF', '#163FA6', '#0B1A3A', '#2F6BFF'],
      gloss: 'rgba(255,255,255,0.15)', glint: 'rgba(255,255,255,0.4)',
    },
    cutOff: { // Aqua/Teal-Blue
      from: '#005C7A', to: '#002E3D', ink: '#FFFFFF', soft: '#80D4F6',
      chip: '#007A99', line: '#00A3CC', badge: '#005C7A',
      edge: ['#00A3CC', '#80D4F6', '#005C7A', '#002E3D', '#00A3CC'],
      gloss: 'rgba(255,255,255,0.15)', glint: 'rgba(255,255,255,0.4)',
    },
    targetMarks: { // Ice/Pearl (Light tile, dark ink)
      from: '#E6F0FA', to: '#B3D4FF', ink: '#0B1A3A', soft: '#163FA6',
      chip: '#FFFFFF', line: '#7FDBFF', badge: '#163FA6',
      edge: ['#FFFFFF', '#7FDBFF', '#B3D4FF', '#8FA6D6', '#FFFFFF'],
      gloss: 'rgba(255,255,255,0.5)', glint: 'rgba(255,255,255,0.8)',
    },
    collegeWorld: { // Cobalt Vibrant
      from: '#2F6BFF', to: '#124ED9', ink: '#FFFFFF', soft: '#B3D4FF',
      chip: '#4D84FF', line: '#7FDBFF', badge: '#124ED9',
      edge: ['#7FDBFF', '#FFFFFF', '#2F6BFF', '#124ED9', '#7FDBFF'],
      gloss: 'rgba(255,255,255,0.2)', glint: 'rgba(255,255,255,0.5)',
    },
    collegeCompare: { // Indigo-Periwinkle
      from: '#3D3999', to: '#1F1C4D', ink: '#FFFFFF', soft: '#A3A0D9',
      chip: '#524DCC', line: '#7A75FF', badge: '#3D3999',
      edge: ['#7A75FF', '#B8B5FF', '#3D3999', '#1F1C4D', '#7A75FF'],
      gloss: 'rgba(255,255,255,0.15)', glint: 'rgba(255,255,255,0.4)',
    },
    dreamCollege: { // Deep Navy-Violet
      from: '#1A1633', to: '#0D0B1A', ink: '#FFFFFF', soft: '#7A7599',
      chip: '#2B2459', line: '#4D4099', badge: '#1A1633',
      edge: ['#4D4099', '#8FA6D6', '#1A1633', '#0D0B1A', '#4D4099'],
      gloss: 'rgba(255,255,255,0.1)', glint: 'rgba(255,255,255,0.3)',
    }
  },
  forms: { // Strip Form Accents mapped to tiles
    rankWorld: { ink: '#163FA6', soft: 'rgba(22,63,166,0.15)', line: 'rgba(47,107,255,0.3)', on: '#FFFFFF', text: '#E6F0FA', edge: ['#2F6BFF', '#7FDBFF', '#163FA6', '#0B1A3A', '#2F6BFF'], gloss: 'rgba(255,255,255,0.1)', glint: 'rgba(255,255,255,0.3)' },
    cutOff: { ink: '#005C7A', soft: 'rgba(0,92,122,0.15)', line: 'rgba(0,163,204,0.3)', on: '#FFFFFF', text: '#E6F7FF', edge: ['#00A3CC', '#80D4F6', '#005C7A', '#002E3D', '#00A3CC'], gloss: 'rgba(255,255,255,0.1)', glint: 'rgba(255,255,255,0.3)' },
    targetMarks: { ink: '#B3D4FF', soft: 'rgba(179,212,255,0.15)', line: 'rgba(127,219,255,0.5)', on: '#0B1A3A', text: '#B3D4FF', edge: ['#FFFFFF', '#7FDBFF', '#B3D4FF', '#8FA6D6', '#FFFFFF'], gloss: 'rgba(255,255,255,0.3)', glint: 'rgba(255,255,255,0.6)' },
    collegeWorld: {
      ink: '#2F6BFF', soft: 'rgba(47,107,255,0.15)', line: 'rgba(127,219,255,0.3)', on: '#FFFFFF', text: '#FFFFFF', edge: ['#7FDBFF', '#FFFFFF', '#2F6BFF', '#124ED9', '#7FDBFF'], gloss: 'rgba(255,255,255,0.15)', glint: 'rgba(255,255,255,0.4)',
      scoreBar: { from: '#163FA6', to: '#7FDBFF', glow: 'rgba(127,219,255,0.4)', hint: '#FFFFFF', chip: '#2F6BFF' }
    },
    collegeCompare: { ink: '#3D3999', soft: 'rgba(61,57,153,0.15)', line: 'rgba(122,117,255,0.3)', on: '#FFFFFF', text: '#E6E5FF', edge: ['#7A75FF', '#B8B5FF', '#3D3999', '#1F1C4D', '#7A75FF'], gloss: 'rgba(255,255,255,0.1)', glint: 'rgba(255,255,255,0.3)' },
    dreamCollege: { ink: '#1A1633', soft: 'rgba(26,22,51,0.3)', line: 'rgba(77,64,153,0.3)', on: '#FFFFFF', text: '#D9D6E6', edge: ['#4D4099', '#8FA6D6', '#1A1633', '#0D0B1A', '#4D4099'], gloss: 'rgba(255,255,255,0.05)', glint: 'rgba(255,255,255,0.2)' },
  },
  pearlCard: {
    gradient: ['#FFFFFF', '#F0F5FF', '#FCE8FF', '#D2E3FC'], // White -> Ice Blue -> Lavender Hint -> Periwinkle
    sheen: 'rgba(255,255,255,0.8)',
    watermarkTint: 'rgba(47,107,255,0.06)',
    edgeShimmerTop: 'rgba(255,255,255,0.9)',
    edgeShimmerBottom: 'rgba(47,107,255,0.2)',
    text: {
      eyebrow: '#5F739C',
      number: '#0B1A3A',
      sparkle: '#7FDBFF',
      brand: '#2F6BFF',
      accentRule: 'rgba(47,107,255,0.2)'
    },
    dropletSvg: {
      bodyGradient: ['rgba(255,255,255,0.95)', 'rgba(255,255,255,0.1)'],
      innerShade: 'rgba(47,107,255,0.12)', // Bottom inner shadow
      highlight: 'rgba(255,255,255,0.9)' // Crisp top-left dot
    }
  },
  controls: {
    switch: {
      unselectedText: '#8FA6D6',
      selectedText: '#FFFFFF',
      selectedBg: '#2F6BFF',
      glow: 'rgba(47,107,255,0.4)'
    },
    summaryBar: { bg: '#0B1A3A', border: 'rgba(47,107,255,0.2)', text: '#FFFFFF', accent: '#7FDBFF' },
    toggles: { bg: 'rgba(22,63,166,0.2)', selectedBg: '#163FA6', text: '#8FA6D6', selectedText: '#FFFFFF', border: 'rgba(47,107,255,0.3)' },
    inputs: { bg: 'rgba(11,26,58,0.5)', border: 'rgba(143,166,214,0.2)', text: '#FFFFFF', placeholder: '#5F739C', focusBorder: '#2F6BFF' },
    listRows: { bg: 'rgba(11,26,58,0.3)', borderBottom: 'rgba(143,166,214,0.1)' }
  },
  lockedPane: {
    overlay: 'rgba(4,11,26,0.75)', // Glassy dark navy
    border: 'rgba(143,166,214,0.15)',
    icon: '#7FDBFF',
    textTitle: '#FFFFFF',
    textSub: '#8FA6D6',
    glow: 'rgba(127,219,255,0.15)'
  }
};
```