---
title: "Run the documentation locally"
---
# Run the documentation locally

The site uses Astro Starlight, not MkDocs; `mkdocs serve` is no longer the
command for this site. Install Node.js 24 and npm, as used by the documentation
CI. From the repository root in Windows PowerShell:

```powershell
Set-Location docs-site
npm.cmd ci
npm.cmd run dev
```

`npm.cmd ci` installs the documentation dependencies from the lockfile. Once
they are installed, you can start the server again with `npm.cmd run dev`
from `docs-site`. Open the URL printed by Astro, normally
`http://localhost:4321/RAG/`, and leave the terminal open. Stop the
server with Ctrl+C. If that port is in use, use the address Astro prints.

The development server permits files from `docs-site` and `docs`, where the
lesson images live. If an image reports that it is outside Vite's serving
allowlist, restart the server to pick up configuration changes.

The local documentation server does not need PostgreSQL, application servers,
a dataset or model credentials. See [documentation and project practices](../project-practices.md)
for the static build and link checks, and [official learning resources](learning-resources.md)
for the Astro documentation.
