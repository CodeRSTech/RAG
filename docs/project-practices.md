---
title: "Documentation and project practices"
---
# Documentation and project practices

## Build the site locally

Follow [Run the documentation locally](how-to-guides/documentation-server.md)
to install the separate documentation dependencies and start Astro. For the
checks, create the Python 3.12 environment if it does not already exist. From
the project root, build the static site and check the tutorial order:

```powershell
if (-not (Test-Path .venv)) { py -3.12 -m venv .venv }
Set-Location docs-site
npm.cmd run build
npm.cmd test
Set-Location ..
.\.venv\Scripts\python.exe scripts\check_site.py
.\.venv\Scripts\python.exe scripts\check_tutorial.py
.\.venv\Scripts\python.exe -m unittest discover -s scripts -p "test_*.py"
```

`docs` holds the Markdown source; `docs-site\navigation.json` defines the
sidebar order. Astro Starlight builds the site into `docs-site\dist`, which is
local output, not source. The build does not require the application, a model
provider, or a dataset.

`check_site.py` checks built internal links, anchors, and referenced assets.
`check_tutorial.py` checks both modules' previous/next targets against the sidebar order; it does not
require link labels to equal page headings. Neither check can
decide whether a heading, screenshot, or explanation conveys the intended
meaning. Review those manually.

## Theme and Markdown features

Starlight provides a light/dark theme switch, a sidebar, search in the built
site, and copy buttons for code. The lessons retain their own previous/next
links instead of adding a second set in the footer. Each Markdown page has a
`title` in frontmatter followed by its normal Markdown heading; update both
together when renaming a page. Relative links to other Markdown files are
converted to site URLs during the build.

```text
---
title: "Example"
---
# Example

<details>
<summary>More detail</summary>

Readers can expand this section.

</details>
```

Use `<details open>` when the section should start expanded. Starlight also
supports [asides](https://starlight.astro.build/guides/authoring-content/#asides)
for non-collapsible notes and warnings.

### Mermaid diagrams

Mermaid diagrams use a fenced block:

````text
```mermaid
flowchart LR
    A[Question] --> B[Search] --> C[Product sources]
```
````

The build bundles Mermaid locally, and the reader's browser renders diagrams
with JavaScript. A build alone does not validate their appearance; inspect the
page after changing a diagram.

## GitHub Pages

The GitHub Actions workflow checks the root app and both checkpoints, and
builds the site on pushes and pull requests. It publishes only a successful build from `master` or a manual
workflow dispatch on `master`. In repository settings, configure Pages to use
**GitHub Actions** as its source; publishing availability and visibility depend
on the repository and account settings. The site may be publicly accessible:
review all documentation and generated artifacts before enabling publication.
The workflow does not need provider credentials or real datasets.

An action definition is not proof of deployment. Confirm the workflow run and
Pages URL after enabling it. The site base is `/RAG/` after the repository
rename; GitHub may redirect the Pages URL to an account's configured custom
domain. Module 0 source links target the checkpoint's
original commit; other pages can describe the evolving root app or proposals.

## Human-reviewed improvement loop

Record a concrete observation, propose a small scoped change, check relevant
behavior, and update the learning and run guides alongside the change. Review
the code, documentation, tests, data exposure, and Git status before accepting
it. CI can flag objective failures, but it does not automatically edit the
project or substitute for human review.

At the start of a task, inspect the worktree and the relevant lesson order,
titles, links, stage, and source version. At the end, revisit the affected
navigation, examples, screenshots, commands, source links, and stage
boundaries, then run relevant checks and report unresolved mismatches. Ask
before interpreting or changing an ambiguous user-authored title. Historical
lessons should continue to describe their matching checkpoint or source
version; a current-root run guide can change with the application. For a future
stage, establish its matching source version or checkpoint when it exists,
not before.

Agents record their own changes, decisions, checks, and known limitations in
the [agent change log](agent-changelog.md) for human review. Entries must not
claim pre-existing user work or include credentials or private data.

More autonomous agents could propose or make changes in a future experiment,
but would require an explicit decision about permissions, review, and failure
handling first. The repository-wide teaching, privacy, and engineering rules
are in `.github\copilot-instructions.md`.
