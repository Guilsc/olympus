# Native Kanban and Telegram integration gates

## Verified surface and scope

This preparation targets **Hermes Agent v0.22.7 (2026.9.24), upstream
`b200f5bc`, installed at `/opt/hermes`**, as reported by `hermes --version`.
The previous pre-upgrade version gate is obsolete. Installed source and the
current CLI parser, not historical payload guesses, define this adapter.

`olympus.native_kanban.NativeKanban` is a **trusted-host library**, not a model
tool, gateway hook, polling service, or another task engine. This adapter installs
no plugin and activates no route; the separately installed, scoped Advanced
Delegation is recorded in [the live checkpoint](LIVE_RUNTIME_CHECKPOINT.md).
`PlanningRoom` remains the separate mission/governance
ledger; native Kanban owns execution, dependencies, task state and run evidence.
The adapter never imports native database modules or opens `kanban.db`.

### Implemented interfaces

- `NativeKanban(board, runner=subprocess.run)`: requires an explicit canonical
  kebab-case board slug. Commands use the fixed deployment executable
  `/opt/hermes/bin/hermes` in the approved host/profile environment; neither
  board nor profile is chosen by a model.
- `show(task_id)`: executes only
  `hermes kanban --board BOARD show TASK_ID --json`, with argv (no shell), a
  30-second timeout, and nonzero/invalid-JSON/identity-mismatch rejection. Returns
  the native envelope unchanged: `task`, `latest_summary`, `parents`, `children`,
  `comments`, `events`, `runs`. Native `task.assignee` and `task.status` remain
  native facts; `task.result` is not a substitute for `latest_summary`/run evidence.
  Errors intentionally omit stdout/stderr, which could contain private material.
- `consume(task_id, native_card_intake, authenticated=True)`: reads the card,
  validates the explicit body convention below, and calls the existing
  `NativeCardIntake.consume`. Default authentication is false and fails **before
  invoking the runner**. Its existing board/card deduplication, Council selection
  and task linking are reused. Generated subtasks return `None`, not new missions.
- `prepare_create(title, body, assignee=PROFILE, parents=[TASK_ID, ...],
  idempotency_key=KEY)`: returns `{"argv": [...], "input": JSON_BODY}` **without
  executing anything**. The plan uses the real public `create` options:
  `--body-file -`, `--assignee`, `--created-by olympus-host`, `--workspace scratch`,
  `--initial-status blocked`, `--completion-contract local-only`,
  `--idempotency-key`, repeated `--parent`, and `--json`. `--` precedes the title,
  so option-looking titles remain data. No dispatch, goal, triage or activation
  option is included. `local-only` is a native completion contract, not a
  replacement for human/governance approval or a guarantee of offline execution.

## Explicit body metadata, not an invented native schema

Native `create` has **no generic task-metadata or initiative-label option**.
The following is an Olympus convention stored verbatim in the supported `body`
field, not a claim that Hermes has these fields on `Task`:

```json
{
  "olympus": {
    "schema_version": "1.2",
    "initiative": true,
    "generated_subtask": false,
    "capabilities": ["research.web_search"],
    "lead_owner": "research_learning_owner",
    "mission_id": null
  },
  "original_intent": "The exact authenticated original request"
}
```

A root initiative has `initiative=true`, `generated_subtask=false`, no parents,
and null `mission_id`. A generated subtask has `initiative=false`,
`generated_subtask=true`, a nonempty mission identifier and at least one explicit
native dependency. Dependencies are execution gates, **not** proof of mission
membership. The host must verify the mission and dependency IDs against its
approved plan. The adapter rejects missing/contradictory classifications; it does
not infer initiative intent from a title, status, assignee, or unlabeled body.
Original intent follows the existing ledger's 16,000-character/NUL-free UTF-8
boundary. Capability lists and dependency lists are bounded to 32 by this adapter.

`authenticated=True` is an **attestation by trusted host code**, not authentication
performed by this module. Before passing it, the host must verify the actual
sender/transport, board authorization, metadata provenance and unchanged source
intent. A card author, body JSON, `created_by=olympus-host`, capability name, or
model-provided boolean is not evidence of authorization. The source convention
alone cannot distinguish a forged card; do not expose this library directly as an
unrestricted model tool. `assignee` is an explicitly verified **native profile
name**, separate from the canonical Olympus `lead_owner`; presentation aliases
must not become implicit profile mappings.

No unknown/default/Governor assignee is accepted. Generated subtasks must use
the exact native profile of their canonical Lead Owner; root initiatives may use
that Owner or `olympus-hermes`. This is enforced while preparing the command, not
left as a future caller convention.

## Write/activation gate and native opportunities

**Creation execution is intentionally not implemented.** Source shows default
creation with initial status `running` is recomputed into a dispatchable state;
`--triage` permits auxiliary specify/decompose model work, and `--goal` changes
worker behavior. A parked `blocked` task avoids ordinary ready-task dispatch, but
creation also inherits parent notification subscriptions and possibly a
worker-origin route. Those subscriptions can wake model sessions on later events.
The inheritance cursor skips existing events: this is **not a claim that every
blocked creation immediately invokes a model**. This pass establishes the command
shape, not a live no-model pilot or a blanket side-effect-free write guarantee.
There is no verified create-time notification-inheritance suppression option.

Before a separately authorized pilot, the host must verify the selected board,
full dependency IDs, native assignee/profile mapping, scoped idempotency key,
notification/creator-origin subscriptions, and configured workflow/dispatcher
behavior. Keep the task blocked, do not use a dispatcher-owned worker as the
creating host, and read back the returned full task ID with `show --json` before
claiming success. Native idempotency returns an existing task; it does not prove
its fields match the proposed payload, so compare them on replay. Unblock/promote,
review, completion, evidence publication and subscriptions need separate approval.

Native opportunities (not additional methods silently implemented here):

| Need | Actual native interface / boundary |
| --- | --- |
| Dependencies | `create --parent` or `link`/`unlink`; no second dependency graph |
| Accountable executor | `--assignee` / `assign`; host verifies actual profile |
| Status | `show --json`; transitions use dedicated block/unblock/review/promote/complete commands, not arbitrary field patches |
| Evidence | `show` comments/events/runs/latest_summary/result; public `comment`, `attach`, `attachments`, `runs` support later approved publication/readback |
| Initiative metadata | Olympus JSON body convention; no native initiative label/custom-task-metadata field was found on this CLI surface |
| Planning transition | No invented native `planning` event/column; this adapter normalizes an approved card as `created` only |

**Do not treat `kanban list` as a passive board probe:** `_cmd_list` calls
`recompute_ready`. `show --json` does not do that recomputation, but native CLI
connection setup can initialize/migrate storage; existing board/access approval
still applies. This implementation's tests make no native board calls at all.

## Native Group Chat before adding infrastructure

The installed 0.22.7 backend already exposes `groups.capabilities`, `groups.create`,
`groups.state`, `groups.send`, `groups.log`, `groups.stop` and `groups.approve` in
`tui_gateway/methods_groups.py` and the typed
`tui_gateway/contracts/groups_bot_relay.py`. It has durable room/member/event
identity, a process-owned same-gateway Discussion driver, per-profile execution
policy and owner forwarding that fences a room to one serving gateway. The
native roster can select only the required Olympus profiles; no second chat
server, room worker service or always-on eight-agent council is needed.

These are **installed-source capabilities**, not a live `groups.capabilities`
receipt or an exercised model discussion. No room or worker was created. After
scoped provider authentication and policy acceptance, use the connected native
Group Chat client/RPC with the minimum roster; preserve native room/event IDs in
the existing Olympus ledger. Native room conversation/approval records are not
self-authenticating Olympus execution grants: Olympus remains authority for the
mission, Lead, approved scope and immutable decisions. Do not duplicate chat
transport or treat a native conversational approval as privileged host authority.

## Telegram/group-chat routing gates

Installed Telegram support is a bundled platform plugin under
`/opt/hermes/plugins/platforms/telegram`; no installation is needed for this
preparation. Source capability does not prove an existing bot is connected or that
any particular group is authorized.

1. **Choose transport and target runtime explicitly.** Use either a profile-owned
   bot or a shared receiving bot routed to an Olympus profile. Multiplex runtime
   routes are gated by `gateway.multiplex_profiles` and a served target profile.
   Duplicate polling of the same bot token is not a routing strategy. The receiving
   bot's transport/authorization scope remains distinct from the routed runtime;
   replies use the receiving transport, not an arbitrarily selected sibling bot.
2. **Supply verified IDs, never guessed ones.** The host needs the receiving
   `bot_profile`, actual target profile name, platform `telegram`, observed `chat_id`
   (negative group/supergroup ID), optional forum `thread_id`, and any intended
   `user_id` restriction. Obtain them from existing trusted inbound runtime
   evidence or a user-authorized fresh message, not a title, invite link, topic
   name or fabricated example. No IDs or tokens were retrieved in this pass.
3. **Keep routing separate from permissions.** Real route fields are `name`,
   `platform`, `profile`, `guild_id`, `chat_id`, `thread_id`, `user_id`, `enabled`,
   `bot_profile`; IDs should be quoted strings. Declared discriminators are ANDed;
   specificity is user > thread > chat > guild, with first match for ties.
   `bot_profile` must match the receiving bot's owner (`default`/omitted denotes
   the default bot). A missing/unserved target rejects rather than granting access.
   A route is not an authorization allowlist.
4. **Approve the narrow receiving-bot access policy.** Inspect the existing scoped
   `allow_from`/`TELEGRAM_ALLOWED_USERS`, group-only
   `group_allow_from`/`TELEGRAM_GROUP_ALLOWED_USERS`, and
   `group_allowed_chats`/`TELEGRAM_GROUP_ALLOWED_CHATS`. A chat-level grant admits
   members of that group; do not add it thinking it restricts access to one user.
   Separate `allowed_chats`, `allowed_topics`, `ignored_threads`, `require_mention`,
   `exclusive_bot_mentions`, and free-response chat/topic filters can suppress a
   reply even after authorization. Check the effective scoped settings rather than
   widening allowlists or turning on guest/free-response access by default.
5. **Telegram-side visibility requires user/admin input.** For ordinary group
   traffic the user may need BotFather privacy disabled (then remove/re-add the
   bot), or group-admin promotion. For least-privilege mention-only use, start with
   a fresh explicit mention/reply and the exact known bot username. The bot must
   have permission to send in that group/topic. No bot token should be pasted into
   chat. Other-bot traffic has separate `allow_bots`/`bots_require_mention`/loop
   controls and is not required for Olympus profile delegation.
6. **Hot-serve is not general route hot reload.** `run_profile_reconcile.py`
   supports profile add/remove and secondary-profile config/credential rescans,
   via a control-socket rescan and a 30-second safety watcher. Changed secondary
   adapters may reconnect; active launch-profile changes are excluded from that
   changed-profile list. Inbound matching reads `runner.config.profile_routes`,
   loaded with the runner; no route-table hot-reload path was established in the
   inspected source. SIGUSR1 / service `reload` is explicitly a graceful
   **restart**, not an in-process config reload. Do not invoke it under the current
   no-restart authorization. Route activation remains gated on a supported apply
   path verified for the specific field and explicit user approval if restart is
   necessary; creating profiles alone does not establish live routing.

Required user decisions before activation: receiving bot/profile topology, target
profile mapping, verified sender/chat/topic IDs, whether access is sender-scoped
or whole-group, mention-only versus ordinary traffic, permission to change any
policy or Telegram-side privacy/admin setting, and authorization for a fresh
end-to-end test. A group mention invokes a conversational runtime, **not**
automatic Kanban intake. Wiring authenticated channel intent to this host adapter
is a separate gate; no Telegram/model/provider call or route change occurred here.

## Evidence and verification

Primary installed-source references, resolved under `/opt/hermes`:

- `hermes_cli/kanban_parser.py`: `_SPECS`, `build_parser` (actual flags).
- `hermes_cli/kanban.py`: `_cmd_create`, `_cmd_show`, `_cmd_list` (stdin body,
  show JSON schema, list recomputation).
- `hermes_cli/kanban_output.py`: `_TASK_DICT_FIELDS`, `_SHOW_RUN_FIELDS`.
- `hermes_cli/kanban_db.py`: `create_task`, `_inherit_notify_subs` (source review
  only; not imported by the adapter or opened as a database).
- `gateway/kanban_watchers_notifier.py`: `_WAKE_KINDS` and notification delivery.
- `gateway/profile_routing.py`: `ProfileRoute`, `parse_profile_routes`, matcher.
- `gateway/run.py`: `_profile_name_for_source`, runner initialization,
  `_start_gateway_make_restart_signal_handler`.
- `gateway/run_profile_reconcile.py`: signature watcher, `reconcile_served_profiles`.
- `gateway/authz_mixin.py` and `gateway/platforms/base.py`: transport provenance,
  receiving-profile authorization, source building and delivery boundaries.
- `plugins/platforms/telegram/adapter.py`: `_apply_yaml_config`, group filters,
  `_should_process_message`, mention and bot-traffic gates.

Current authoritative references:
[Native Kanban](https://hermes-agent.nousresearch.com/docs/user-guide/features/kanban)
and [Telegram](https://hermes-agent.nousresearch.com/docs/user-guide/messaging/telegram).
Installed source was used to constrain this version-specific preparation.

Verification: `python -m unittest discover -s tests -p test_native_kanban.py -v`
exercises the public adapter seam using an injected subprocess runner, plus the
real existing Intake/Council/PlanningRoom in a temporary dedicated mission ledger.
No native board fixture is created. Read/create argv were also parsed by the
installed `kanban_parser.build_parser` under a parent `argparse` parser, **without
calling a command handler**; parsed create had `initial_status='blocked'`,
`triage=False`, `goal_mode=False` and the expected assignee/dependencies/body stdin.
There has been no live board read/write, dispatch, notification, Telegram delivery,
provider invocation, service restart or global configuration change in this pass.
