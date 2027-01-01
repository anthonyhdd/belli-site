/** Carte des restos sans gluten. Données : OpenStreetMap et le site de chaque resto, préparées par outils/carte-restos.py. */
import donnees from './villes.json';
import type { Lang } from '../config';

/** lat, lon, nom, sorte, 1 = signalé 100 % sans gluten, rue, ville, site, photo, cuisines, drapeaux, téléphone, horaires */
export type Lieu = [number, number, string, number, number, string, string, string, string, number[], number, string, number | string];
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
/** Même ordre que CUISINES dans outils/carte-restos.py. */
export const CUISINES: Record<Lang, string[]> = {
  en: ['Pizza', 'Burgers', 'Italian', 'Coffee', 'Local food', 'Sandwiches', 'American', 'Breakfast', 'Salads', 'Vietnamese', 'Mexican', 'Indian', 'Ice cream', 'Asian', 'Seafood', 'Cakes', 'International', 'Pasta', 'Mediterranean', 'Chicken', 'Desserts', 'French', 'Brunch', 'Thai', 'Japanese', 'Sushi', 'Chinese', 'Juices', 'Steakhouse', 'Fish and chips', 'Tea', 'Kebab', 'Pancakes', 'Pastries', 'Soups', 'Greek', 'Crêpes', 'Barbecue', 'Spanish', 'Tapas', 'Korean', 'Lebanese', 'Vegan', 'Bagels', 'Donuts', 'Ramen', 'Noodles', 'Middle Eastern', 'German', 'British', 'Turkish', 'Ethiopian', 'Tacos', 'Bakery', 'Poke', 'Arepas'],
  fr: ['Pizza', 'Burgers', 'Italien', 'Café', 'Cuisine locale', 'Sandwichs', 'Américain', 'Petit déjeuner', 'Salades', 'Vietnamien', 'Mexicain', 'Indien', 'Glaces', 'Asiatique', 'Poisson', 'Gâteaux', 'International', 'Pâtes', 'Méditerranéen', 'Poulet', 'Desserts', 'Français', 'Brunch', 'Thaï', 'Japonais', 'Sushis', 'Chinois', 'Jus', 'Grill', 'Fish and chips', 'Thé', 'Kebab', 'Pancakes', 'Pâtisserie', 'Soupes', 'Grec', 'Crêpes', 'Barbecue', 'Espagnol', 'Tapas', 'Coréen', 'Libanais', 'Vegan', 'Bagels', 'Donuts', 'Ramen', 'Nouilles', 'Moyen-Orient', 'Allemand', 'Britannique', 'Turc', 'Éthiopien', 'Tacos', 'Boulangerie', 'Poke', 'Arepas'],
};
/** « Italien · Pizza », ou la sorte d'adresse à défaut. */
export const genre = (l: Lieu, lang: Lang) => l[9].slice(0, 2).map((c) => CUISINES[lang][c]).join(' · ') || SORTES[lang][l[3]];
