import type { CollectionEntry } from 'astro:content';
import type { Lang } from '../config';

export type Fiche = CollectionEntry<'aliments'> | CollectionEntry<'foods'>;
type Allergene = Fiche['data']['allergene'];

export const RUBRIQUE: Record<Lang, Record<Allergene, string>> = {
  fr: { gluten: '/gluten/', lactose: '/lactose/' },
  en: { gluten: '/is-it-gluten-free/', lactose: '/is-it-lactose-free/' },
};
export const nomFiche = (id: string) => id.split('/').slice(1).join('/');
export const adresse = (f: Fiche): string =>
  `${RUBRIQUE[f.collection === 'foods' ? 'en' : 'fr'][f.data.allergene]}${nomFiche(f.id)}/`;
