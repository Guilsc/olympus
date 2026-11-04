# Olympus v1.2 implementation checkpoint

## Current boundary

Branch: `feat/olympus-universe-v1.2`. Base: `4f73b97`. Canonical comparison reference: `origin/main` at `32d71ba4e5aea5cc84204dc3d90351c111ff46d8`. No main merge/push, production deployment or service restart is authorized by this checkpoint.

| Block | Status | Evidence / remaining gate |
| --- | --- | --- |
| OLY-00 | DONE, local baseline and source installation | Five source/manifest hashes and four new-document link sets validated; all 45 pre-existing tracked-file hashes preserved; credential-pattern scan found no matches; live baseline and both investigations complete; scoped file-tool write/read/removal passed |
| OLY-01 | DONE, versioned host contract and parser | Canonical companion/schema and immutable runtime envelope implemented; 3 focused offline contract tests pass; exact legacy schemas and pre-existing file bytes preserved; no model calls |
| OLY-02 | BLOCKED at activation | No named profiles provisioned. Advanced Delegation requires >=0.22.5; installed 0.22.2. Production upgrade/recreation requires specific approval |
| OLY-03 | NOT STARTED | Host capability grants and enforcement not implemented |
| OLY-04 | NOT STARTED | Governed dispatch, profile delegation and model handoff not implemented |
| OLY-05 | NOT STARTED | Mission ledger and Planning Room persistence not implemented |
| OLY-06 | NOT STARTED | Native Kanban intake and Telegram profile routing not activated |
| OLY-07 | NOT STARTED | End-to-end/resilience/backup-restore acceptance not run |

Sources: [baseline and gaps](AS_IS_GAP_REPORT.md), [decision draft](IMPLEMENTATION_ADRS.md), [supplied runbook](../universe/v1.2/HERMES_DESKTOP_EXECUTION_PLAN_v1.2.md), [source manifest](../universe/v1.2/INSTALLATION_MANIFEST.json).

## Completed minimal checks

- Source package: ZIP CRC, safe paths, five source/target hashes, UTF-8 and DOCX readability/media preservation passed.
- Offline repository baseline: four canonical integrity tests passed against this checkout. No model call was made.
- Native config check/selected JSON reads passed. No full environment or credentials displayed.
- Safe-root repair: only `/opt/workspace/olympus` added; actual `write_file` write, exact readback, exact-path removal and absence check passed. No chmod/chown or terminal-protection change.
- Read-only upgrade assessment: native plan says Docker install cannot update in place and identifies gateway/dashboard as affected active services. Native update check exits 2 with Docker refusal. Nothing pulled/restarted; no compatible replacement image yet selected/tested.

## Changes and preservation

New files are restricted to `docs/universe/v1.2/` and `docs/v1.2/`. All earlier role definitions, historical validation records and 43 pre-existing line-ending changes remain outside this change. The source DOCX remains intact. No plugins installed, profiles created, tasks/cards changed, provider credentials redistributed or Telegram calls made.

Outside Git, the supported native CLI persisted the explicitly authorized safe-root key in the default runtime environment file; its exact readback and actual file-tool behavior are verified. Two read-only subagents completed; reuse their findings instead of spawning replacements. Full scratch checkpoint and pre-existing file hashes remain under `/opt/hermes-state/cache/scratch/olympus-v12-source-review/`.

## Milestone plan: not yet executed

1. Finish OLY-00 document-only validation and narrow commit; record the resulting commit in the next checkpoint entry. Do not stage unrelated line-ending changes.
2. For OLY-01, implement the versioned execution contract beside the preserved legacy schemas, reconcile relevant canonical upstream changes, review the diff and run only affected offline schema/contract checks. No provider calls.
3. Before OLY-02 activation, obtain specific approval for a tested Docker upgrade/maintenance window, or record an explicitly accepted alternative that meets the required owner-routing boundary. Do not install an incompatible delegation plugin.
4. Provision profiles using actual installed CLI schemas, isolated credentials/memory and minimum tools; perform no unapproved model smoke call. Set a model budget/authority before the runbook's one-per-profile live identities.
5. Proceed sequentially through capability enforcement, dispatch, persistence, native-board/channel integration and resilience gates. Run each minimal test bundle once after integration, rerunning only failures/impacted checks.

Examples of future commands, **not yet executed as activation**: scoped native profile creation, orchestrator-only Advanced Delegation installation, identity smoke calls, Kanban initiative creation and Telegram route activation. Consult their actual installed help/manifest before constructing arguments; this checkpoint does not invent command syntax or claim they ran.

## Approvals and risk

The next runtime blocker is production image replacement for Hermes >=0.22.5, which affects the gateway serving existing sessions and its dashboard. Preserve mounts, current digest/overrides, configuration, profiles and sessions; establish consistent backup/restore and a rollback plan first. Use the existing Coolify deployment, not an in-container updater or duplicate service. External Telegram changes and live paid/provider scenarios remain separate gates.

No expanded full test plan is generated yet: the runbook requires it only after functional completion. Documentation is not Olympus operational acceptance.
