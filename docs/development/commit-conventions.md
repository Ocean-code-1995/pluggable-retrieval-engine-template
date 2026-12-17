# Commit subjects and PR titles

Use `type(scope): summary`. Scope is optional. For an incompatible change put `!` immediately before the colon. The complete first line must fit in 72 characters. Use a lowercase imperative verb, one space between words, and no final period. Keep scopes lowercase with digits and single hyphens.

| Intent | Example |
|---|---|
| Capability | `feat(ingestion): accept prepared tables` |
| Repair | `fix(mcp): scope navigation to the current caller` |
| Explanation | `docs(theory): illustrate reciprocal ranks` |
| Behavior-preserving change | `refactor: isolate encoder construction` |
| Performance | `perf(index): batch candidate lookups` |
| Coverage | `test(sdk): verify retry behavior` |
| Automation | `ci: verify exported wheels` |
| Deployment | `infra: configure persistent volumes` |
| Packaging | `build(contracts): include schema resources` |
| Maintenance | `chore: update development dependencies` |
| Breaking interface | `feat(api)!: require source identifiers` |

Check `git diff --cached` before committing. For a PR inspect the entire change against the intended base. Explain consequential choices and breaking changes in the body, including how callers can migrate.

```sh
make check-commit-msg MSG="feat(fusion): combine independent rankings"
```

The [validator](../../scripts/git/check_commit_message.py) checks syntax and length. Review intent and verb choice manually. Multi-parent merge commits are excluded from the PR commit check. The PR title is always checked.
