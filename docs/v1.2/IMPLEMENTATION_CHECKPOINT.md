# Olympus v1.2 implementation checkpoint

## Strict isolated execution hardening — development complete, production denied

The newest authorization is **isolated development only**. Earlier pilot-continuation instructions below do not authorize running the live pilot during this stage. The native verifier remains denied; the eight profiles, gateway, Telegram and production Kanban remain unchanged.

- Added `olympus/supervisor.py`: durable execution admission/claim, request-bound single-use grants in front of the existing `DispatchGate`, unique semantic operation reservations, separate attempt limits, deadline/revocation/cancellation states, conservative interruption recovery and accounting reservation/reconciliation. No native permissive fallback or automatic side-effect retry.
- Added `olympus/isolated_worker.py`: explicit-start POSIX fixture transport with scrubbed environment, bounded JSON, own-group cleanup and no remote-cancellation assertion. This is not an OS sandbox or a newly enabled native executor.
- Added `tests/test_supervisor.py` and `tests/test_isolated_worker.py`. Final affected checks passed **43 tests**: 24 supervisor, 11 worker, seven existing dispatch tests and one existing native deny-default attestation test. No failures/errors/skips/resource warnings; no full suite or live model call. Actual subprocess timeout and abrupt `os._exit(27)` before/after a fake effect are included.
- Preserved every recorded hash for the **43 pre-existing dirty files**. New artifacts and this checkpoint are scoped separately; no reset, merge, push, provider credential change, native core patch or production service operation.
- [Security boundary, enforced guarantees, conditional limits and remaining gates](ISOLATED_EXECUTION_SUPERVISOR.md); [generated execution evidence with exact test names](evidence/isolated-execution-safety.json). Review fixed point: `f3d304f2d4a4e54b8849a7164e00a0015b0dfb62`. The scoped incremental commit is discoverable with `git log -1 --oneline -- olympus/supervisor.py`.

**Remaining gate:** mediation of every actual native tool/provider request, trusted session identity and usage receipts, verified remote cancellation semantics, suitable untrusted-worker isolation and explicit cost-risk authority where an external monetary cap is unavailable. Integer accounting units are not an absolute monetary limit. A supervisor deadline revokes further permits; an already-authorized remote effect can remain uncertain and cannot be automatically retried. Keep the native pilot blocked; stop before activation, permission changes or service interruption.

## Current execution gate after provider authorization

Commit `33b359f` completed the scoped native provider link: all eight resolvers pass, Zeus passed one metadata request and no inference was sent. The targeted native safety review is now complete and **blocks the real pilot**: ordinary retry configuration does not eliminate format/empty recovery, the budget/client timeout is not a proven hard worker deadline, and outer pre-tool hook failures fail open. Keep the native verifier denied and all execution tools disabled. See [verified source findings and alternatives](NATIVE_EXECUTION_GATE.md) and [machine-readable safety evidence](evidence/native-execution-safety.json). No core/runtime config, service, Telegram or production board change was made to work around this gate.

## Current verified runtime — do not repeat the upgrade

The live native CLI reports **Hermes Agent 0.22.7**, upstream identifier `b200f5bc`, Docker install, Python 3.14.9. Advanced Delegation's verified minimum is >=0.22.5, so the old 0.22.2 compatibility gate is resolved. Historical baseline documents remain preserved; they are not current runtime evidence. No Docker upgrade, container replacement, gateway restart, network/DNS/firewall change or gateway-authentication change occurred in this continuation.

Branch: `feat/olympus-universe-v1.2`. This live continuation began at `c1c28b2`, with the same 43 pre-existing modified files and no new staged work. All 45 original tracked-file hashes matched the preserved baseline. Earlier audit findings were reused. No reset, clean, rebase, merge or push occurred.

## Block status

| Block | Status | Actual delivered boundary |
| --- | --- | --- |
| OLY-00 | DONE | Prior package/baseline and safe-root repair retained; Git/runtime differences reconciled safely. |
| OLY-01 | DONE | Versioned canonical host companion/schema/parser and preserved exact legacy contracts. |
| OLY-02 | PARTIAL, native profiles now materialized | Eight actual native profiles with SOUL, bundled Agent Contract, private memory and deny-default effective tools; scoped Advanced Delegation installed/enabled. Scoped source resolution now passes on all eight profiles and one Zeus metadata authentication passed; model smoke still awaits native budget/retry/grant/cost verification. |
| OLY-03 | PARTIAL | Exclusive registry, local host grants and persistent mission audit work. Effective CLI/Telegram/API-server toolsets are empty across all eight profiles. Native per-call delegation grant enforcement is not installed; native delegate tool remains denied. No OS-isolation claim. |
| OLY-04 | PARTIAL | Native gateway-backed process adapter and registry-safe bindings implemented/tested. It denies without trusted effective-policy verification. No actual provider execution, override/fallback activation or observed model receipt yet. |
| OLY-05 | PARTIAL | Existing durable mission/Council/decision/approval/handoff ledger retained. Installed native Group Chat/Discussion capability evaluated for reuse; no room/model discussion created and no duplicate chat service added. |
| OLY-06 | PARTIAL | Actual native Kanban CLI read/normalization adapter and blocked-create command preparation implemented. No native board calls/writes. Telegram route intentions remain inactive; no IDs guessed or ingress changed. |
| OLY-07 | PARTIAL | Targeted protocol/process/permission/error tests passed. Real Zeus/Hermes/two-Owner pilot, channel acceptance, consistent backup/restore and release remain unperformed. |

Neither local fixture success, profile creation nor plugin enablement establishes production readiness. No simulated output was presented as a real agent/provider result.

## Actual native profile/plugin changes

[Live checkpoint](LIVE_RUNTIME_CHECKPOINT.md) and [sanitized readback](evidence/native-runtime-readiness.json) record the actual operations and limits.

- Created `olympus-zeus`, `olympus-hermes`, `olympus-apollo`, `olympus-athena`, `olympus-hestia`, `olympus-hephaestus`, `olympus-prometheus`, `olympus-aphrodite` under the existing native profile root.
- Used prepared restricted archive files and **native `hermes profile import`**, not a default-profile clone or a temporary unrestricted fresh profile. Every prepared file was read back. Differing existing profiles are refused rather than overwritten.
- Created private SOUL/Agent Contract/empty memories/identity/skill-seeding opt-out. No credentials, auth.json, existing memories, unrestricted skills or messaging tokens copied. No dedicated gateway PID created; native listing shows service through the existing multiplexer.
- Selected only the existing native model/provider reference `custom:omniroute-vps` / `free-auto`, HTTPS endpoint and credential-variable reference. The renderer rejects inline credentials, URL userinfo and nonloopback HTTP.
- Empty effective toolsets were verified for CLI, Telegram and API-server on every profile. Built-in-only denial was insufficient because plugin toolsets could be recovered; the final native deny policy includes known built-in/composite and plugin names.
- Installed official Advanced Delegation 1.0.0 at immutable revision `e404b6816b20237a82f6fbe2749b5a576cf75dba`, **only on Olympus Hermes**. Downloaded disabled, reviewed installed source, then enabled natively and read back. Six Owner profile routes configured. The native command reported plugin-command hot reload, not service restart. `delegate_task` is still disabled.
- Bot Forge and Agent Importers were evaluated but not installed without a concrete missing capability or approved import. Native restricted provisioning met the immediate need.

## Native adapters: real code, not live execution evidence

### Model-backed Owner execution

`olympus/hermes_runtime.py` adds `NativeHermesRunner`, using the fixed installed executable, actual `chat --query-file - --format stream-json` contract, stdin task data, scrubbed credential/bypass environment, explicit turn bounds, strict native result parsing, sanitized failures and only-own-process-group timeout cleanup. No automatic retry/fallback or arbitrary executable/profile selection is introduced.

`bind_native_handlers` binds only the distinct `research.analysis` and `professional.brief` runtime capabilities to their exclusive Owners. Tool-free model generation cannot impersonate `research.web_search` or claim a native domain tool was used. The [central registry](../../config/runtime/capabilities.json) records these entries; old catalogue entries remain separate.

The default native policy verifier is absent and therefore **denies before spawning**. A test-only permissive callback must never be installed as production policy. A real verifier must establish native profile identity/readiness, effective tools, run budget, retries/recovery/fallbacks and spend authority. The current gateway client rejects the advertised `--run-budget`; actual `agent.run_budget_seconds` must be verified. Native/proxy retry semantics cannot be assumed disabled merely because the wrapper launches once.

The native stream's init.model is requested intent, not observed execution. Terminal events do not supply reliable resolved/observed route fields; those remain null, never inferred from the model answer. Client timeout does not prove gateway-owned work stopped; reconcile before another attempt. See [native runtime contract](HERMES_RUNTIME.md).

### Native Kanban and channel boundaries

`olympus/native_kanban.py` uses the fixed native executable and actual explicit-board `show --json` envelope, authenticated host normalization into existing idempotent intake, and command preparation for blocked tasks. Generated subtasks must be assigned to their canonical Owner; default, wrong-Owner and Governor execution are rejected. No board SQL, second task engine, polling service or live write executor was added.

The actual native parser accepted the inspected argument forms without handlers. `kanban list` is not a passive probe: it can recompute readiness. Creation may inherit model-waking subscriptions; blocked status is not a blanket no-side-effect guarantee. Live board writes/status transitions/evidence publication remain gated on verified board/identity/subscription/workflow behavior, not fabricated receipts.

Installed native Group Chat has selective durable rooms, a same-gateway Discussion driver and profile execution policy; reuse it rather than add infrastructure. This was source evaluation, not live room acceptance. Olympus retains mission authority and decisions. Telegram requires exact receiving-bot/profile and sender/chat/topic evidence; route-table hot reload is not established by profile hot-serving. A service reload/SIGUSR1 can be a restart and was not used. See [native channel findings](NATIVE_CHANNELS.md).

## Tests and retained failures

Prior local 21-test acceptance remains historical evidence. The parent did not rerun that full suite in this live phase. Two child workstreams returned code/tests; the parent read/reviewed both, corrected registry semantics and native assignee restrictions, and exercised the affected seams.

Targeted parent checks passed:

- `tests/test_profile_bundle.py`: 2 tests (restricted bundle, credential/transport rejection).
- `tests/test_hermes_runtime.py`: 12 tests (actual protocol shape, fixed command/stdin/env, deny-default policy, no tool surprise, strict results, timeout ownership, single-use grant on failure, safe registry bindings).
- `tests/test_native_kanban.py`: 8 tests (public CLI seam, preserved evidence, authenticated intake/replay, generated-subtask guard, parked preparation, validation, wrong/default Owner denial).
- One existing registry ownership test after inventory extension.
- One updated integration-metadata test after replacing stale 0.22.2/uninstalled status with actual live readback.

Process fixtures are real local fake executables, explicitly not provider evidence. No live model/provider call, native board call or Telegram message occurred. Final link/whitespace/preservation checks are run on the scoped diff before each commit.

Retained observed failures: renderer import/schema RED slices, preflight plugin-tool recovery, generic-vs-canonical Owner mapping, noninteractive `tools --summary` refusal, JSON parsing of a native-written YAML config, and Zeus's credentialless native `AuthError`. Preflight problems were corrected before profile publication; provider authentication was not bypassed. Native discovery emitted existing dashboard-auth/auto-titler dependency-environment warnings; unrelated auth/plugin repair or service restart was not attempted.

## Real next gate and authorized continuation

**Scoped provider authorization is now implemented and validated.** The official `secrets.command` hook resolves only the authorized existing OmniRoute value through a restricted project helper. All eight scoped native resolvers pass, with unchanged profile credential files. Zeus passed exactly one authenticated metadata request and no model generation. The old `AuthError` is retained as bootstrap history, not the current gate. See [source/authority design](SCOPED_PROVIDER_AUTH.md) and [sanitized live evidence](evidence/scoped-provider-auth.json). The next gates are native budget/retry/grant and nonpaid route acceptance, not another credential-copy request.

Before the already-requested minimal pilot:

1. Scoped provider authority was explicitly granted and applied through the official command-source extension, with a single persistent source and exactly one exported variable per approved profile. Do not request the same authorization again, copy/symlink credential stores, or confuse cached resolution with mission authority. Four focused scope tests and staged native readbacks pass. The native budget/retry/grant review completed and the current execution path does not meet the strict contract; retain denial until a validated correction or explicit contract decision, not a permissive callback.
2. Verify nonpaid route/budget and actual native retry/recovery/fallback behavior. The existing logical free-auto label alone is not billing evidence. Do not weaken the policy verifier to get a smoke test through.
3. Install/test the native pre-tool grant boundary before exposing delegation. Route allowlisting alone does not consume mission grants or block parent-route fallback on an omitted profile.
4. Run exactly the authorized small Zeus/Hermes/two-Owner scenario once ready, retaining failures, actual sessions/receipts and unknown provenance honestly. No retry/fallback without new authority. No additional pilot approval is needed merely because time passed; new spend, credential scope or sensitive external changes retain their own real gates.
5. Only then activate verified native-board/Telegram routes and use native Group Chat with the minimum roster. Preserve receiving-bot ownership and explicit access policy; request approval only if a real restart/privileged external change is necessary.

## Commits and workspace preservation

Existing milestones: `7911c1c`, `baed6bc`, `bdc22b9`, `aec377d`, `c1c28b2`.

This continuation's committed native provisioning milestone: **`3edc128`**. Subsequent commits contain reviewed runtime/channel adapters and reconciled current integration metadata; resolve their exact hashes with `git log` rather than embedding a commit's own hash in itself.

All source edits stay within this repository; external writes are restricted to the eight explicitly authorized profile homes and the orchestrator plugin. No other project, root credential, default model, existing Telegram mapping or HTTPS deployment was changed. The 43 pre-existing dirty files remain excluded; their recorded original hashes must be checked before delivery. At most two nonrecursive subagents were used and both finished. The separate comprehensive test/review plan remains deferred until actual functional completion.
