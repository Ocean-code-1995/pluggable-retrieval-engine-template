# Engineering conventions

Follow the [import boundaries](../architecture/overview.md#dependency-rules). Prefer small protocols with injected dependencies. Use a base class when it owns a reusable algorithm and explicit extension points. Keep configuration and vendor imports at the boundary. Publish wire changes through the independent contracts package.

| Change | Start with | Verify |
|---|---|---|
| New source | Connector and canonical contracts | Replay, conflicting IDs, oversized paragraphs and source isolation |
| New encoder | Adapter, capabilities and profile | Token limits, representation shapes, revisions, storage compatibility |
| Ranking | Strategy and scorer | Ties, empty inputs, filters, exact numerical examples |
| Tool | Tool contract and SDK routing | Permissions at discovery and invocation, bounded evidence |
| Automation | scripts and a small Make wrapper | Valid and invalid inputs, portability, clean checkout |

Follow [contributor checks](../../CONTRIBUTING.md). Use [feature plans](../templates/feature-plan.md) for cross-layer changes. Record durable [architecture decisions](../templates/architecture-decision.md) in docs/decisions. Use a [benchmark report](../templates/benchmark-report.md) for measured quality claims.
