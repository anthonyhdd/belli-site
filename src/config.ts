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

export const PRODUCT_HUNT_URL = 'https://www.producthunt.com/products/belli-2?launch=belli-2';
/** Identifiant de mesure Google Analytics 4 (public par nature). Vide = aucune mesure, aucun bandeau. */
export const GA_ID: string = 'G-7Z5E395NVQ';
