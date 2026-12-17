# Branches and pull requests

Use one long-lived branch, `main`. On an empty repository the maintainer first publishes an initial commit. A template ZIP has no Git metadata. Create a new repository or use a template-generated checkout before installing hooks.

## Daily workflow

1. Inspect `git status -sb`, remotes and local branches. Preserve unrelated work. Start a short-lived branch from updated main or reuse the appropriate working branch.
2. Run `make check-branch`. It validates the current name as a PR source. On main it should fail. Use one prefix and a lowercase slug with digits and single hyphens.
3. Review the staged diff and use [commit conventions](commit-conventions.md). Run `make pre-push` and open a PR against main. Describe effects, checks, compatibility and rollout.
4. Review the current head, resolve conversations and squash merge with the validated PR title. Remove the merged branch when authorized. Tag accepted releases using semantic versions.

| Change | Example |
|---|---|
| Feature | `feature/document-filter` |
| Defect | `fix/citation-scope` |
| Tests | `test/encoder-batches` |
| Documentation | `docs/token-scoring` |
| Refactoring | `refactor/index-router` |
| Performance | `perf/packed-vectors` |
| Maintenance and CI | `chore/check-workflows` |

## Hosting setup

After publishing the initial branch, enable squash merges, choose PR titles as the default squash subject, and protect main against direct pushes, deletion and force pushes. Require conversations to be resolved and select the checks **Validate PR route**, **Check commit messages and title**, **Secret scan** and **Verify template** after they have run. Decide independent review counts according to team size. Apply these settings per repository.

The workflows validate PR names, target, titles and non-merge commits. They cannot establish where a branch was originally created or prevent direct pushes by themselves. CI also runs after updates to main. Manual model evaluation requires a trusted main revision and explicit approval of the pinned model code.
