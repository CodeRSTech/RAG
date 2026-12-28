"""Check lesson navigation without modifying tutorial files."""

import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

from mkdocs.config import load_config

ROOT = Path(__file__).resolve().parent.parent
LINK = r"\[[^\]]+\]\(([^)]+)\)"


def check_sequence(docs_dir: Path, pages: list[str], module: str = "Module 0") -> list[str]:
    """Compare lesson links to the ordered module pages in MkDocs navigation."""
    errors = []
    if len(pages) < 2:
        return [f"{module} navigation must contain an overview and at least one lesson."]
    if len(set(pages)) != len(pages):
        errors.append(f"{module} navigation contains duplicate pages.")
    overview = docs_dir / pages[0]
    if not overview.is_file():
        errors.append(f"{pages[0]}: page does not exist")
    for i, page in enumerate(pages[1:], start=1):
        path = docs_dir / page
        if not path.is_file():
            errors.append(f"{page}: page does not exist")
            continue
        lines = path.read_text(encoding="utf-8").splitlines()
        nav = next((line for line in lines if "[Module index]" in line), "")
        expected = {
            "Module index": overview,
            "Previous": docs_dir / pages[i - 1] if i > 1 else None,
            "Next": docs_dir / pages[i + 1] if i + 1 < len(pages) else None,
        }
        for label, target in expected.items():
            pattern = rf"\[{label}\]\(([^)]+)\)" if label == "Module index" else rf"\b{label}:\s*{LINK}"
            matches = re.findall(pattern, nav)
            if target is None:
                if matches:
                    errors.append(f"{page}: unexpected {label} link")
                continue
            if len(matches) != 1:
                errors.append(f"{page}: expected one {label} link")
                continue
            parsed = urlsplit(matches[0])
            actual = (path.parent / unquote(parsed.path)).resolve()
            if parsed.scheme or parsed.netloc or parsed.query or parsed.fragment or actual != target.resolve():
                errors.append(f"{page}: {label} link should target {target.relative_to(docs_dir).as_posix()}")
    return errors


def main() -> int:
    """Load both configured walkthroughs and print actionable failures."""
    config = load_config(config_file=str(ROOT / "mkdocs.yml"))
    errors = []
    for module in ("Module 0", "Module 1"):
        name = f"{module} walkthrough"
        groups = [entry[name] for entry in config.nav
                  if isinstance(entry, dict) and name in entry]
        if len(groups) != 1:
            errors.append(f"Expected exactly one {name} navigation group.")
            continue
        try:
            pages = [next(iter(item.values())) for item in groups[0]]
        except (AttributeError, StopIteration, TypeError):
            errors.append(f"{module} navigation must contain named page entries.")
            continue
        if any(not isinstance(page, str) for page in pages):
            errors.append(f"{module} navigation targets must be page paths.")
            continue
        errors.extend(check_sequence(Path(config.docs_dir), pages, module))
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print("Module 0 and Module 1 lesson navigation matches the configured order.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
