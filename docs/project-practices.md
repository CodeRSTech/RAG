# Documentation and project practices

## Build the site locally

From the repository root in Windows PowerShell, create a Python 3.12 environment
if needed, then install the separate documentation dependencies:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-docs.txt
.\.venv\Scripts\python.exe -m mkdocs serve
```

Open the address printed by MkDocs and stop it with Ctrl+C. To check a static
build, including warnings treated as errors:

```powershell
.\.venv\Scripts\python.exe -m mkdocs build --strict
```

The generated `site` directory is local output, not source. Material provides
the site theme and navigation; mkdocstrings reads selected Python docstrings
for the [API reference](api-reference.md). Keep guides and docstrings aligned
with actual behavior. The site source is `docs`, with navigation and plugins
configured in `mkdocs.yml`.

## GitHub Pages

The GitHub Actions workflow checks both apps and builds the site on pushes and
pull requests. It publishes only a successful build from `master` or a manual
workflow dispatch on `master`. In repository settings, configure Pages to use
**GitHub Actions** as its source; publishing availability and visibility depend
on the repository and account settings. The site may be publicly accessible:
review all documentation and generated artifacts before enabling publication.
The workflow does not need provider credentials or real datasets.

An action definition is not proof of deployment. Confirm the workflow run and
Pages URL after enabling it. Source links in the walkthrough target `master`,
not necessarily the exact commit of a previously deployed build.

## Human-reviewed improvement loop

Record a concrete observation, propose a small scoped change, check relevant
behavior, and update the learning and run guides alongside the change. Review
the code, documentation, tests, data exposure, and Git status before accepting
it. CI can flag objective failures, but it does not automatically edit the
project or substitute for human review.

Agents record their own changes, decisions, checks, and known limitations in
the [agent change log](agent-changelog.md) for human review. Entries must not
claim pre-existing user work or include credentials or private data.

More autonomous agents could propose or make changes in a future experiment,
but would require an explicit decision about permissions, review, and failure
handling first. The repository-wide teaching, privacy, and engineering rules
are in `.github\copilot-instructions.md`.
