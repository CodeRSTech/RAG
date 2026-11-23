# Agent change log

This log records changes made by AI agents so a human can review their scope,
decisions, and verification. It is not a complete project release history.
Entries do not attribute pre-existing user changes to an agent and must not
contain credentials or private data.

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
