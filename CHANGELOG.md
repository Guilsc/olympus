# Changelog

## 2026-12-29 · Universe_OS v1.0 approval workflow

- Published each validated Grill reply in the Planning Room as its turn completes.
- Added a private review by Olympus Hermes and Apollo, with Athena covering Apollo-led work. Both reviewers must accept the same draft before the requester sees a decision card.
- Bound corrections to recorded turns. Repeated findings go to Zeus. A clarification supplies context without accepting a draft.
- Connected chat and Kanban to one decision. Changes reuse the initiative. Rejection archives the attempt and starts a linked admission.
- Added checks for missing review evidence, stale decisions, same-session rework and protection of existing files.

For upgrades, review the [dashboard callback and rollback steps](docs/team/RUNBOOKS.md) alongside the [acceptance contract](docs/team/ACCEPTANCE.md). The host supplies the authenticated dashboard.

## 2026-12-28 · Owner-initiated Olympus workflow

- Integrated the Universe feature branch with the Hermes workspace implementation. The eight canonical contracts now include applied responsibilities and examples.
- Added the Core or Olympus choice, authenticated intake, per-profile session reuse and versioned review in chat and Kanban.
- Added roster checks for the permanent Planning Room, iterative Grill discussion, native project decomposition and assignment-specific Wiki references.
- Added review paths for direct responses, files, new projects and changes to existing projects.
- Updated the offline test path, dark SVG diagrams and host integration guide. Historical checkpoints remain in Git.

### Operator migration

Provide the private knowledge endpoint as `OLYMPUS_KNOWLEDGE_MCP_URL` and review the project allowlist before deploying this public snapshot. No private endpoints, tokens, session databases or generated client work should be copied into Git. Follow the [operator guide](docs/team/RUNBOOKS.md).
