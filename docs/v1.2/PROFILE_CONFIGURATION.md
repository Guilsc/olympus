# Olympus profile and integration declarations

## Status and scope

[`profiles.json`](../../config/runtime/profiles.json) remains the source declaration,
not a native config or an automatic activation switch. The live continuation
explicitly rendered and imported all eight actual native profiles through
`olympus.profile_bundle` / `olympus.provision_profiles`; execution flags remain false.
[`integrations.json`](../../config/runtime/integrations.json) now records the
verified installed plugin state separately from permission to expose tools.
See [live evidence](LIVE_RUNTIME_CHECKPOINT.md) and [authorized scoped resolution](SCOPED_PROVIDER_AUTH.md): all eight native provider scopes now resolve, while effective CLI/Telegram/API-server toolsets remain empty. No credential
clone, gateway duplication, service restart or real model mission occurred.

The existing [theme](../../config/theme.yaml), eight role contracts and
[reviewed baseline](AS_IS_GAP_REPORT.md) remain authoritative. The
[implementation ADRs](IMPLEMENTATION_ADRS.md) define the surrounding runtime
boundaries. This block neither rewrites those contracts nor grants their
no-tools producers execution authority.

## Exact registry

The `profiles` keys are canonical functional identifiers, never Greek aliases.
`role` is `domain_owner` for the six domain owners; their `domain` is explicit.
Governor and Orchestrator have null domains.

| Canonical ID | Intended native profile name | Source contract |
| --- | --- | --- |
| `governor` | `olympus-zeus` | [`config/governor.md`](../../config/governor.md) |
| `orchestrator` | `olympus-hermes` | [`config/orchestrator.md`](../../config/orchestrator.md) |
| `professional_delivery_owner` | `olympus-apollo` | [`professional_delivery.md`](../../config/domain_owners/professional_delivery.md) |
| `research_learning_owner` | `olympus-athena` | [`research_learning.md`](../../config/domain_owners/research_learning.md) |
| `personal_life_owner` | `olympus-hestia` | [`personal_life.md`](../../config/domain_owners/personal_life.md) |
| `systems_automation_owner` | `olympus-hephaestus` | [`systems_automation.md`](../../config/domain_owners/systems_automation.md) |
| `experimentation_owner` | `olympus-prometheus` | [`experimentation.md`](../../config/domain_owners/experimentation.md) |
| `creative_media_owner` | `olympus-aphrodite` | [`creative_media.md`](../../config/domain_owners/creative_media.md) |

Each entry supplies declarative `identity` and `soul` text. Olympus Hermes is
canonical `orchestrator`; it is **not Hermes Core, Hermes-Main, the default
profile or the gateway host**. Zeus decides governance only, Hermes plans and
coordinates only, and each owner produces only its assigned domain outcome from
supplied facts after a valid ready handoff. The source contract controls details.
Workers remain conceptual: no spawning, runtime delegation or additional authority
is granted. Cross-realm requests escalate through canonical `orchestrator`;
no owner invokes a peer directly or overrides governance/human approval.

## Isolation and main model reference

- Memory paths are distinct relative paths, resolved **inside each intended
  profile home**, not relative to this repository or a shared/default home.
  No stores are created and no shared-memory permission is granted.
- Auth inheritance and cloning are false. Host identity does not carry over.
  No credential contents, auth-file paths or native credential-copy steps belong
  in these declarations. Later authorized provider setup must preserve isolation.
- Tools and skills both deny by default with empty allowlists. Gateway creation,
  profile gateway operation and cron are disabled. Native CLI seeding/defaults
  must be checked before activation; declarations alone do not subtract them.
- Every profile references logical `main`. Its resolution policy is
  `native_resolver_default`: leave provider/physical-model selection to the
  authorized native resolver rather than pinning a provider or copying keys.
  `physical_model` and `provider_override` are null; missing resolution blocks
  activation. `main` is an Olympus reference, **not a new Hermes config key or
  an instruction to clone the default profile's auth**. Model selection is not
  credential inheritance or permission to make a provider call.
- Every fallback list starts empty. Adding a fallback requires explicit approval;
  no silent provider switch, guessed physical model or plugin-managed fallback
  is enabled.

## Prepared plugin topology

Pins are retained from the earlier review. Advanced Delegation's current README,
manifest and installed source were rechecked against live 0.22.7; its installed/enabled
state was read back. Plugin enablement is separate from native tool/mission permission.
Other plugins remain deferred; historical 0.22.2 is not a current runtime gate.

| Integration | Reviewed version / minimum Hermes | Target and decision |
| --- | --- | --- |
| Advanced Delegation | `1.0.0` / `>=0.22.5` | Compatible with live 0.22.7; installed/enabled only on `olympus-hermes`, with six Owner profile routes. Native delegate tool remains denied pending scoped auth and host grants. |
| Bot Forge | `0.15.3` / `>=0.21` | Deferred, no targets; native profile CLI preferred. Gateway creation and credential inheritance remain review gates. |
| Agent Importers | `1.2.1` / `>=0.21.6` | Not installed, no targets or approved items. Specific source/item approval and reviewed dry-run output required; no indiscriminate auth import. |

A compatible runtime is necessary but not sufficient for Advanced Delegation;
review its restricted profile scope and effective permissions first. Its gate
does not block these offline declarations or unrelated executable runtime work.
No Docker upgrade, service restart, new gateway or Bot Forge provisioning is
part of this block.

## Prepared Telegram topology

The eight `telegram.routes` entries are **route intents**, keyed by canonical
IDs and resolved through the profile registry to native profile names. They
preserve the existing shared ingress; no bot, poller or gateway is created.
All `chat_id` and `thread_id` values are null, authorized-user lists empty,
verification flags false, and route/global activation false. There are no token
fields. Null means unresolved, not wildcard, main-topic selection or permission
to route. Empty authorization means deny, not allow everyone; unmatched routes
must deny.

Before any route activation, obtain and verify exact chat/thread IDs and exact
authorized-user IDs, verify existing-ingress authentication, prove profile
isolation/effective permissions, and obtain explicit human approval. Verify
thread semantics for non-topic chats rather than treating null as a guessed ID.
Native routing must preserve chat/thread distinctions and reject ambiguous or
colliding bindings; this declaration is not that adapter. End-to-end identity,
unauthorized-user denial, correct routing and no duplicate polling need an
explicitly authorized later smoke test. None has been performed here.

## Later mapping to the native CLI

Use the installed native profile-management CLI after authorization; Bot Forge
is not required. This document deliberately supplies no speculative command
syntax or unverified native config keys. Consult that exact runtime's CLI help
and [current official documentation](https://hermes-agent.nousresearch.com/docs)
before provisioning; the prior audit already establishes native profiles exist.

The mapping to implement and verify later is:

1. Map each canonical registry ID to its exact `name` using native named-profile
   management, without cloning the default profile or auth. Inspect native
   creation/seeding behavior first, including any seeded model/endpoint settings.
2. Place the declared identity/SOUL and canonical source-contract boundary into
   the native profile's supported identity mechanism, then configure isolated
   memory under its actual profile home. No content in this file provisions it.
3. Map logical `main` to the native resolver default without a physical-model
   override; handle provider access only through separately approved native auth
   setup. Inspect effective configuration without printing secrets. No approved
   provider access or no resolution means remain inactive.
4. Translate explicit deny-by-default tools/skills, disabled cron/gateway and
   source-contract execution boundaries into supported native controls. Verify
   all exposed surfaces, including plugins/MCP, before claiming enforcement.
5. Only after the integration gates pass, map verified canonical route targets
   to the existing ingress's supported native profile-routing mechanism. Review
   exact bindings, auth and duplicate-poller risk before a permitted smoke test.

The live continuation completed native restricted import and readback for all eight
profiles; the procedure above is not evidence that nothing was provisioned. Native
configs are separate from these JSON declarations. Model identity smoke, provider
readiness and tool/route activation remain gated. Selected native model references
contain no credentials; sharing the intended provider secret needs explicit scope
authorization. A logical free-auto route name alone is not cost evidence.

## Offline verification

Run from the repository root:

```sh
python -B -m unittest discover -s tests -p test_profile_configuration.py -v
```

Tests use the standard library and an independent literal of the exact eight
mappings, cross-check the existing theme and readable source contracts, and
verify unique intended names/memory paths, denial/isolation flags, native model
reference policy, reviewed plugin pins/target/version gates and unresolved,
inactive Telegram routes. They validate declarations only, not installed
profiles, provider availability, effective native permissions or live delivery.
