# ![Olympus · Eight profiles, one final decision](docs/assets/olympus.svg)

[![Repository checks](https://github.com/Guilsc/olympus/actions/workflows/validate.yml/badge.svg?branch=main)](https://github.com/Guilsc/olympus/actions/workflows/validate.yml)
[![License MIT](https://img.shields.io/badge/license-MIT-2d3142)](LICENSE)

**Olympus** coordinates eight Hermes profiles around one request. The team checks its work before you decide whether to accept it.

Ask for a CSV importer that flags duplicate rows. <img src="docs/assets/gods/apollo.svg" width="22" height="22" alt="" align="middle">&nbsp;Apollo defines what counts as a duplicate, <img src="docs/assets/gods/hephaestus.svg" width="22" height="22" alt="" align="middle">&nbsp;Hephaestus builds the importer and <img src="docs/assets/gods/aphrodite.svg" width="22" height="22" alt="" align="middle">&nbsp;Aphrodite writes the error message. If the draft misses the row number, the reviewers send it back to the team. You see the corrected version and its checks in the conversation where you asked.

[Try it locally](#try-it-locally) · [Meet the team](#meet-the-team) · [Review a result](#your-final-decision) · [Connect Hermes](docs/team/RUNBOOKS.md) · [Changes](CHANGELOG.md)

![Hermes Core can continue directly or route through Zeus and Olympus Hermes to one lead among six specialists](docs/assets/architecture.svg)

## Choose who handles a request

Hermes Core hosts the projects and receives the request. <img src="docs/assets/gods/hermes.svg" width="22" height="22" alt="" align="middle">&nbsp;Olympus Hermes is a separate profile that coordinates the team once <img src="docs/assets/gods/zeus.svg" width="22" height="22" alt="" align="middle">&nbsp;Zeus admits an initiative. In an integrated owner session, use an explicit prefix to choose a route.

| Message | What happens |
| --- | --- |
| `Core: summarize this design` | The native Hermes session handles the request directly. |
| `Olympus: create a project to validate CSV imports` | <img src="docs/assets/gods/zeus.svg" width="22" height="22" alt="" align="middle">&nbsp;Zeus checks scope and authority. <img src="docs/assets/gods/hermes.svg" width="22" height="22" alt="" align="middle">&nbsp;Olympus Hermes assigns the work. |
| `Equipe Olympus` | Shows the team and its responsibilities without launching a task. |
| `Crie um guia de importação` | An unassigned work request can prompt a choice. Reply `Core` or `Olympus` in that conversation. |

The router keeps the pending choice for up to 24 hours. It creates no card while waiting. A continuation stays with its initiative. Approval applies to the specific preview under review.

## Meet the team

Two profiles govern and coordinate the initiative. The six specialists share one permanent **Planning Room**. Only those assigned to the initiative take part in its discussion.

| Profile | Accountable for | Example |
| :---: | --- | --- |
| <img src="docs/assets/gods/zeus.svg" width="50" height="50" alt="" align="middle"><br>[Zeus](config/governor.md) | Scope, authority and admission | Separate a request to draft a release from permission to publish it. |
| <img src="docs/assets/gods/hermes.svg" width="50" height="50" alt="" align="middle"><br>[Olympus Hermes](config/orchestrator.md) | Lead selection, dependencies and handoffs | Assign an API rollout to engineering and assign a separate owner for acceptance criteria. |
| <img src="docs/assets/gods/apollo.svg" width="50" height="50" alt="" align="middle"><br>[Apollo](config/domain_owners/professional_delivery.md) | Business outcomes, requirements and UAT | Specify how a duplicate import should be reported. |
| <img src="docs/assets/gods/athena.svg" width="50" height="50" alt="" align="middle"><br>[Athena](config/domain_owners/research_learning.md) | Research and evidence | Compare conflicting sources and identify what is still unknown. |
| <img src="docs/assets/gods/hephaestus.svg" width="50" height="50" alt="" align="middle"><br>[Hephaestus](config/domain_owners/systems_automation.md) | Software, infrastructure and automation | Implement a migration with regression tests and a rollback path. |
| <img src="docs/assets/gods/aphrodite.svg" width="50" height="50" alt="" align="middle"><br>[Aphrodite](config/domain_owners/creative_media.md) | Design, content and media | Design the error state and write the recovery instructions. |
| <img src="docs/assets/gods/hestia.svg" width="50" height="50" alt="" align="middle"><br>[Hestia](config/domain_owners/personal_life.md) | Personal planning and routines | Build a travel plan around time, budget and accessibility. |
| <img src="docs/assets/gods/prometheus.svg" width="50" height="50" alt="" align="middle"><br>[Prometheus](config/domain_owners/experimentation.md) | Experiments and uncertainty | Compare two approaches with a measurable stopping rule. |

The [role directory](OLYMPUS_ROLE_DIRECTORY.md) explains the boundaries. The [machine-readable registry](config/team/roles.json) defines the roles. A profile name grants no permissions by itself.

## From request to review

![Zeus admits the request, Hermes assigns specialists and two reviewers check the work before the requester decides.](docs/assets/workflow.svg)

**Kanban tracks the work.** Each participating profile reuses its session for the initiative. The planning card identifies the discussion thread in the permanent room.

- **One specialist** works directly in the assigned session.
- **Multiple specialists** challenge the proposal in Grill rounds. The lead responds to objections. Any remaining disagreements go into the internal review.
- **Software projects** use the native Decomposer. <img src="docs/assets/gods/hephaestus.svg" width="22" height="22" alt="" align="middle">&nbsp;Hephaestus leads, <img src="docs/assets/gods/apollo.svg" width="22" height="22" alt="" align="middle">&nbsp;Apollo defines acceptance criteria, and the lead task depends on the contributors.

### What happens before you see a draft

<img src="docs/assets/gods/hermes.svg" width="22" height="22" alt="" align="middle">&nbsp;Olympus Hermes compares the result with the original request, <img src="docs/assets/gods/zeus.svg" width="22" height="22" alt="" align="middle">&nbsp;Zeus’s criteria, the Planning Room discussion and any feedback you supplied. <img src="docs/assets/gods/apollo.svg" width="22" height="22" alt="" align="middle">&nbsp;Apollo checks the requirements and acceptance evidence independently. If he leads the work, <img src="docs/assets/gods/athena.svg" width="22" height="22" alt="" align="middle">&nbsp;Athena takes the independent review. Both reviewers must accept the same version before Olympus opens a decision card.

A correctable gap goes back to the assigned specialists. A repeated draft or unresolved blocker can go to <img src="docs/assets/gods/zeus.svg" width="22" height="22" alt="" align="middle">&nbsp;Zeus for a different approach or a hold. Neither check can be waived. If only you can supply a missing fact, Olympus asks in the original conversation. Answering that question never approves a draft.

### Your final decision

Use the original conversation **or** the authenticated Kanban review card. Both refer to the same version. You only need to decide once per version.

| Decision | Example reply | Result |
| --- | --- | --- |
| Approve | `approve` | Deliver the reviewed answer, file, new project or existing-project change. |
| Request changes | `adjust Include the duplicate row number` | Retire the preview, reuse the initiative and sessions, then run both checks again. |
| Reject and restart | `reject and restart` | Archive the attempt and submit the original request for a new, linked admission. |

A superseded card cannot approve a new version. If a target file changes after review, Olympus stops before overwriting it. Approval covers the reviewed result only. Deployment requires its own authority.

[Trace a request](docs/team/README.md) · [See the review loop](docs/team/ACCEPTANCE.md) · [Inspect the room contract](docs/team/PLANNING_ROOM.md)

### Follow a Grill discussion

Open **Bots → Planning Room** in Hermes. Watch for the planning card ID, round and speaker position. Each completed reply shows the specialist’s position, checks and limitations. The next speaker is named while the round is open. The final reply indicates whether everyone agreed. The room refreshes on the client’s normal schedule.

Reading the discussion requires no message or extra model call. Olympus publishes each validated reply in its own settled transaction, so earlier replies remain visible if a later turn fails. Only a full round can establish consensus. The approval step and the final delivery still use the original conversation.

## Skills and knowledge

![Role focus, assignment-specific skill selection, lightweight Grill turns and prioritization after four distinct initiatives](docs/assets/knowledge.svg)

Each profile starts with a short role focus. The planner selects relevant skills for the assignment. The Wiki adapter checks the primary knowledge source and can consult AgentWikis for public topics. Review turns see skill identifiers, keeping full excerpts out of the debate. Specialists can request additional skills before production.

The selector shares an 8,000-character excerpt budget across matches without a fixed skill count. Four distinct initiatives with recorded use can raise a matching skill in that profile’s ranking. This does not install a package or expand access. See [knowledge selection](olympus/knowledge.py) and [the runtime boundaries](CURRENT_OPERATING_MODE.md).

## Try it locally

Use Linux and Python 3.13. This example uses the local planning ledger and runs without account credentials, model calls or a gateway.

```bash
git clone https://github.com/Guilsc/olympus.git
cd olympus
python3 -m unittest discover -s tests -v
python3 -m olympus registry
```

Plan a small business research task and inspect its participants.

```bash
demo=$(mktemp -d)
printf '%s\n' 'Identify potential partners and check the evidence for each.' > "$demo/request.txt"
python3 -m olympus plan \
  --ledger "$demo/missions.sqlite3" \
  --source-id partner-research-01 \
  --intent-file "$demo/request.txt" \
  --lead-owner professional_delivery_owner \
  --capability professional.business_prospecting \
  --capability research.web_search
```

The JSON reports `native_execution_active: false`. Repeat the same command with the same source ID to read the same plan. The ledger is a local demonstration. A connected installation uses native Hermes Kanban.

## Repository map

| Start here | What to inspect |
| --- | --- |
| [Routing](olympus/execution_choice.py) · [Chat](olympus/chat_router.py) | Owner input, pending choices, duplicates and revisions |
| [Admission](olympus/team_workflow.py) · [Delegation](olympus/delegation.py) | Blocked intake, verified receipts, assignments and previews |
| [Room](olympus/council.py) · [Grill](olympus/deliberation.py) | Membership, decomposition, turns and disagreement |
| [Internal review](olympus/internal_review.py) · [Review tests](tests/test_internal_review.py) | Evidence, rework, escalation and version checks |
| [Sessions](olympus/session_book.py) · [Approvals](olympus/approval_bridge.py) | Resumption and review across chat and Kanban |
| [Team policy](config/team/policy.json) · [Operator guide](docs/team/RUNBOOKS.md) | Permissions, deployment prerequisites and recovery |
| [Tests](tests/) · [CI](.github/workflows/validate.yml) | Offline checks and host-specific fixtures |

## Deployment status

**Universe_OS v1.0 · 29 December 2026** covers the Olympus approval workflow on Hermes Agent 1.1.1. The gateway hook, authenticated profiles, native board, persistent room and knowledge service belong to the host. GitHub Actions validates the repository. Cloning or pushing this repository does not provision a server or authorize background execution.

Start with the [current operating mode](CURRENT_OPERATING_MODE.md). The [foundation](docs/foundation.md), [architecture history](docs/architecture.md) and [earlier validation records](docs/validation/) explain previous milestones.

## Project policies

External contributions are currently paused. See [contributing](CONTRIBUTING.md), [private security reporting](SECURITY.md) and the [MIT license](LICENSE).

### Artwork

The eight emblems match the active Olympus profiles in Hermes. The banner and diagrams feature Zeus, Hermes, Hephaestus and Athena from [Hermes Pantheon](https://github.com/Adolanium/hermes-pantheon) v0.5.0 by Adolanium ([MIT license](docs/assets/PANTHEON-LICENSE.txt)).
