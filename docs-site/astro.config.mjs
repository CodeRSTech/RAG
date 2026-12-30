import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { defineConfig } from 'astro/config';
import { unified } from '@astrojs/markdown-remark';
import starlight from '@astrojs/starlight';
import mermaid from 'astro-mermaid';
import { markdownLinks, pageSlug } from './src/markdown.mjs';

const navigation = JSON.parse(readFileSync(new URL('./navigation.json', import.meta.url), 'utf8'));

export default defineConfig({
  site: 'https://coderstech.github.io',
  base: '/RAG',
  vite: {
    server: {
      fs: {
        // The documentation sources and their images live outside the site root.
        allow: [fileURLToPath(new URL('.', import.meta.url)), fileURLToPath(new URL('../docs/', import.meta.url))],
      },
    },
  },
  markdown: {
    processor: unified({ remarkPlugins: [markdownLinks] }),
  },
  integrations: [
    mermaid({ enableLog: false }),
    starlight({
      title: 'Product RAG Tutorial',
      pagination: false,
      social: [{ icon: 'github', label: 'GitHub', href: 'https://github.com/CodeRSTech/RAG' }],
      markdown: { processedDirs: ['../docs'] },
      sidebar: navigation.map((group) => ({
        label: group.label,
        items: group.items.map(({ label, page }) => ({ label, slug: pageSlug(page) })),
      })),
    }),
  ],
});
