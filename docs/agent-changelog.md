---
title: "Agent change log"
---
# Agent change log

This log records changes made by AI agents so a human can review their scope,
decisions, and verification. It is not a complete project release history.
Entries do not attribute pre-existing user edits to agents and must not
contain credentials or private data.

## 2026-12-30: Track the Astro site

- Added the existing Astro site source and npm lockfile to Git. Generated site
  files and dependencies remain ignored; the unrelated Module 1 checkpoint
  Gemini files were left untracked.
- Verification: documentation Markdown tests and the production build passed.
  The build reported a large-chunk warning.

## 2026-12-30: Refresh Module 1 and rename Pages paths

- Refreshed the independent Module 1 checkpoint with the current Gemini
  adapter, route handling, frontend, dependencies, and offline tests. Preserved
  its separate database and environment setup; Module 0 remains unchanged.
- Updated provider lessons and the documentation site's base and source links
  for the `RAG` repository name. The site source and the checkpoint's new
  Gemini files must be added to Git before they can be published.
- Verification: 54 checkpoint backend tests, checkpoint frontend build,
  documentation build and Markdown tests, tutorial navigation, and built-site
  link checks passed. No provider requests were made. The Pages URL redirected
  to a custom domain and returned 404; the latest remote documentation job
  failed because its npm cache dependency path was unavailable. Publication
  and live provider access remain unverified.

## 2026-12-30: Serve documentation images locally

- Allowed the documentation development server to serve files from the
  separate `docs` directory as well as `docs-site`, without disabling Vite's
  filesystem restrictions. Added an HTTP regression test for the quick-guide
  screenshot and documented the restart needed after configuration changes.
- Verification: the new test reproduced HTTP 500 before the fix and passed
  after it; documentation build, Markdown tests, tutorial navigation and
  built-site links passed.

## 2026-12-30: Illustrate the tool question

- Reframed the root-app quick-guide walkthrough around trying a question,
  included the user-provided screenshot and model name, and described the
  subsequent steps in provider-neutral language.
- Verification: documentation build, Markdown tests, tutorial navigation and
  built-site links passed; no model requests were made.

## 2026-12-30: Explain Gemini tool questions

- Added a root-app Gemini request-flow walkthrough to the Module 1 quick guide,
  including the three catalog tools, an illustrative statistics exchange,
  source limitations and a local-only statistics check.
- Clarified that the guide's POST examples use the selected provider and can
  send catalog information to a hosted model. Verification: documentation
  build, Markdown tests, tutorial navigation and built-site links passed; no
  provider requests were made.

## 2026-12-30: Quick-guide provider table

- Made the root Module 1 `.env` instructions easier to scan and added a table
  of implemented provider values and unimplemented alternatives, with guide
  links and a reminder about hosted data sharing and costs.
- Verification: documentation build, Markdown tests, tutorial navigation,
  and built-site link checks passed. No provider requests were made.

## 2026-12-30: Gemini and provider choices

- The previous agent's migrated work added a root-app Gemini Developer API
  adapter for both answer routes, with bounded catalog tools, safe errors,
  explicit key/model settings, offline tests, and setup guidance. Azure
  implementation behavior and the frozen checkpoints were left unchanged.
- Added reserved, clearly unsupported OpenAI, Anthropic, Groq and OpenRouter
  key placeholders. Put a provider-choice overview before the provider guides
  in site navigation and linked to official setup pages for future options.
- Verification: 54 offline backend tests, dependency consistency, frontend
  build, documentation Markdown tests and build, tutorial navigation, script
  tests, and built-site links passed. The documentation build still reports a
  large-chunk warning. Gemini SDK construction and tool binding were checked
  locally with a fake key; live provider access and answer quality were not
  tested. No catalog data was sent to a provider.

## 2026-12-30: Azure deployment configuration guidance

- Expanded the shared Azure guide with steps to find the deployment name and
  a compatible chat-completions API version, while distinguishing these from
  model labels and generic Foundry endpoints.
- Linked the Module 1 `.env` recipe to that guidance and warned that the
  template API version is only an example and `/api/catalog` does not verify a
  live Azure connection.
- Verification: documentation Markdown tests (2) and Module 0/1 lesson-order
  check passed. A site build was not run to avoid changing the pre-existing
  untracked `docs-site/` directory. No credentials were added; live Azure was
  not tested.

## 2026-12-29: Shared how-to guides

- Added a How-to Guides sidebar with shared Azure, Ollama, local Astro server
  and official learning-resource pages. The existing provider comparison keeps
  its URL and appears in the new group.
- Moved module-specific provider settings into the Module 0 and Module 1
  lessons, preserving their different entry points and local configurations.
  The root run guide now links to Module 1 instead of duplicating its recipe.
- Added local documentation-server commands to the README and reconciled the
  project-practices page. Retained the earlier Azure-section anchor for links.
- Verification: documentation build, Markdown tests, navigation tests and
  built-site links passed; the local Astro home and new guide URLs returned
  HTTP 200. Official resource destinations were checked. The build still
  reports a large-chunk warning; browser rendering and live model providers
  were not tested.

## 2026-12-29: Module 1 setup and quick guide

- Made the PostgreSQL and `DATABASE_URL` prerequisites explicit before the
  import, including Windows service, `psql`, local configuration and connection
  troubleshooting. Clarified the placeholders in `.env.example`.
- Added a final no-key Module 1 quick guide, linked it in the lesson sequence
  and site navigation, and added the general quick-guide rule to the Copilot
  instructions. Optional provider setup remains in its existing guidance.
- Verification: imported 200 lines into a fresh user-created local database;
  checked catalog, search, stats, both answer routes, frontend and proxy over
  HTTP in local mode. The offline backend tests and frontend build passed.
  Documentation build, navigation, Markdown and built-site link checks passed.
  The documentation build still reports a large-chunk warning; browser rendering
  and optional hosted providers were not checked.

## 2026-12-29: Starlight documentation migration

- Replaced MkDocs with an Astro Starlight site, keeping the lesson files,
  stage-specific source links, module order, existing page routes, and
  GitHub Pages deployment. Converted collapsible sections to HTML details and
  bundled Mermaid locally rather than loading it from a CDN.
- Added a shared sidebar manifest, Markdown-to-site link mapping, built-site
  link and asset checks, and focused tests. Updated the local documentation
  guide and CI; the pre-existing Module 1 work was retained.
- Verification: clean npm installation, static build, navigation checks, and
  local HTTP preview. The build warns about a large JavaScript chunk. Mermaid
  appearance and GitHub Pages deployment were not checked in a browser.
  Module 0's first lesson still has the pre-existing Ollama title despite its
  extractive-mode content; its intended title remains a user decision.

## 2026-12-29: Human-readable Copilot instructions

- Reorganized `.github/copilot-instructions.md` into shorter sections and
  tables, using plain-language examples for tutorial flow, code comments, and
  multi-line docstrings.
- Grounded the Module 0 / Module 1 comparison in their current source code.
  No application behavior or learner-site navigation changed.
- Verification: checked the examples against both checkpoint sources; the
  Starlight site build, scoped whitespace check, and Markdown fence checks
  passed. The site build reported a Vite chunk-size warning.

## Module 1: PostgreSQL-first catalog and walkthrough

- Unified root catalog routes and tool lookups on required PostgreSQL, with
  startup validation, bounded full-text search, an empty-catalog state, and
  explicit rejection of the removed sale filter. The historical Module 0
  checkpoint was not changed.
- Added Module 1 lessons and an independent source checkpoint; updated root
  setup, historical run instructions, navigation checks, and CI. The checkpoint
  contains no dataset or database and uses an external JSONL path.
- Verification: root and Module 1 checkpoint each passed 33 offline backend
  tests and frontend builds; the Module 0 checkpoint passed 11 tests. Strict
  MkDocs, both navigation checks, and six navigation-check tests passed.
  The first 200 hardware lines were streamed and normalized without printing
  records. No live PostgreSQL server was available on the checked local port;
  real ingestion, startup, SQL behavior, and live Azure remain unverified.
- Existing user changes, including the Module 0 lesson title discrepancy and
  pre-existing run-guide whitespace, were retained.

## 2026-12-06: Bounded PostgreSQL and tool-calling Module 1 path

- Added line-by-line JSONL normalization and a batch-upsert loader with a
  200-line default, explicit `--limit 0` streaming, malformed-line summaries,
  and PostgreSQL search/filter indexes.
- Added optional PostgreSQL query and stats routes, plus a LangChain Azure
  chat tool loop capped at three calls. The no-Azure path stays deterministic
  and local; existing routes and the frozen Module 0 checkpoint are unchanged.
- Added bounded source text, parameterized SQL, mocked database/model tests,
  and UI entry points. Updated the run guide, provider guidance, Module 1
  charter, learning path, home page, and environment template. The guide
  distinguishes Azure OpenAI-compatible chat from Foundry Agent Service.
- Verification: 26 root pytest tests passed, the frontend production build
  passed, strict MkDocs and Module 0 navigation checks passed, and all five
  tutorial-check tests passed. Loader CLI help was checked. No PostgreSQL
  server, Azure deployment, or full dataset import was used.
- Known worktree note: `git diff --check` still reports trailing whitespace
  in pre-existing user edits to `docs/how-to-run.md`; those lines were not
  reformatted as part of this feature.

## 2026-11-25: Stage-aware tutorial maintenance

- Removed the generated Python and frontend references and their build tooling;
  source comments remain, and the lessons retain relevant HTTP explanations.
- Linked Module 0's matching source examples to its original checkpoint commit,
  distinguished the checkpoint's no-key and configurable entry points, and
  documented that the first lesson still uses root-app commands.
- Added scoped session-start and session-end review guidance, strict anchor
  checks, and a read-only check of Module 0 lesson order with focused tests.
  The checks do not infer whether a title matches its intended subject.
- Verification: strict MkDocs build and navigation tests passed in a fresh
  documentation-only Python environment; eight distinct checkpoint source
  targets exist at the linked commit, and two checkpoint no-key/extractive
  tests passed. The first lesson's Ollama title and extractive-mode content
  remain an unresolved user decision; the lesson was not changed.

## 2026-11-25: Application documentation and references

- Documented meaningful root backend interfaces and route flows, plus frontend
  types, components, request handling, and bootstrap without changing runtime
  logic. Expanded the source-backed backend reference and HTTP route overview.
- Added a TypeDoc frontend reference to the MkDocs build. The mkdocstrings
  TypeScript handler was tested first but could not find npm's `.cmd` TypeDoc
  executable on Windows; the separate TypeDoc site is the approved fallback.
- Strengthened Copilot documentation guidance and added targeted source and
  generated-reference checks to the documentation CI job. These checks do
  not replace a human review for correctness or completeness.
- Verification: root backend tests, frontend build, strict MkDocs build, and
  documentation checks passed, including a clean documentation-only Python
  environment. No model provider or real dataset was contacted.

## 2026-11-25: Mermaid diagram support

- Configured Material's Mermaid fence so triple-backtick `mermaid` blocks
  render as diagrams, including inside existing callouts.
- Added an authoring example and documented the browser-side CDN dependency
  and the limits of a strict site build.

## 2026-11-25: TF-IDF terminology page

- Completed the TF-IDF glossary page with a small illustrative catalog example,
  the distinction between term frequency and inverse document frequency, and
  the app's local retrieval flow and limitations.
- Added the page to the Reference navigation and corrected the Home-page link
  so it resolves to the new glossary page. No application behavior changed.
- Verification: `.venv\Scripts\python.exe -m mkdocs build --strict` passed,
  and whitespace checks passed for the changed documentation files. A
  repository-wide whitespace check still reports trailing spaces in the
  pre-existing edits to `docs/how-to-run.md`; those were left unchanged.

## 2026-11-23: Module 1 learning path foundation

- Aligned the learning path and Module 0 transition with the existing
  Azure-first, no-key-compatible Module 1 charter instead of presenting
  embeddings or LangChain as prerequisites.
- Added a proposed lesson sequence with prerequisites, concrete checks,
  optional hosted use, evidence limitations, and tentative later outcomes.
  The lessons remain a blueprint; application behavior was not changed.
- Verification: `.venv\Scripts\python.exe -m mkdocs build --strict` and
  `git diff --check` passed; generated Module 1 links and new section anchors
  were checked. No live provider calls were made.

## 2026-11-23: Tutorial article writing standard

- Added Copilot guidance for outcome-first, progressive, example-led tutorials
  with small learner checks, inspired by the user's named learning sites.
- Kept the standard focused on teaching practices rather than copying another
  site's content or promising interactive features the project does not have.
- Verification: `.venv\Scripts\python.exe -m mkdocs build --strict` and
  `git diff --check` passed.

## 2026-11-23: Copilot suggestion inbox

- Added root `copilot-thinks.md` for optional project and portfolio ideas,
  separate from the learner-facing MkDocs site.
- Added a proposed structure for keeping future modules small and
  checkpoint-driven, with explicit prerequisites and out-of-scope topics.
- Captured a candidate progression from an Azure-backed product
  recommendation toward a multi-turn ecommerce conversation and bounded
  catalog actions; these later modules remain proposals.
- Added Copilot guidance to keep unsolicited recommendations in that file,
  clearly marked as proposals, and not implement them without a request.
- Recorded the documentation and portfolio suggestions already discussed;
  no application behavior changed.
- Verification: `.venv\Scripts\python.exe -m mkdocs build --strict` passed.
  The root suggestions file remains outside the learner-facing site navigation.

## 2026-11-23: Azure-first learning direction

- Updated the proposed Module 1 charter to explain Ollama at a beginner level
  and focus the first hosted exercise on an optional Azure-backed product
  recommendation over fictional catalog data.
- Clarified local-versus-hosted model behavior, privacy and possible cost, and
  preserved the no-key learning path. Later chatbot modules remain proposals.
- Verification: `.venv\Scripts\python.exe -m mkdocs build --strict` passed,
  and the updated charter returned HTTP 200 from local `mkdocs serve`.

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