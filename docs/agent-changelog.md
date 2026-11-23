# Agent change log

This log records changes made by AI agents so a human can review their scope,
decisions, and verification. It is not a complete project release history.
Entries do not attribute pre-existing user changes to an agent and must not
contain credentials or private data.

## 2026-11-23: Beginner-friendly Module 1 charter

- Added a proposed charter that explains the existing retrieval-plus-generation
  flow in plain language, separates current functionality from the suggested
  learning sequence, and sets a no-key-compatible finish line.
- Linked the charter from the README and learning path and added it to the
  MkDocs navigation. Kept provider, LangChain, embeddings, and deployment
  choices explicitly open rather than implying they are already implemented
  or required.
- Clarified Copilot guidance to teach unfamiliar concepts progressively and
  check the relevant documentation, tests, and CI impact without blanket edits.
- Framed the audience as comfortable with programming but new to RAG and
  related web concepts; no private source material was added to the repository.
- Verification: `.venv\Scripts\python.exe -m mkdocs build --strict` passed.
  MkDocs emitted Material's upstream end-of-life advisory (May 5, 2027).

## 2026-11-23: Demo walkthrough readability

- Reorganized the server startup and address guidance in
  `docs/demo-module/01-run-and-explore.md` into expanded `???+` callouts, and
  moved optional port-conflict steps into a collapsed `???` callout.
- Corrected admonition indentation so the PowerShell example is contained in
  the callout; removed duplicate server guidance and a session-specific port
  example while retaining the durable Vite/FastAPI distinction.
- Verification: `.venv\Scripts\python.exe -m mkdocs build --strict` passed.
  The generated page contains three expanded callouts and one collapsed port
  warning, with its troubleshooting commands inside the warning.

## 2026-11-23: Material theme and authoring features

- Made the dark `slate` palette the default with a light-mode toggle, grouped
  navigation into tabs, and made the Home page the Start here section index.
- Added collapsible callouts, content tabs, and supporting Markdown extensions;
  existing learning pages were not changed.
- Updated the project-practices guide with the theme and authoring conventions.
- Verification: `.venv\Scripts\python.exe -m mkdocs build --strict` passed,
  and a Markdown render check confirmed collapsible callouts and tabs work.
  MkDocs emitted Material's upstream end-of-life advisory (May 5, 2027).

## 2026-11-23: Project foundation

- Preserved the initial full app as an independent Module 0 checkpoint, including
  its fictional catalog and optional providers. Added an explicitly no-key
  entry point that ignores provider and catalog configuration.
- Added a Material for MkDocs site and Python API reference, with guidance for
  local use, the checkpoint, project practices, and human-reviewed improvement.
- Added a GitHub Actions workflow for root and checkpoint checks, strict
  documentation builds, and Pages deployment from `master`. Updated the
  existing run and learning guides, navigation, and repository source links.
- Updated project instructions to require agent change-log entries. Future
  large datasets remain shared and are not copied into checkpoints.
- Scoped pytest discovery separately for the root app and checkpoint, so their
  same-named test modules do not collide and the checkpoint tests load its own
  backend.
- Verification: root tests passed (9), checkpoint tests passed (11), and both
  frontend builds succeeded. The checkpoint's HTTP endpoints worked in no-key
  mode even with conflicting provider and catalog environment settings. The
  strict MkDocs build, local preview, and local generated-link checks succeeded.
- The fresh checkpoint environment emitted a Starlette test-client deprecation
  warning. Dependency ranges and evolving toolchains limit long-term
  reproducibility. GitHub Pages deployment has not been run; it requires the
  changes to be committed and pushed and Pages to be configured appropriately.
