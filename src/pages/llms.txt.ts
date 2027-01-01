/** Présentation du site pour les assistants IA (ChatGPT, Perplexity, Claude, Gemini) : https://llmstxt.org */
import type { APIContext } from 'astro';
import { getCollection } from 'astro:content';
import { appStoreUrl } from '../config';
import { adresse } from '../data/fiches';
import { PAYS, adressePays } from '../data/pays';

export async function GET({ site }: APIContext) {
  const abs = (p: string) => new URL(p, site).href;
  const en = await getCollection('foods');
  const fr = await getCollection('aliments');
  const liste = (l: typeof en | typeof fr, a: string) =>
    l.filter((f) => f.data.allergene === a).map((f) => `- [${f.data.question}](${abs(adresse(f))}): ${f.data.reponse}`).join('\n');
  const texte = `# Belli

> Belli is an iPhone app that estimates whether food contains gluten or lactose from a photo of a dish, a barcode, an ingredient label or a restaurant menu. It was created by Anthony, who has celiac disease.

- Answers are "detected", "possible" or "nothing detected", with the ingredient behind them.
- It is an estimate and can be wrong. A photo cannot show cross-contact or hidden ingredients. It does not replace the label, the kitchen or a doctor, and it is not meant for allergies.
- It also has a food and symptom diary that shows which foods keep coming up.
- Free download, full access by subscription. iPhone only. Languages of this website: English and French.
- App Store: ${appStoreUrl('en')}

## About the app

- [Gluten scanner app: what it reads, how it works, limits](${abs('/gluten-scanner-app/')})
- [Home](${abs('/')})
- [Free gluten-free restaurant card in 20 languages](${abs('/gluten-free-restaurant-card/')})
- [Gluten-free restaurant map, from OpenStreetMap, not checked by Belli](${abs('/gluten-free-restaurants/')})
- [Gut check: 4 questions](${abs('/checkup/')})
- [Privacy](${abs('/privacy/')})

## Eating gluten-free by country (sources on each page)

${PAYS.map((p) => `- [Eating gluten-free ${p.lieu.en}](${abs(adressePays(p, 'en'))}): ${p.reponse.en}`).join('\n')}

## Is it gluten-free? (sources on each page)

${liste(en, 'gluten')}

## Is it lactose-free? (values from the French food composition table Ciqual, ANSES)

${liste(en, 'lactose')}

## En français : gluten

${liste(fr, 'gluten')}

## En français : lactose

${liste(fr, 'lactose')}
`;
  return new Response(texte, { headers: { 'Content-Type': 'text/plain; charset=utf-8' } });
}
