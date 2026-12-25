import { defineCollection, z } from 'astro:content';
import { glob } from 'astro/loaders';

/**
 * Une page aliment = une question Google (« X contient-il du gluten / du lactose ? »).
 * Chaque fait affiché doit avoir sa source dans `sources`.
 */
const champs = z.object({
    aliment: z.string(), // « Sauce soja »
    question: z.string(), // H1, la requête telle qu'on la tape
    description: z.string().max(165),
    allergene: z.enum(['gluten', 'lactose']),
    // contient | possible | sans (naturellement) | peu (traces / très faible)
    verdict: z.enum(['contient', 'possible', 'sans', 'peu']),
    verdictLabel: z.string(), // texte de la pastille, en capitales comme dans l'app
    reponse: z.string(), // 1–2 phrases : la réponse directe (extrait Google)
    chiffre: z
      .object({ valeur: z.string(), legende: z.string() })
      .optional(),
    faits: z.array(z.string()).min(3),
    pieges: z.array(z.object({ nom: z.string(), detail: z.string() })).default([]),
    alternatives: z.array(z.object({ nom: z.string(), detail: z.string() })).default([]),
    resto: z.string().optional(),
    faq: z.array(z.object({ q: z.string(), r: z.string() })).default([]),
    sources: z.array(z.object({ titre: z.string(), url: z.string().url() })).min(1),
    lies: z.array(z.string()).default([]), // slugs d'autres pages (« gluten/biere »)
    publie: z.coerce.date(),
    misAJour: z.coerce.date().optional(),
    paire: z.string().optional(), // pages anglaises : l'id de la page française équivalente
});

const aliments = defineCollection({ loader: glob({ pattern: '**/*.md', base: './src/content/aliments' }), schema: champs });
/** Les mêmes questions en anglais (« Are oats gluten-free? »). */
const foods = defineCollection({ loader: glob({ pattern: '**/*.md', base: './src/content/foods' }), schema: champs });

export const collections = { aliments, foods };
