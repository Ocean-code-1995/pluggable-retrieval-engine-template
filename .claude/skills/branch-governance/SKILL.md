---
name: branch-governance
description: Choose working branches, PR destinations and merge checks for this single-main template.
---

# Branch Governance

Inspect `git status -sb`, local refs, remotes and any available repository rules. A fresh export may have no Git state or remote. Use the user's chosen destination. Preserve existing edits and reuse an appropriate branch.

After initial setup, use short-lived branches from current main. Choose the prefix by change type for every contributor, including coding agents. Validate with `make check-branch`. Target main and follow the [branch guide](../../../docs/development/branching.md). Keep branch names distinct from commit types.

Before publishing, review the base-to-head diff and checks for the exact head. Confirm conversation resolution, any required approvals and a valid squash title. Never bypass checks or rewrite protected history. Treat commits, pushes, merges, tags, deletion and remote settings as separate actions within the user's authorization. Report unavailable checks explicitly.
