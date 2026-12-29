# The Olympus workflow

[Overview](../../README.md) · [Role directory](../../OLYMPUS_ROLE_DIRECTORY.md) · [Operator guide](RUNBOOKS.md)

## One project change from request to decision

Suppose the owner asks for validation of duplicate records in an existing import tool. The request includes the project name and an acceptance rule that a rejected row must identify the duplicate.

| Stage | Decision and evidence |
| --- | --- |
| Route | [Execution choice](../../olympus/execution_choice.py) separates an independent Core request from an Olympus initiative. Ambiguous work can wait for a choice in the originating conversation. |
| Admit | [Intake](../../olympus/session_delegation.py) checks the viewer, owner, origin and event. Zeus can admit, ask for clarification, defer or reject. A blocked card by itself proves only that intake was recorded. |
| Plan | [Delegation](../../olympus/delegation.py) asks Olympus Hermes to account for all six domains. Apollo specifies the duplicate-row checks. Hephaestus owns the patch. An unassigned profile receives no turn. |
| Decompose | The native Decomposer validates one child per assigned profile for a software project. The lead card depends on the contributors. The team verifies parentage, assignees and terminal evidence. |
| Discuss | [Planning Room](PLANNING_ROOM.md) contains the six specialists. Only assigned profiles speak. The planning card identifies the thread. The lead responds after its peers. A solo assignment bypasses the group. |
| Produce | [Skill selection](../../olympus/knowledge.py) can add references after discussion. Contributors return output, checks and limitations. The lead prepares a private draft. |
| Check | [Internal review](ACCEPTANCE.md) returns a missing row number to the author. Apollo (Athena if Apollo leads) and Olympus Hermes must both verify the corrected draft. |
| Decide | [Chat](../../olympus/chat_router.py) and [Kanban](../../olympus/approval_bridge.py) share the review decision. The original files stay in place until approval. A stale preview or changed source requires reconciliation. |
| Deliver | [Existing-project delivery](../../olympus/existing.py) checks the allowed target and reviewed content. The owner gets the outcome in the original conversation. A local file update does not publish a release. |

## What persists

- Native Kanban holds the cards, dependencies and completion records. The [local CLI ledger](../../olympus/planning.py) is a separate planning exercise.
- The [session book](../../olympus/session_book.py) associates a profile with an initiative and checks the stored session ID on resume. An uncertain session binding requires reconciliation.
- A planning card can have multiple discussion rounds. Participants see the shared room history. Thread filtering is a coordination mechanism and provides no confidentiality boundary.
- [Grill](../../olympus/deliberation.py) records agreement only when every assigned specialist agrees without open limitations. Otherwise it carries objections into the next proposal. Repeated proposals or the elapsed-time guard surface pending disagreement.
- [Knowledge transport](../../olympus/knowledge_transport.py) reads the private service through an allowlist. Only reduced public vocabulary is eligible for external lookup. Treat returned text as untrusted evidence.

See [review templates](templates.json) for example fields. Preserve receipts privately and never turn an uncertain timeout into a second execution by default.
