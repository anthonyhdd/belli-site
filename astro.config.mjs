import { defineConfig } from 'astro/config';
import sitemap from '@astrojs/sitemap';

// Domaine pas encore choisi : SITE_URL le fixe au déploiement.
const SITE = process.env.SITE_URL || 'https://scanbelli.com';

export default defineConfig({
  site: SITE,
  trailingSlash: 'always',
  integrations: [sitemap({ filter: (page) => !page.endsWith('/en/') })],
  devToolbar: { enabled: false },
});
