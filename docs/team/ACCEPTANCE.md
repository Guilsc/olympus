# From Planning Room to an owner decision

Olympus Hermes compares the original submission, Zeus’s acceptance criteria, owner feedback, specialist limitations and final draft. Apollo checks the deliverable independently. When Apollo leads, Athena checks the evidence instead. The reviewer and Hermes must both return a successful native receipt for the same candidate. Neither a Grill vote nor a completed production card authorizes delivery.

The internal record stays under the originating conversation. Each criterion, open objection and specialist limitation needs an evidence entry from both reviewers. Reviewers distinguish static inspection from executed tests. The gateway never executes untrusted drafts. Missing mandatory execution evidence requires escalation.

Hermes sends correctable findings to the same specialists in the existing Planning Room thread. A solo assignment returns to its author. Every revision goes through both checks. Repeated drafts, repeated findings or elapsed execution budget trigger Zeus. Zeus may redirect work, ask a question reserved for the owner or hold delivery. Zeus cannot waive either review. No preset round count grants approval.

The first draft goes to internal review. The author can submit it before a reviewer responds. On internal rework, Olympus verifies the lead’s native response and prompt against the turn journal, then includes the previous draft excerpt, feedback and receipt digests in the next version’s review context. This proves a handoff only. Both reviewers must still check the result and any required execution evidence.

## How a draft reaches the requester

```mermaid
flowchart TD
    A["Zeus admits the initiative"] --> B["Assigned specialists prepare a draft"]
    B --> C["Apollo or Athena checks the evidence"]
    C --> D{"Olympus Hermes checks scope and both verdicts"}
    D -->|Both ready| E{"Requester decides on this version"}
    D -->|Correctable gap| B
    D -->|Owner input needed| F["Ask in the original chat"]
    F -->|Answer| B
    D -->|Stalled or escalated| G{"Zeus reviews the blocker"}
    G -->|New approach| B
    G -->|Clarify| F
    G -->|Hold| H["Pause delivery"]
    E -->|Approve| I["Deliver to the original destination"]
    E -->|Request changes| B
    E -->|Reject and restart| J["Archive attempt and link a new initiative"]
    J --> A
```

## Owner controls

| Intent | Chat or authenticated card comment | Effect |
| --- | --- | --- |
| Approve | `approve` or `aprovo` | Deliver only the reviewed version |
| Request changes | `adjust` or `ajuste` followed by feedback | Retire the old version, reuse the initiative and sessions, repeat review |
| Reject and restart | `reject and restart` or `rejeito` | Archive the previous attempt, admit the original request through Zeus with a new linked identifier |

During clarification, answer in the originating conversation with `answer: …` or `resposta: …`. This supplies context only. A pending internal review has no actionable approval card. After a quota refusal, `resume` or `retomar` can resume a review with saved receipts. An uncertain native submission stays blocked for reconciliation.

## Operations

Check the current conversation record, review-history and turn receipts together. Preserve the decision journal and session book. The version binds the draft to its origin, criteria, review cycle and reviewer receipts. Independent checks run as finite native turns using the original profile sessions. Each successful cycle adds two reviewer calls plus any necessary rework. Operator reconciliation is required for ambiguous submissions or unresolved governance holds.
