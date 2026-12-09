# Issue tracker: GitHub

Issues live in GitHub Issues for `khanhf-ng820/assistant_core_lab`. Use the `gh` CLI.

## Conventions

- **Create an issue:** `gh issue create --title "..." --body "..." --assignee khanhf-ng820 --label enhancement --label feat`
  - Existing labels in use: `enhancement`, `feat`, `docs`, `service`, `bug`.
- **Read / list / update:** `gh issue view <n>`, `gh issue list`, `gh issue comment <n>`, `gh issue close <n>`.
- **Pull requests:** `gh pr create --body "Closes #<n>" --assignee khanhf-ng820 --reviewer <rotation reviewer> --label ...`.
  Disclose any AI use in the PR body and in `docs/ai-use-log.md`.

## PRs as a request surface

Off. Only issues are triaged as requests; external PRs are not part of the queue. Flip this to on here if that changes.
