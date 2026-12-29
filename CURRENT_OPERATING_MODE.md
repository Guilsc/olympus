# Current operating mode

**29 December 2026 · Owner-initiated Olympus work in Hermes**

Use [the team workflow](docs/team/README.md) for new initiatives and the [host guide](docs/team/RUNBOOKS.md) for integration. Hermes Core can handle a request independently. The Olympus route checks the owner and origin, admits work through Zeus, plans through Olympus Hermes and requires [two internal reviews](docs/team/ACCEPTANCE.md) before presenting a version for a single requester decision.

| Scope | Authority |
| --- | --- |
| Repository checkout | Inspect contracts, build local plans and run deterministic tests. |
| Authenticated native integration | Use the configured gateway, Kanban, profiles, assigned room turns and approved delivery paths. |
| Additional automation | Require explicit host policy and verification before enabling unattended workers, temporary helpers, external publication or Wiki writes. |

## Which source governs a decision?

- [Team roles](config/team/roles.json) define the eight profiles. The role examples in `config/` extend those responsibilities. Historical foundation examples and old YAML-only response formats describe their original validation context.
- [Team policy](config/team/policy.json) records the guarded operator baseline. Its earlier readiness labels and consultation budgets describe that baseline. It is not a live gateway status query. A shared dispatcher may exist independently.
- [The owner route](olympus/delegation.py) invokes only the assigned specialists. The [discussion loop](olympus/deliberation.py) checks agreement and repeated proposals between rounds and checks elapsed time before another round. The 600-second check is not a hard kill deadline.
- The operator policy's three-use evaluation and [the selector's](olympus/knowledge.py) four-initiative ranking serve different purposes. Neither installs skills automatically.
- Native execution still depends on effective permissions, cost eligibility and the owner's decision. An approved preview does not grant general deployment authority.

Earlier reports under `docs/v1.2`, `docs/validation` and the role-awareness ADR are historical. Preserve them when comparing revisions. Follow [the current release notes](CHANGELOG.md) for changes.
