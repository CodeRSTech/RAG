import path from 'node:path';

// Keep GitHub-readable .md links in the source while mapping them to site URLs.
export function pageSlug(page) {
  return page.replace(/(?:^|\/)(?:README|index)\.md$/i, '').replace(/\.md$/i, '');
}

export function markdownLinks() {
  return (tree, file) => {
    // Starlight renders the title from frontmatter, so do not render it twice.
    if (tree.children[0]?.type === 'heading' && tree.children[0].depth === 1) {
      tree.children.shift();
    }

    const visit = (node) => {
      if (node.type === 'link' && node.url && !/^(?:[a-z]+:|\/\/|#)/i.test(node.url)) {
        const [target, fragment = ''] = node.url.split('#', 2);
        if (/\.md$/i.test(target)) {
          const source = path.relative(path.resolve('../docs'), file.path).split(path.sep).join('/');
          const resolved = path.posix.normalize(path.posix.join(path.posix.dirname(source), target));
          node.url = `/RAG/${pageSlug(resolved)}/${fragment ? `#${fragment}` : ''}`.replace(/\/+/g, '/');
        }
      }
      for (const child of node.children || []) visit(child);
    };
    visit(tree);
  };
}
