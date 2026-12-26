/** Guides « manger sans gluten au Japon… ». Chaque fait vient d'une page lue, citée dans `sources`. */
import donnees from './pays.json';
import type { Lang } from '../config';

type Bi = Record<Lang, string>;
export interface Pays {
  id: string;
  /** Langue de la carte resto (src/data/cartes.json). */
  carte: string;
  slug: Bi;
  nom: Bi;
  /** « au Japon », « in Japan ». */
  lieu: Bi;
  description: Bi;
  reponse: Bi;
  /** Nom local affiché à côté du nom traduit ; `src` = numéro dans `sources`, à partir de 1. */
  pieges: { local: string; nom: Bi; detail: Bi; src: number }[];
  options: { local: string; nom: Bi; detail: Bi; src: number }[];
  etiquettes: { texte: Bi; src: number }[];
  association?: { nom: string; url: string; texte: Bi };
  mots: { local: string; sens: Bi }[];
  sources: { titre: string; url: string }[];
  publie: string;
}
export const PAYS = donnees as Pays[];
export const RUBRIQUE_PAYS: Bi = { fr: '/fr/sans-gluten/', en: '/gluten-free-travel/' };
export const adressePays = (p: Pays, lang: Lang) => `${RUBRIQUE_PAYS[lang]}${p.slug[lang]}/`;
