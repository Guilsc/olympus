# Live native integration checkpoint

## Verified state, superseding historical version gates

The current CLI directly reports **Hermes Agent 0.22.7**, upstream identifier `b200f5bc`, Docker install, Python 3.14.9. The earlier 0.22.2 gate in historical baseline/checkpoint material is obsolete. No upgrade, container replacement, network/authentication change or service restart was performed in this continuation.

The Olympus branch/HEAD matched `feat/olympus-universe-v1.2` / `c1c28b2`; all five prior implementation commits exist. The original 43 modified files remain byte-identical to the recorded baseline. No reset, cleanup, overwrite, rebase, merge or push was performed.

## Eight actual native profiles

`olympus.profile_bundle` prepares restricted profile files and `olympus.provision_profiles` imports them through the installed **native `hermes profile import`** command. This avoids publishing an unrestricted intermediate profile or invoking fresh-create defaults, credential cloning, alias/service creation or Bot Forge cleanup/smoke behaviors. Every destination is preflighted before any creation; an existing differing profile is refused, never overwritten or removed after a partial failure.

Profiles read back successfully:

- `olympus-zeus` — governor.
- `olympus-hermes` — orchestrator.
- `olympus-apollo` — professional_delivery_owner.
- `olympus-athena` — research_learning_owner.
- `olympus-hestia` — personal_life_owner.
- `olympus-hephaestus` — systems_automation_owner.
- `olympus-prometheus` — experimentation_owner.
- `olympus-aphrodite` — creative_media_owner.

Each owns a native config, SOUL, bundled legacy and versioned Agent Contract, empty private memory files, `.no-bundled-skills` marker and an identity record. No auth.json, messaging credential, existing memory, cron task, unrestricted skill tree or per-profile gateway PID was copied/created. Native profile listing reports the profiles as served by the existing multiplexer; this does not mean eight independent gateways were started.

The model reference is the existing native-selected `custom:omniroute-vps` / `free-auto`. The selected provider definition contains an HTTPS endpoint and a `key_env` reference, not an inline credential. The renderer rejects inline credentials, URL userinfo and nonloopback credential-bearing HTTP before import. The native profile config is JSON-compatible YAML initially; later native config writers may serialize ordinary YAML, so installed config readback must use Hermes's native reader rather than `json.loads`.

## Effective denial, not flag-only activation

Preflight discovered that disabling built-in toolsets alone left default plugin toolsets recoverable. The corrected native policy subtracts built-in, composite and discovered plugin toolset names. Every platform gets explicit `no_mcp`, no MCP definitions and no fallback providers. Native effective-resolution checks confirmed **empty toolsets for CLI, Telegram and API-server on all eight profiles**, not just a declarative `activate` flag. No domain/native execution tool has been enabled.

Two renderer tests pass after RED/GREEN: restricted identity/contract/config generation and rejection of inline credentials/unsafe endpoints. All imported files were compared to their prepared bytes, and native profile listing/readiness checks read back the exact target profiles.

## Advanced Delegation

The current official README and pinned manifest were rechecked: **version 1.0.0, requires Hermes >=0.22.5**, no additional Python dependencies. The live 0.22.7 passes this gate.

Installed only under `/opt/hermes-state/profiles/olympus-hermes/plugins/advanced-delegation` from official immutable revision `e404b6816b20237a82f6fbe2749b5a576cf75dba`. First downloaded disabled using native `--no-deps --no-enable`; read the installed manifest/registration/profile routing source, then enabled using the native plugin command. Native readback confirms enabled and `profile_routes` selected, with exactly the six Owner profiles allowed. The enable command reported native gateway plugin-command hot reload; **no restart occurred**.

The native `delegate_task` tool remains disabled until a tested host-grant guard is installed. The official plugin's omitted-profile fallback can inherit the parent route; it is not sufficient by itself to enforce explicit single-use Olympus delegation grants. Native omission/cross-realm denial must be implemented before exposing it to a model.

Bot Forge remains unnecessary for this credential-free native import path. Agent Importers has no reviewed source configuration to import. Neither was installed just because it was catalog-listed.

## Provider bootstrap and subsequently authorized resolution

At the earlier bootstrap readback, all eight profile scopes lacked the selected OmniRoute credential and the native resolver refused the credentialless route; no model request was sent. That retained failure is historical, not the current authentication state. The initial readiness script also exposed a parser mismatch after a native writer serialized YAML; native configuration reading corrected the diagnostic without changing credentials.

The user subsequently authorized a scoped native provider link. The official command-source extension now resolves exactly one existing provider variable for each of the eight canonical profiles, without credential-file copies or global environment injection. Zeus passed exactly one HTTPS metadata authentication request, with zero model generations, before the other seven scopes were enabled and locally validated. See [scoped source design](SCOPED_PROVIDER_AUTH.md) and [current sanitized authentication evidence](evidence/scoped-provider-auth.json). Native budget/retry/grant and nonpaid inference validation remain gates before the pilot; no paid-route authority was introduced.

## Existing warnings, not repaired opportunistically

Native capability discovery emitted existing `dashboard-auth-basic` missing-password and `hermes-auto-titler` PyYAML environment warnings. No dashboard auth or shared plugin repair/restart was attempted. The profile tool-summary shortcut rejected noninteractive execution; the supported `tools list --platform cli` and native effective resolver supplied the actual denial evidence instead. These warnings do not justify touching working gateway authentication or the HTTPS deployment.

## Reviewed adapter delivery and next gate

The two disjoint code deliveries have been reviewed and integrated: native Owner execution and registry-safe tool-free bindings, plus native Kanban CLI read/normalization and blocked-command preparation. Parent-added tests reject binding generation as a native web tool and reject generated tasks assigned to default/wrong Owners. Targeted acceptance passed 12 native process tests, 8 Kanban adapter tests, 2 profile-renderer tests, the changed plugin-state test and a registry ownership test. These use local protocol fixtures, not real provider/card receipts.

Scoped credential authority has now been applied and authentication validated; do not request it again or repeat that probe without cause. The [completed native safety review](NATIVE_EXECUTION_GATE.md) found unclosed retry, hard-deadline and fail-open hook paths. Continue real execution only after a validated strict correction or an explicit changed security contract, not by pretending these conditions were verified. The native delegate tool stays disabled; no broad parent environment is injected and no board writes/Telegram routes are activated. The already-requested small nonpaid pilot remains authorized once these real gates are met. No repeated version audit or upgrade is needed.
