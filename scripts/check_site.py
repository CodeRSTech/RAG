"""Check local links, fragments and referenced assets in the built site."""

import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit

ROOT = Path(__file__).resolve().parent.parent / "docs-site" / "dist"
BASE = "/RAG_Tutorial/"


class Page(HTMLParser):
    """Collect IDs and local link or asset references from one HTML page."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids = set()
        self.references = []

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if attributes.get("id"):
            self.ids.add(attributes["id"])
        if tag in {"a", "link"} and attributes.get("href"):
            self.references.append(attributes["href"])
        if tag in {"img", "script", "source"} and attributes.get("src"):
            self.references.append(attributes["src"])


def check_site(root: Path, base: str = BASE) -> list[str]:
    """Return failures for missing local files or HTML fragments beneath root."""
    root = root.resolve()
    files = list(root.rglob("*.html"))
    if not files:
        return [f"{root}: no built HTML pages found"]
    pages = {}
    for file in files:
        parser = Page()
        parser.feed(file.read_text(encoding="utf-8"))
        pages[file.resolve()] = parser

    errors = []
    for source, page in pages.items():
        relative = source.relative_to(root).as_posix()
        source_url = base + (relative[:-len("index.html")] if relative.endswith("index.html") else relative)
        for reference in page.references:
            parsed = urlsplit(reference)
            if parsed.scheme or parsed.netloc:
                continue
            target_url = urlsplit(urljoin(source_url, reference))
            target_path = unquote(target_url.path)
            if not target_path.startswith(base):
                errors.append(f"{relative}: {reference}: path is outside {base}")
                continue
            target = (root / target_path[len(base):]).resolve()
            if not target.is_relative_to(root):
                errors.append(f"{relative}: {reference}: path is outside the build")
                continue
            if target.is_dir():
                target = target / "index.html"
            if not target.is_file():
                errors.append(f"{relative}: {reference}: target not found")
            elif target_url.fragment and target in pages and unquote(target_url.fragment) not in pages[target].ids:
                errors.append(f"{relative}: {reference}: fragment not found")
    return errors


if __name__ == "__main__":
    failures = check_site(ROOT)
    if failures:
        print("\n".join(failures), file=sys.stderr)
        sys.exit(1)
    print("Built site links, fragments and referenced assets are valid.")
