# Olympus v1.2: observed baseline and gaps

## Evidence boundary

This report records OLY-00 observations from the current execution. It is not production acceptance. Reuse these observations and the two completed read-only investigations; repeat only checks affected by subsequent changes. No provider, model or Telegram smoke call has been made.

## Repository and source installation

- Official workspace: `/opt/workspace/olympus`, on the VPS gateway runtime.
- Origin: `https://github.com/Guilsc/olympus.git`.
- Local base: `4f73b97`; fetched canonical `origin/main`: `32d71ba4e5aea5cc84204dc3d90351c111ff46d8`, two commits ahead at audit time.
- Working branch: `feat/olympus-universe-v1.2`, created from the existing local base without checkout replacement, reset, stash, merge or normalization.
- All 43 pre-existing tracked modifications were LF/CRLF-only. Their original byte hashes are retained outside Git in the execution scratch checkpoint. They are excluded from this documentation change.
- Canonical upstream already adds repository tests, CI, license, portable instructions and an architecture asset. They have been inspected as reference, not claimed integrated. Reconcile relevant upstream changes before touching overlapping contracts; do not silently revert upstream work in a later PR.
- All five supplied ZIP entries are installed in [the source directory](../universe/v1.2/README.md). The two historical files are under `history/`, with original bytes retained. [The manifest](../universe/v1.2/INSTALLATION_MANIFEST.json) records their sizes and SHA-256 values.
- ZIP CRC, safe paths, UTF-8 Markdown and DOCX integrity/readability passed. The original DOCX retains its 16 embedded media files. Historical source language is preserved; newly authored project documents are English.

## Live access and runtime

The existing SSH alias was verified in batch mode with strict host-key checking. The registered infrastructure snapshot is stale and was used only as a discovery lead. Live Docker inspection, not the stale snapshot, established that the existing Hermes gateway and OmniRoute were healthy at audit time. A legacy web UI relay was unhealthy; its repair is outside this block.

The gateway uses bind mounts at `/opt/hermes-state`, `/opt/shared` and `/opt/workspace`. No duplicate gateway, database, service or Kanban engine was created. The deployment is managed by Coolify using a pinned image digest. Hermes is installed as an image, not an updatable Git checkout.

| Surface | Observed state | Gap |
| --- | --- | --- |
| Hermes | CLI reports 0.22.2, upstream identifier `d923a5eb`; no source Git metadata | Reported identifier is not an independently verified source revision |
| Profiles | Only default; no named profiles | Eight Olympus profiles not provisioned |
| Gateway | Multiplex profiles enabled; no profile routes | No Olympus profile/channel routing tested |
| Tools | Native per-platform allowlists and disabled-toolset subtraction exist | No cross-surface effective permissions or host grant enforcement proved |
| Kanban | Native CLI, durable task events, worker assignment and observer hooks exist | No Olympus intake or pre-dispatch adapter; observers are not authorization vetoes |
| MCP | Configured names: comfy-cloud, composio, rea, capability-hub-local, infrastructure-snapshot-local | Catalog presence is not authorization or connection acceptance |
| Models | Default configuration uses `custom:omniroute-vps` / `free-auto`; this chat has an independent Codex override | No per-god route, provider availability, observed returned model or fallback acceptance tested |
| Backup | State backup directory exists | Consistent snapshot and isolated restore not yet verified |
| Telegram | Existing ingress preserved | No per-god route, identity, unauthorized-user denial or duplicate-poller acceptance tested |

No provider configuration, credentials, sessions, profile state or Telegram token was copied or changed by OLY-00.

## Write-boundary repair: verified

Filesystem ownership already permits the current `hermes` user to write to the project. Project/docs mode is 0750; no chmod/chown was necessary. Terminal backend is local inside the existing Docker environment. These facts are separate from the file-tool safe-root policy.

Using native `hermes config set HERMES_WRITE_SAFE_ROOT`, preserved the two existing roots and added only `/opt/workspace/olympus`. Native readback confirmed the exact value:

`/opt/hermes-state:/opt/shared/ai-capabilities/state:/opt/workspace/olympus`

The current session now recognizes the new roots. A controlled `write_file` call created `.hermes-safe-root-probe`; `read_file` and exact byte comparison confirmed its contents; only that file was removed and absence asserted. No other project prefix was authorized and terminal approvals/container isolation were not disabled. No service restart was performed.

## Plugin decisions from completed review

| Component | Finding | Decision |
| --- | --- | --- |
| Native profiles | Available; even fresh provisioning can seed model/endpoint configuration | Prefer explicit least-privilege provisioning without credential cloning |
| Bot Forge | Catalog-listed community plugin 0.15.3, minimum >=0.21 | Native CLI fallback preferred unless gateway creation, credential inheritance, model calls and failure cleanup can be safely controlled |
| Advanced Delegation | Official 1.0.0, requires Hermes >=0.22.5 | Incompatible with installed 0.22.2; do not install or bypass its gate |
| Agent Importers | Official 1.2.1, minimum >=0.21.6 | Compatible by declared version, but unnecessary until a specific source/item is approved; dry-run only first |
| Agent Builder | Optional community plugin with clone credential-copy risks | Not a default dependency for this Linux baseline |
| Claude DirectSDK / Teammates | Optional, no demonstrated missing baseline capability or entitlement | Deferred |

Reviewed catalog source pins:

- [Advanced Delegation](https://github.com/NousResearch/hermes-official-plugins/tree/e404b6816b20237a82f6fbe2749b5a576cf75dba/advanced-delegation).
- [Agent Importers](https://github.com/NousResearch/hermes-official-plugins/tree/471acd3b4d0d5c12f6f0f6b42db4a2f52a912dba/agent-importers).
- [Bot Forge](https://github.com/BkashJEE/hermes-bot-forge/tree/b313916b25aa631af7b473cd0ac1d72737b0aa72).

No plugin was installed. Before later installation, review the exact pinned manifest, dependencies, permissions and intended profile scope.

## Upgrade impact: read-only evaluation

`hermes update --plan` succeeded and reported that this Docker install is **not updatable in place**. It identified two active service processes affected by an update: the default gateway and dashboard. `hermes update --check` exited 2 with the Docker-install refusal; it did not check a newer image's compatibility. No image was pulled and no service was stopped or replaced.

The correct deployment owner/mechanism is the existing Coolify-managed Docker service on the VPS, not Windows, an in-container source update or a second gateway. Before an approved maintenance window:

1. Select a pinned compatible image with Hermes >=0.22.5; do not substitute an unverified floating latest image.
2. Review image/platform compatibility and the existing launch/shim overrides; retain current image digest and deployment configuration for rollback.
3. Inventory active sessions/runs and arrange a clean quiescence boundary. Preserve gateway and dashboard launch configuration.
4. Make a consistent, access-controlled backup of persistent state, profiles, sessions and configuration. Copying live database files is not an accepted backup. Verify a restore in isolated test data/runtime before relying on it.
5. Recreate through the existing deployment manager only after specific authorization for the production interruption. Preserve bind mounts and credentials without logging/copying them to Git.
6. Verify version, config, session continuity and gateway/dashboard health, then Advanced Delegation compatibility. Roll back with the preserved deployment and consistent state if acceptance fails.

This is an impact assessment, not an executable/accepted upgrade. Specific restart/redeployment authorization remains necessary; runtime implementation must not assume the newer delegation backend exists.

## Minimal checks already completed

- Native configuration check passed; selected native JSON key reads parsed without exposing credentials.
- Four canonical repository tests from `origin/main:tests/test_repository.py` passed against the current checkout: role identity, local documentation links, theme/domain agreement and retained evidence JSON. The test source was loaded directly without replacing the checkout; no provider calls occurred.
- Source ZIP installation verified as above.
- Scoped file-tool write/read/remove check passed after environment refresh.

New-document links, manifest consistency and unchanged pre-existing file hashes are checked before committing this block. These checks do not prove deployed enforcement, provider readiness or end-to-end execution.

## Prioritized gaps

OLY-01 must reconcile legacy declarative contracts and the new host envelope while preserving historical exact schemas. OLY-02 needs isolated profiles and compatible delegation. OLY-03/04 need deterministic effective grants and dispatch, not prompt-only restrictions. OLY-05 needs restart-safe initiative/governance persistence. OLY-06 needs native-board intake idempotency and authorized Telegram routes. OLY-07 needs real acceptance, consistent backup/restore and an explicitly approved release.

Mission Control, Kronos, public interfaces, automatic skill installation, extra gateways and unrestricted temporary workers are outside this execution phase.
