import { defineConfig } from 'astro/config';
import sitemap from '@astrojs/sitemap';

// Domaine pas encore choisi : SITE_URL le fixe au déploiement.
const SITE = process.env.SITE_URL || 'https://belli.app';

export default defineConfig({
  site: SITE,
  trailingSlash: 'always',
  integrations: [sitemap()],
  devToolbar: { enabled: false },
});
