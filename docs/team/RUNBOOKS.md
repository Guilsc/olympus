# Connecting Olympus to Hermes

The public checkout is an integration package. The live gateway, its identity provider, its patched Kanban panel and its private data are host dependencies. Use a separate staging instance before replacing a working deployment.

## Prepare a compatible host

1. Start with Linux, a compatible Hermes Agent environment and its own Python interpreter. The reference deployment uses Hermes 1.1.1. Check imports for `gateway`, `hermes_cli`, `hermes_state`, `persistence_assembly` and `agent.runtime_scope`. Native components also use `httpx`, `python-dotenv` and `ruamel.yaml`.
2. Review the expected mounts. The reference host uses `/rescue` for the Hermes home and `/opt/workspace/olympus` for this repository. Keep the eight profile homes separate and match their IDs to [the role directory](../../OLYMPUS_ROLE_DIRECTORY.md). Register the native `olympus` Kanban board and verify access without enabling an autonomous dispatcher.
3. On Core, verify the permanent room named **Planning Room**, ID `olympus-specialists`. Its six specialist members must match [council.py](../../olympus/council.py). Verify the installed grilling method under the Olympus Hermes profile and the native Kanban Decomposer API. A missing or mismatched room requires an operator decision.
4. Review `WORK`, `ALLOWED` and `PROJECT_NAMES` in [existing.py](../../olympus/existing.py) against the host. The public example omits private project mappings. A display alias alone grants no write permission. Review the artifact directory and project catalog paths in [approval_bridge.py](../../olympus/approval_bridge.py).
5. To enable the private Wiki reader, configure the trusted HTTPS endpoint in the gateway process as `OLYMPUS_KNOWLEDGE_MCP_URL`. Supply `SHARED_CAPABILITIES_MCP_TOKEN` through the protected Hermes home environment file. Verify the Universal Knowledge V4 discovery contract. Never put token values in the repository. Confirm external source and provider cost policy before live use.

## Host callbacks

- Invoke `await olympus.chat_router.claimed(ref, row, event)` only for authenticated owner input at the gateway's viewer boundary. Exclude internal events, unattended work, finite turns and Kanban callbacks. Pass through a `None` result to normal handling. If Olympus answers, persist the exchange once against its admission ID and avoid launching a second handler. Stop on routing errors.
- Forward explicit, authenticated review decisions from the host dashboard to `olympus.approval_bridge.on_card`. Bind the review card and version. Free-form comments are not approvals. The host-side adapter is maintained with the gateway and panel. See [the integration tests](../../tests/test_approval_bridge.py).
- Keep the board, conversation receipts, journal, approval history and session databases on durable storage. Never copy another user's working state as a sample.

### Dashboard decision mapping

Maintain the gateway hook and the Kanban plugin alongside the host. In the plugin’s `_oly_comment` callback, check the authenticated owner and trusted interactive session before calling the bridge. Never derive authority from comment text, a display name or an assignee. Pass the actual review card ID. The bridge verifies the originating session, card contents, dependencies and active version.

| Whole comment on the active review card | Bridge call after authorization |
| --- | --- |
| `approve` or `aprovo` | `on_card(tid, "approve", version)` |
| `adjust Include the row number` or `ajuste Inclua o número da linha` | `on_card(tid, "adjust", version, feedback=feedback)` |
| `reject and restart` or `rejeito` | `on_card(tid, "reject", version)` |

The reference callback also accepts `request changes`, `reject` and `rejeito e reiniciar`. It accepts a 12-digit hexadecimal version after the command and before any feedback. Pass `None` if omitted so the bridge resolves the active card. Require nonempty feedback for adjustments. Preserve ordinary comments. Reject unauthorized decisions and surface stale decisions as conflicts. Never redirect an old decision to a newer card.

A gateway can retain imported handlers. Install the matching callbacks before activation and verify the loaded version in staging. Keep older pending reviews separate. Legacy previews lack the new reviewer receipts and must never be presented as having passed both checks.

## Check and roll back

Run the [offline quick start](../../README.md#try-it-locally) first. Then run the same test discovery command inside a disposable Hermes environment with the gateway source and project on the Python path. The host panel fixture requires the matching Kanban plugin. Check skip counts and investigate failures before promotion.

In staging, confirm the Core bypass, a pending route with no card, a blocked admission, one solo task, a discussion with two assigned profiles and a revision on the original thread. Confirm that a draft with a correctable omission returns to the author without creating a decision card. After both reviewers accept the replacement, check that a request for changes invalidates the old card. Verify duplicate suppression, cancelled and stale reviews, project conflict handling and delivery to the origin. Use fixtures before model-backed work. A green offline run does not certify provider quotas, identity, routing or live delivery.

Before cutover, record the source revision and back up host configuration and consistent database copies. Stop overlapping dispatchers. Roll back to the earlier code and matching configuration if readiness, room membership, approval or session checks fail. Reconcile any in-flight cards before resuming. Preserve newer operator work and do not replay an uncertain external action.
