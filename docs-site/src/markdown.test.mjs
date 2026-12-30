import assert from 'node:assert/strict';
import path from 'node:path';
import test from 'node:test';
import { fileURLToPath } from 'node:url';
import { dev } from 'astro';
import { markdownLinks, pageSlug } from './markdown.mjs';

test('README files map to the existing module index routes', () => {
  assert.equal(pageSlug('index.md'), '');
  assert.equal(pageSlug('demo-module/README.md'), 'demo-module');
  assert.equal(pageSlug('demo-module/02-question-flow.md'), 'demo-module/02-question-flow');
});

test('source links retain fragments and external links are unchanged', () => {
  const tree = { children: [
    { type: 'heading', depth: 1 },
    { type: 'link', url: '02-question-flow.md#example' },
    { type: 'link', url: '../checkpoint.md' },
    { type: 'link', url: 'https://example.com/doc.md' },
  ] };
  markdownLinks()(tree, { path: path.resolve('../docs/demo-module/01-run-and-explore.md') });
  assert.deepEqual(tree.children.map((node) => node.url), [
    '/RAG/demo-module/02-question-flow/#example',
    '/RAG/checkpoint/',
    'https://example.com/doc.md',
  ]);
});

test('development server serves images from the documentation directory', { timeout: 30000 }, async () => {
  const server = await dev({
    root: new URL('../', import.meta.url),
    server: { host: '127.0.0.1', port: 0 },
    logLevel: 'silent',
  });
  try {
    const origin = `http://127.0.0.1:${server.address.port}`;
    const page = await fetch(`${origin}/RAG/module-1/05-quick-guide/`);
    assert.equal(page.status, 200);
    const html = await page.text();
    const image = html.match(/<img\b[^>]*>/g)?.find((tag) =>
      tag.includes('alt="Ask with catalog tools showing a question'),
    );
    assert.ok(image, 'quick guide screenshot is present');
    const src = image.match(/\bsrc="([^"]+)"/)?.[1]?.replaceAll('&amp;', '&');
    assert.ok(src, 'quick guide screenshot has a source URL');
    const response = await fetch(new URL(src, origin));
    assert.equal(response.status, 200);
    assert.match(response.headers.get('content-type'), /^image\//);

    const outsideFile = fileURLToPath(new URL('../../README.md', import.meta.url)).replaceAll('\\', '/');
    const outsideResponse = await fetch(`${origin}/@fs/${encodeURI(outsideFile)}`);
    assert.equal(outsideResponse.status, 403);
  } finally {
    await server.stop();
  }
});
