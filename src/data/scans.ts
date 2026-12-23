import type { Scan } from '../components/screens/ScanScreen.astro';

/** Textes recopiés des captures de l'app du 17/12 (mode clair). */
const FR: Record<string, Scan> = {
  nems: {
    photo: '/ui/photo-nems.webp',
    tone: 'red',
    icon: '!',
    title: 'Contient du gluten',
    sub: 'À éviter pour toi',
    dish: 'Nems aux légumes',
    chips: [{ name: 'feuille de riz frite', a: 'gluten' }],
    note: 'La pâte frite contient probablement du gluten.',
  },
  tapioca: {
    photo: '/ui/photo-tapioca.webp',
    tone: 'green',
    icon: '✓',
    title: 'Rien détecté',
    sub: 'Aucun gluten trouvé',
    dish: 'Tapioca au lait de coco',
    note: 'Demande si lait de coco ou lait de vache',
    journal: true,
  },
  mijote: {
    photo: '/ui/photo-mijote.webp',
    tone: 'red',
    icon: '!',
    title: 'Gluten possible',
    sub: 'Possible : vérifie avant de manger',
    dish: 'Plat mijoté en cocotte',
    chips: [{ name: 'sauce', a: 'gluten' }],
    note: 'Demande si la sauce contient farine ou crème',
    caveat: 'Dépend de la recette ou de la cuisine (gluten).',
  },
  gratin: {
    photo: '/ui/photo-gratin.webp',
    tone: 'red',
    icon: '!',
    title: 'Contient du lactose',
    sub: 'À éviter pour toi',
    dish: 'Gratin dauphinois',
    chips: [
      { name: 'lait', a: 'lactose' },
      { name: 'crème', a: 'lactose' },
      { name: 'beurre', a: 'lactose' },
    ],
    note: 'Contient du lactose dans la crème et le beurre',
  },
};

/** Les mêmes plats pour la page anglaise, avec les textes de l'app en anglais. */
const EN: Record<string, Scan> = {
  nems: {
    ...FR.nems,
    title: 'Contains gluten',
    sub: 'Best avoided for you',
    dish: 'Fried vegetable spring rolls',
    chips: [{ name: 'fried wrapper', a: 'gluten' }],
    note: 'The fried wrapper probably contains gluten.',
  },
  tapioca: {
    ...FR.tapioca,
    title: 'Nothing detected',
    sub: 'No gluten found',
    dish: 'Coconut milk tapioca',
    note: 'Ask if it is coconut milk or cow’s milk',
  },
  gratin: {
    ...FR.gratin,
    title: 'Contains lactose',
    sub: 'Best avoided for you',
    dish: 'Potato gratin',
    chips: [
      { name: 'milk', a: 'lactose' },
      { name: 'cream', a: 'lactose' },
      { name: 'butter', a: 'lactose' },
    ],
    note: 'Contains lactose in the cream and the butter',
  },
};

export const SCANS = { fr: FR, en: EN };
