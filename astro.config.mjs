import { readdirSync, readFileSync } from 'node:fs';
import { defineConfig } from 'astro/config';
import sitemap from '@astrojs/sitemap';

const SITE = process.env.SITE_URL || 'https://scanbelli.com';

// Date de mise à jour et version dans l'autre langue de chaque fiche, pour le plan du site.
const lire = (dossier) =>
  readdirSync(`src/content/${dossier}`, { recursive: true })
    .filter((f) => f.endsWith('.md'))
    .map((f) => {
      const t = readFileSync(`src/content/${dossier}/${f}`, 'utf8');
      const champ = (n) => t.match(new RegExp(`^${n}: *"?([^"\\n]+)"?`, 'm'))?.[1].trim();
      const id = f.replace(/\\/g, '/').replace(/\.md$/, '');
      return { id, date: champ('misAJour') ?? champ('publie'), paire: champ('paire') };
    });
const adresseEn = (id) => `/is-it-${id.replace('/', '-free/')}/`;
const infos = new Map();
const fr = lire('aliments');
const en = lire('foods');
for (const f of fr) infos.set(`/${f.id}/`, { date: f.date, links: undefined });
for (const f of en) {
  const paire = f.paire && infos.get(`/${f.paire}/`);
  const links = paire && [
    { lang: 'fr', url: `${SITE}/${f.paire}/` },
    { lang: 'en', url: SITE + adresseEn(f.id) },
    { lang: 'x-default', url: SITE + adresseEn(f.id) },
  ];
  if (paire) paire.links = links;
  infos.set(adresseEn(f.id), { date: f.date, links });
}

for (const p of JSON.parse(readFileSync('src/data/pays.json', 'utf8'))) {
  const [f, e] = [`/fr/sans-gluten/${p.slug.fr}/`, `/gluten-free-travel/${p.slug.en}/`];
  const links = [{ lang: 'fr', url: SITE + f }, { lang: 'en', url: SITE + e }, { lang: 'x-default', url: SITE + e }];
  for (const u of [f, e]) infos.set(u, { date: p.publie, links });
}

export default defineConfig({
  site: SITE,
  trailingSlash: 'always',
  integrations: [
    sitemap({
      filter: (page) => !page.endsWith('/en/') && !page.includes('/404'),
      serialize(item) {
        const i = infos.get(new URL(item.url).pathname);
        if (i?.date) item.lastmod = new Date(i.date).toISOString();
        if (i?.links) item.links = i.links;
        return item;
      },
    }),
  ],
  devToolbar: { enabled: false },
});
