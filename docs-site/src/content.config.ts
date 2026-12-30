import { defineCollection } from 'astro:content';
import { glob } from 'astro/loaders';
import { docsSchema } from '@astrojs/starlight/schema';
import { pageSlug } from './markdown.mjs';

export const collections = {
  docs: defineCollection({
    loader: glob({
      base: '../docs',
      pattern: '**/*.md',
      generateId: ({ entry }) => pageSlug(entry) || 'index',
    }),
    schema: docsSchema(),
  }),
};
