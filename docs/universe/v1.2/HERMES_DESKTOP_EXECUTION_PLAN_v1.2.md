# HERMES DESKTOP — Execution Runbook for Olympus v1.2

> Entregue este Markdown ao Hermes Desktop/Core como instrução de implementação **em etapas autorizadas**, nunca como licença para operações destrutivas automáticas. Documento acompanha `UNIVERSE_ARCHITECTURE_v1.2_CONSOLIDATED.md` e histórico. Objetivo: tirar o Olympus do estado declarativo e obter o primeiro runtime funcional na VPS, sem reconstruir Mission Control ou Kronos agora.

## System task — copy/adapt as instruction to Hermes

You are the Hermes Core/desktop implementation agent working on `Guilsc/olympus`. Build the **Olympus-specific** orchestrator while preserving the distinction between Hermes Core (host) and Olympus Hermes (canonical orchestrator). Keep the existing repo, roles, themes, tests, historical evidence, and accepted design intact. Read the accompanying v1.2 specification fully and treat this runbook as delivery sequencing. No unrelated repo edits, no fake status, no broad rewrites.

### Mandatory operating rules

1. First obtain real repository HEAD and workspace/host facts read-only. Do **not** assume the SHA from the document remains latest. Inspect project `AGENTS.md`, relevant shared rules, current docs, Constitution, config, tests and existing ADRs. Locate exact VPS host/workspace through authorized context, never guess an SSH destination.
2. Report concise `AS-IS / DELTA / PLAN / RISKS / APPROVALS` before writing. Preserve old v1.1/v1.2 historical sources and validation/fixtures with original attribution. Never retrofit earlier experiments to claim production readiness.
3. Follow repo's branch/PR policy. Owner authorization here covers Olympus coding, reviewed plugin installation, and narrowly scoped contract revisions. No direct main push, merge, production deploy, credential redistribution or unrelated ACL changes without separate explicit authorization. Commits should be small and reversible. The owner has authorized Olympus implementation and canonical-contract changes in this request. Reconcile historical Block 2.1 limitations via a new approved-scope ADR, preserving earlier evidence and repo policies; do not treat historical planning notes as proof of deployment or as permission to bypass security/production approvals.
4. Implement only Olympus in this phase. No web cockpit, no Apex/Kronos service. Define generic APIs for later, but don't build speculative adapters unless the current block needs them.
5. Respect exclusive domain ownership: one role owns every domain capability; cross-realm requests are delegated to that Owner via Olympus Hermes. No skill/tool duplication. Test permissions in host, not only via prompt. Foundation tools can be shared only with documented limited scope.
6. Reuse native Hermes features where compatible: persistent profiles, native Kanban, delegation, model configuration, gateway, existing MCPs. Audit installed versions and plugin availability before installing. Agent Importers dry-run before applying; Bot Forge is a preferred provisioning accelerator (native CLI fallback), Agent Builder optional visual editor; Advanced Delegation `profile_routes` mandatory when compatible. Follow README, reviewed pinned revision, and per-profile install scope. Telegram access to every god is required. Do not make experimental Claude DirectSDK a dependency without connected entitlement.
7. Protect secrets: never print keys, tokens or full auth.json, never copy auth across profiles by default, never commit private state, never give temporary workers unrestricted credentials. Do not use remote internet scripts or unreviewed Github skills as executable resources.
8. Execution is **block-based**. Inside each block implement the whole feature, then run the defined minimum smoke/contract tests once. Only repeat failures or impacted tests. A full test MD is created when Olympus is feature-complete.
9. After each block: record artifacts changed, commit SHA/branch (if authorized), verified functionality, test commands/result, blockers, approval needed, next block. Mark `DONE` only with evidence, `PARTIAL` with exact gaps, and `BLOCKED` with why.
10. Prioritize local deterministic validation before token-consuming calls. Limit autonomous loops; never claim work asynchronously; stop safely at human approval gates.

## OLY-00 — Read-only reconciliation (execute immediately)

- Check `git status --short`, `git rev-parse HEAD`, `git branch --show-current`, repository permissions and policy; read all canonical docs/config and linked references.
- Review existing local `python3 -m unittest discover -s tests -v` **once** if Python 3.10+ available and repo pristine. This only demonstrates repository integrity, not agent runtime readiness.
- Inspect with read-only commands: current Hermes runtime version and profiles, desktop/remote gateway configuration, native Kanban availability, plugins installed, model routes, existing MCP endpoints and allowed toolsets, workspace location, available local/VPS backup state. Never display or copy secrets.
- Produce `docs/v1.2/AS_IS_GAP_REPORT.md` with observed facts and source paths, `docs/v1.2/IMPLEMENTATION_ADRS.md` draft and the milestone plan with commands **not yet run**. Identify historical restrictions and current repo policies; document the owner-authorized scope change in ADRs, requesting additional approval only for destructive, external or privileged changes not already authorized.
- **Test bundle at end:** offline unittest (if safe) + one read-only config parse + Git clean/dirty report. No model calls.
- **Stop/checkpoint:** if host access isn't available, report precisely and prepare local non-destructive docs/patches only; do not pretend VPS verified.

## OLY-01 — Design reconciliation / authorization gate

- Map historical Block 2.1 intent and exceptions to the target persistent runtime architecture. Keep original docs and evidence immutable.
- Propose ADR for: dispatcher + schema, separated Olympus Hermes profile, exclusive capability ownership, model routing, mission store and idempotency, Kanban integration, shared memory, external privileged actions.
- Distinguish `required now` vs deferred and reject unnecessary infrastructure. Verify least-privilege auth strategy and rollback plan.
- **Tests:** lint schema + diff review, no model calls. Canonical contract and Constitution updates within the owner-approved Olympus v1.2 scope are authorized, subject to the repo review/PR process, diff and policy consistency checks. Seek separate approval for materially expanded authority, external side effects or destructive changes.

## OLY-02 — Provision eight permanent profiles (after approval)

- Map canonical: governor Zeus; orchestrator Hermes; six Owners Apollo/Athena/Hestia/Hephaestus/Prometheus/Aphrodite. Keep Hermes Core external.
- Validate profile naming, folders, memory/auth isolation, SOUL.md, USER.md, MEMORY.md, config, models and permissions; reuse if already installed and reconcile rather than overwrite.
- Prefer Bot Forge if compatible to provision missing Bots from approved contracts, with `install_gateway: false`, no cron routines, no inherited broad tool grants; fall back to native CLI. Agent Builder optional for visual refinement; Agent Importers only as selectively reviewed `--dry-run` staging. Check actual CLI/plugin schema before applying.
- Each god must be available on Hermes Desktop **and** Telegram through isolated profile routing, without giving every profile a separate token. Provision per-profile availability in OLY-06; verify here that the profile is routable and has proper identity.
- **Test bundle at end:** one static contract check across all eight; one minimal identity response per available profile only once after setup; deny unsafe fallback to another role.

## OLY-03 — Capability / realm enforcement

- Inventory actual tools/skills/MCPs and candidate APEX 18 functions as typed records, not assumed tools. Add owner and global registry entries; rule: domain capability belongs to only one deity.
- Scan existing dynamic GitHub list only when an internal/knowledge search fails; never install directly. Check source, license and hash before importing capability.
- Implement mediation/allowlist at tool boundary and mission-scoped grants. Preserve foundation capabilities as guarded shared adapters; verify one owner for each privileged effect.
- **Test bundle at end:** one allowed owner action (sandbox/mock) and one denied cross-realm attempt; verify log and no leaked secret.

## OLY-04 — Gated dispatcher, delegation and models

- Build Olympus host dispatch around Governor → Orchestrator → Owner, validating canonical inputs/outputs. No passing model-generated grants as policy authorization.
- Configure Advanced Delegation with `profile_routes` when confirmed; keep God identity distinct from model route. Prefer native task-level model override; avoid implementing an entire model router before validating native.
- Worker only if essential parallelism demonstrated; grant no ambient cross-realm access.
- **Test bundle at end:** one permitted execution, one denied policy path, one safe fallback/cancel flow. Record model requested/resolved/observed and limitations, never expose keys.

## OLY-05 — Planning Room persistence

- Persist mission ID, immutable original intent, routing decisions, owner selection, contributions by actual author, handoffs, approvals, timestamps, task references, versioned plan, output provenance, restart-safe events. Use bounded Council Triage by metadata, not eight blind LLM invocations.
- Initial interface is CLI/API/Telegram log; rich UI deferred to phase 2.
- **Test bundle at end:** one two-owner scenario + restart/replay idempotence; test only once after code integrated.

## OLY-06 — Native Kanban and channels

- Use Hermes Native Kanban as task SoT, Olympus ledger as mission/governance SoT. Inspect actual schema/API before writing adapter; no duplicated board.
- Card labelled as new initiative triggers one intake; generated subtasks never trigger new initiative; assign task owner, deps, acceptance criteria and model override after permissions.
- Reuse existing Desktop/Core/Telegram Gateway; connect to same mission id. Each of eight gods must be addressable in Telegram as a distinct routed profile/topic or (if separately approved) dedicated bot; one shared bot token cannot be polled by multiple profiles. Verify `gateway.multiplex_profiles`, actual `gateway.profile_routes` capabilities and per-topic authorization; avoid per-bot gateway services.
- Do not create a public Telegram group or change BotFather settings without user authorization; if Telegram topic mode cannot be configured automatically, leave exact manual steps. Distinguish personal conversation with a god from cross-realm work, which must still pass via Hermes.
- No changes to external Telegram users/chats without approval.
- **Test bundle at end:** one card triggers one mission and correct tasks, one alternative channel references same mission id, no duplicate events.

## OLY-07 — Delivery, resilience & acceptance

- Classification: Output / Project / Automation / Galaxy proposal; no auto-promote to Galaxy. Implement verifiable result, approvals, task completion, stop/rollback, logs, backup/recovery, provider errors, API schema for future Mission Control/Kronos.
- Security review: tools, secrets, privileged actions, URL auth, least privilege, sandbox, monitoring and local contingency. No live deploy until authorized.
- **Minimum acceptance tests:** full one-mission E2E with two Owners, denied unauthorized tool use, event/replay consistency, clean backup-restore smoke in safe test data.
- Generate separate `docs/v1.2/OLYMPUS_TEST_PLAN.md` with broader planned tests (not automatically executed); UAT instructions and live evidence attachments. Ask for acceptance of phase 1 before commencing phase 2.

## Later phases (do not execute in this run)

- **Mission Control phase 2:** new repo; Start: verified Olympus API/runtime, source package four Accordo docs. Goal: generic multi-project adapter, Starter visual style, Pro functionality gap mapping, Olympus Planning Room and native Kanban UX, Model Hub, auth and telemetry. Separate `MISSION_CONTROL_TEST_PLAN.md` created at completion.
- **Apex/Kronos phase 3:** new repo; Start: Mission Control accepted and Olympus stable. Goal: universal intake, normalization, galaxy selection and scoped handoffs. Separate `KRONOS_TEST_PLAN.md` created at completion.

## Required summary format after each block

```text
BLOCK: OLY-XX
BASELINE SHA / ENV:
STATUS: DONE | PARTIAL | BLOCKED
CHANGES (paths):
OWNERSHIP / PERMISSIONS DELTAS:
TESTS RUN (minimal):
ACTUAL RESULTS + EVIDENCE:
MODEL CALLS / ESTIMATED OR VERIFIED COST:
RISKS & ROLLBACK:
APPROVALS NEEDED:
NEXT ACTION:
```

**Completion condition:** Olympus works on real authorized runtime with persistent roles, governed inter-realm tasks and native Kanban, and is observable from CLI/Desktop/Telegram. Documentation alone is not acceptance. If any approved functionality is missing, mark PARTIAL and specify next action.


---

## PLUGIN-00 — Required preflight, installation strategy and verification (execute during OLY-00/02, not as a blind batch)

**Do not assume CLI syntax from prior conversations.** At runtime read `hermes --version`, `hermes plugins --help`, `hermes plugins list`, `hermes profile list`, the current catalog README, OS support, resolved source/pin and profile scope. Identify the profile that owns provisioning and the distinct Olympus Hermes orchestrator profile. Back up only necessary profile config and manifests, never display secrets. Use `hermes -p <profile>` where supported. Avoid global installation where a plugin's execution is required only for one manager/orchestrator. In particular, DO NOT install provisioning tools on all domain owners: they must not be able to create arbitrary peer Bots.

### Plugin decision matrix (authoritative references)

| Plugin | Decision | Documented installation | Activation target | Acceptance |
|---|---|---|---|---|
| Native Hermes Profiles/Bot Mode | Mandatory | Existing Hermes CLI/Desktop, no separate plugin | VPS Hermes runtime | Eight distinct stable profiles, correct identity and authorization |
| [Advanced Delegation](https://hermes-agent.nousresearch.com/docs/plugins/advanced-delegation) | Mandatory if compatible | `hermes plugins install advanced-delegation` | Olympus Hermes orchestrator ONLY; `delegation.backend: profile_routes` | `hermes delegation config --show`, route resolves exact owner and rejects unauthorized profile; Hermes >=0.22.5 |
| [Bot Forge](https://hermes-agent.nousresearch.com/docs/plugins/bot-forge) | Preferred accelerator, gated | `hermes plugins install bot-forge`, then `hermes plugins enable bot-forge` | Provisioning profile ONLY | `hermes bot-forge-doctor`; no implicit gateway/cron/grants; exact contracts preserved; Hermes >=0.21; Linux tested |
| [Agent Importers](https://hermes-agent.nousresearch.com/docs/plugins/agent-importers) | Import discovery only | `hermes plugins install agent-importers` | Staging/import profile ONLY | `hermes import-agent codex --dry-run` from actual authorized source; no wholesale or cross-realm import; Hermes >=0.21.6 |
| [Hermes Agent Builder](https://hermes-agent.nousresearch.com/docs/plugins/hermes-agent-builder) | Optional | Refer to current README/source (not stable catalog command) | Desktop authoring profile only | Desktop SDK + Python version compatible; no unexpected auth copy |
| [Claude Subscription DirectSDK](https://hermes-agent.nousresearch.com/docs/plugins/claude-subscription-directsdk) | Optional/deferred | `hermes plugins install claude-subscription-directsdk` | Authorized provider/profile only | Claude CLI signed in and user entitled; fallback works when absent |
| Hermes Teammates | Defer | Do not install for baseline | None | Reevaluate only if native board/delegation cannot meet requirements |

Bot Forge's README reports that it creates per-Bot gateway services by default, and writes Bot Mode metadata through an internal Desktop interface. **Explicitly set `plugins.entries.bot-forge.settings.install_gateway: false` in the provisioning profile before creating gods** (confirm that setting is honored in installed version); prevent unwanted routines and profile tool inheritances. Use native `hermes profile create` if this cannot be made safe or the installed Hermes runtime already supports simpler provisioning. Do not run Bot Forge `create_team` to auto-invent the canonical organization: create each profile according to existing Owner contracts and apply its own SOUL/USER/MEMORY/config. Provisioning a profile is not evidence it has a working model or is visible in Desktop/Telegram.

Agent Importers imports skills and MCPs into the *active* Hermes profile. Run discovery (`--dry-run`) with exact Codex source path resolved at runtime; inspect per-item diff and map source capabilities to one owner. Import only approved pieces, possibly manually after staging, and never import credentials. Never run indiscriminate `--overwrite`, `--yes` or `--sync` on domain owners.

Advanced Delegation `profile_routes` and `model_map` are mutually exclusive backend modes for a given delegation config. Use `profile_routes` for owner integrity. Choose an authorized task model separately via native Kanban/provider configuration and record handoffs; do not assert a model switch can occur mid-call. The orchestrator must be allowlisted for intended targets, with explicit revocable grants and no cross-realm tool availability by default.

### Minimum plugin checkpoint

- Pin exact installed versions/commits, URLs, config backups and profile scope in the audit report.
- Static: check plugin is enabled only in intended profile(s) and no extra gateway service was installed.
- Runtime: create/reconcile one test profile or the first missing god, validate identity and permitted tooling, then batch the remaining gods without repeating model tests beyond one per new profile.
- If version/README differs, update the install plan and record the divergence before making any changes.

## TELEGRAM-00 — Routed gods in one secure gateway (OLY-02 design, OLY-06 activation)

**Required outcome:** Zeus, Olympus Hermes and the six Domain Owners can be addressed individually from Telegram with profile-correct session, permissions, memory and model, while Olympus retains shared initiative IDs and all cross-realm authority. Primary design uses **one existing authorized Telegram ingress bot** and separate authorized topics/threads routing to profiles; a dedicated bot token per god is an *optional alternative*, not a prerequisite.

1. Read [Hermes multi-profile gateway](https://hermes-agent.nousresearch.com/docs/user-guide/multi-profile-gateways) and [Telegram documentation](https://hermes-agent.nousresearch.com/docs/user-guide/messaging/telegram/). Inspect current Gateway owner, whether `gateway.multiplex_profiles: true` works for the installed version, and current `gateway.profile_routes` syntax. Distinguish these gateway routing rules from Advanced Delegation's own `profile_routes`.
2. Preserve existing Telegram integration and allowed users. Do not clone `TELEGRAM_BOT_TOKEN` into other profiles. If using routed topics, route verified `chat_id`/`thread_id` to the intended `profile`, validating every route and fallback. For DM topics verify current Telegram/BotFather feature support; different Hermes documentation revisions describe different UI prerequisites, so use runtime capabilities and current official instructions as truth.
3. If Hermes does not support required topic-level routing on this version, expose an authenticated `/god` or controlled invocation via the Olympus service and have Hermes delegate to a profile; record clearly that it is a logical routed conversation, not direct Telegram profile hosting. Do not create an unreviewed custom bot gateway or eight conflicting pollers.
4. Cross-realm requests from any god escalate to Olympus Hermes. A simple within-realm request may execute directly within authorization. Ensure a Planning Room summary/links and task status are accessible from Telegram without relying on Mission Control phase 2.
5. Only if explicitly requested, use unique separately provisioned bot tokens per god, with distinct policy and single poller each. Never duplicate credentials in a Git repo or logs.

**Minimal tests at end of OLY-06:** one Telegram message routed to a domain-owner profile with correct SOUL, one inter-realm escalation linked to the original mission, one denial from an unauthorized sender (mock where possible), and verification no duplicate token pollers or per-profile unexpected gateway daemons. Do not exercise all eight over the network if static routing validation plus representative checks provide equivalent coverage; record untested routes as unverified.

## Scope of owner authorization for this runbook

The owner requests **active implementation** now: canonical contract changes, Olympus code, per-profile plugin installation, provider/config updates strictly necessary for Olympus, and safe Telegram setup. Execute within existing authorized development/runtime scope, with backups, small branches/PRs and checkpoints. Before destructive removals, production-affecting service restarts, external Telegram/BotFather changes, credential changes, paid operations, public exposure or releasing to production, get specific authorization. Never infer current SSH identity/host from memories; inspect actual connected environment. Do not modify future Mission Control or Kronos projects in this phase.

Start with OLY-00 and proceed sequentially through authorized safe blocks. Do not stop after making a plan if the next block is safe and within scope. Produce evidence at each block boundary and a final concise status table; explicitly distinguish DONE/PARTIAL/BLOCKED. Save expanded test suites in a separate test plan only after initial functional completion.
