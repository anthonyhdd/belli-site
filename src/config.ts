export const APP_ID = '6844038473';
export const APP_STORE_URL = `https://apps.apple.com/fr/app/id${APP_ID}`;
export const LEGAL = {
  privacy: 'https://bliss-coach.com/belli/privacy/',
  terms: 'https://bliss-coach.com/belli/terms/',
  contact: 'mailto:anthony@blisscoach.app?subject=Belli',
};

export const VERDICT_STYLE = {
  contient: { tone: 'red', icon: '!' },
  possible: { tone: 'amber', icon: '?' },
  peu: { tone: 'amber', icon: '~' },
  sans: { tone: 'green', icon: '✓' },
} as const;
