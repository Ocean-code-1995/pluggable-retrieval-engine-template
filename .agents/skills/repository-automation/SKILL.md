---
name: repository-automation
description: Add or revise Make targets, hooks, workflow jobs, developer scripts or generated skill copies.
---

# Repository Automation

Inspect `make help`, the relevant make fragment and its callers. Keep the root Makefile an index. Give new targets a help comment and a phony declaration. Use Python under scripts for reusable behavior and resolve paths relative to the script. Keep runtime code in its package.

Use argument arrays, explicit failure codes and UTF-8. Treat PR fields as data. Use read-only permissions, avoid persisting checkout credentials and keep model inference manual. Run success and failure cases in a disposable checkout, including the no-commit case. Validate changed hook stages and workflow triggers.

Edit .agents/skills only. Use `make sync-skills` then `make check-skills`. Review new dependencies and the lockfile. See [contributor commands](../../../CONTRIBUTING.md).

Follow the [Python coding standards](../../../docs/development/python-coding-standards.md). Include scripts and workflow tests in strict type checking. Run make typing-report and make check. Exercise coverage checks on both complete and deliberately incomplete synthetic files.
