---
name: feature-planning
description: Plan substantial features, interface changes, migrations or cross-layer work and track acceptance criteria.
---

# Feature Planning

Use the [feature plan](../../../docs/templates/feature-plan.md) for multi-step changes. A focused fix can use a short inline plan. Check existing plans and the user's stated priorities before creating another.

Identify inputs and outputs, affected protocols, configuration, migration and rollback costs. Define measurable acceptance criteria including synthetic failures. For ranking changes identify the comparison dataset and baseline. Order steps so each can be verified independently.

Track completed work with evidence and call out unresolved decisions. Honor any requested review gate. When implementation is already authorized, proceed within scope. After acceptance move durable decisions into architecture or operations docs and retire temporary checklists when appropriate.

Follow the [Python coding standards](../../../docs/development/python-coding-standards.md). Include documentation, full signatures and strict type checking in acceptance criteria for Python changes.
