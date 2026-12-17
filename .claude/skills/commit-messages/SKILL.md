---
name: commit-messages
description: Draft or check commit subjects and PR titles from the relevant Git diff.
---

# Commit Messages

For a commit inspect `git diff --cached --stat` and `git diff --cached`. For a PR compare its head with the merge base of the intended target. In a new checkout distinguish untracked files from staged changes. If nothing is staged, label suggested messages as provisional.

Choose the type by the effect on users. Describe one outcome with a lowercase imperative verb and an optional component scope. For example, `fix(fusion): preserve source scope during reranking`. Use `!` for incompatible changes and give callers a migration path in the body. Explain surprising tradeoffs or reindexing requirements.

Follow [commit conventions](../../../docs/development/commit-conventions.md). Validate the exact subject with `make check-commit-msg MSG="docs(api): explain citation checks"`. A valid pattern cannot judge intent. Suggest separate commits for independent changes. Respect the user's staging and publishing scope.
