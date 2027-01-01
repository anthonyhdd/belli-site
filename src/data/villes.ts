/** Carte des restos sans gluten. Données : OpenStreetMap, préparées par outils/carte-restos.py. */
import donnees from './villes.json';
import type { Lang } from '../config';

/** lat, lon, nom, sorte, 1 = signalé 100 % sans gluten, rue, ville, site */
export type Lieu = [number, number, string, number, number, string, string, string];
export interface Ville { slug: string; nom: Record<Lang, string>; region: string; pays: string; lat: number; lon: number; total: number; only: number; lieux: Lieu[] }
export const { date: DATE, total: TOTAL, only: ONLY } = donnees;
export const VILLES = donnees.villes as unknown as Ville[];
/** En français, une page seulement pour les villes où on la cherche en français. */
export const VILLES_FR = VILLES.filter((v) => ['FR', 'BE', 'CH', 'LU', 'MC'].includes(v.pays) || v.slug === 'montreal');
export const CARTE: Record<Lang, string> = { fr: '/fr/restaurants-sans-gluten/', en: '/gluten-free-restaurants/' };
export const adresseVille = (v: Ville, lang: Lang) => `${CARTE[lang]}${v.slug}/`;
export const paysNom = (v: Ville, lang: Lang) => new Intl.DisplayNames([lang], { type: 'region' }).of(v.pays)!;
export const SORTES: Record<Lang, string[]> = {
  fr: ['Restaurant', 'Restauration rapide', 'Café', 'Glacier', 'Bar ou pub', 'Boulangerie, pâtisserie'],
  en: ['Restaurant', 'Fast food', 'Café', 'Ice cream', 'Bar or pub', 'Bakery'],
};
