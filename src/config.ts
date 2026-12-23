export const APP_ID = '6844038473';
export const APP_STORE_URL = `https://apps.apple.com/fr/app/id${APP_ID}`;
export type Lang = 'fr' | 'en';
/** Sans pays dans l'adresse, l'App Store ouvre la fiche du pays du visiteur. */
export const appStoreUrl = (lang: Lang) => (lang === 'fr' ? APP_STORE_URL : `https://apps.apple.com/app/id${APP_ID}`);
export const CONTACT = 'mailto:anthony@blisscoach.app?subject=Belli';
export const LEGAL = {
  fr: { privacy: '/confidentialite/', terms: '/conditions/' },
  en: { privacy: '/privacy/', terms: '/terms/' },
} as const;

export const VERDICT_STYLE = {
  contient: { tone: 'red', icon: '!' },
  possible: { tone: 'amber', icon: '?' },
  peu: { tone: 'amber', icon: '~' },
  sans: { tone: 'green', icon: '✓' },
} as const;
