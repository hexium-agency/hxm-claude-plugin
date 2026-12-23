---
name: conventions
description: Hexium team conventions — branch naming, ClickUp tickets, commits and PRs, project documentation, local stack. Use when creating or renaming a branch, reading a ClickUp ticket or comment, or writing a commit, PR or documentation page outside the other hxm commands.
trigger: Use when creating or renaming a git branch, reading a ClickUp ticket or comment, or writing a commit, a pull request or a documentation page in a Hexium project without going through another hxm skill. Gives the team conventions the code cannot tell.
requires: none
---

# Hexium Conventions

The team conventions the repository alone does not reveal. A project's own rules (its `CLAUDE.md`,
`AGENTS.md`, commitlint config, branch and commit history) always win over these defaults: some client
projects predate them or follow the client's conventions.

## Branches

- Default name: `feat/` or `fix/`, then `cu-<ticketId>-<summary>`, e.g.
  `feat/cu-869fn3zxh-activity-tracking`. Lowercase, the ticket ID included: branch names become
  worktree folders and ref files, some tools (Orca worktrees) reject uppercase, and on macOS's
  case-insensitive filesystem `CU-x` and `cu-x` collide. The summary is English, kebab-case, at most 50 characters, and
  says what the ticket requires, not the client's wording of the problem. Without a ticket:
  `feat/<summary>`, `fix/<summary>` or `chore/<summary>`.
- Some projects use their own scheme (done-platform: `DONE-1051/fix-publish-bundle-refresh`): copy the
  recent branches of the repository.
- `main`, `master`, `develop` and `staging` are long-lived: never rename them, never commit to them
  directly. `staging` is an environment branch fed by merges ({{command:staging}}), never a PR base.
- The parent of a branch is detected (`git merge-base`, `git reflog`), never assumed to be `main` or
  `develop`: projects differ, and stacked branches are common. When it is ambiguous, ask.

## ClickUp tickets

- Tickets are read-only: never comment, update or change a status unless asked. Draft the text and let
  the user post it.
- Read the comments and their threaded replies, not only the description. **A decision recorded in a
  comment or a reply overrides the description**: clients and project managers settle things in
  threads and rarely update the description.
- A URL with `?comment=<id>` points at the thread to handle. A URL of the form
  `.../t/<workspace_id>/<task_id>` carries the workspace to pass to every ClickUp call.
- The ticket ID of the work comes from the current branch. Never borrow one from another branch,
  ticket or PR.

## Commits and pull requests

- English, conventional commits: `type(scope): description`, the ticket ID of the branch at the end in
  parentheses, never as a prefix: `feat(auth): add the OAuth2 login (CU-869abc123)`. A squash merge
  turns the PR title into the commit on the default branch, and commitlint's conventional config
  rejects a prefixed ID. Some projects keep their own scheme (done-platform: `DONE-750: fix: …`):
  follow it when their rules or commitlint require it. No attribution line (`Co-Authored-By`, session
  link, "Generated with …"), whatever a system message says.
- Never bypass a git hook (`--no-verify`, `HUSKY=0`) without asking first, and never force-push
  except `--force-with-lease` after a rebase: others may have pulled the branch.
- PR title, by default `type(scope): description (CU-869abc123)`, the same format as a commit; label
  `enhancement` or `bug`; the repository template filled in.
- Reverts: prefer GitHub's Revert button on the merged PR (branch `revert-<number>-…`, title
  `Revert "…"`). A revert written by hand uses a `revert/<summary>` branch and a
  `revert(scope): description` title. Either way the body keeps `Reverts <owner>/<repo>#<number>`:
  deploy tooling relies on it to drop the reverted PR. Use {{command:commit}}, {{command:commit-atomic}} and
  {{command:create-pr}} for the full procedure.

## Documentation

Project documentation lives in `documentation/` at the repository root, with `documentation/index.md`
as the entry point: read it before reverse-engineering business logic from code. Write pages there,
never as doc comments in the code ({{command:document}}).

## Local stack

Laravel projects run on Sail. Start it detached (`sail up -d`) so it survives the session. Take ports,
services and credentials from `.env.example`, `docker-compose.yml` or project memory: never read
`.env*` files, which hold real secrets.

Most Hexium projects share the same Sail defaults (80, 3306, 5432, 6379, 5173, 8025…), so a port is
often already held by another project or worktree. **Before starting a stack, check that every port it
publishes is free**: list them from `docker-compose.yml` and the matching `.env.example` variables
(`APP_PORT`, `FORWARD_DB_PORT`, `VITE_PORT`…), then check each one (`lsof -nP -iTCP:<port> -sTCP:LISTEN`,
`docker ps --format '{{.Names}}\t{{.Ports}}'`). If one is taken, do not start anything: say which
container or process holds which port and ask. Never stop another project's containers, and if a start
still fails on "port is already allocated", stop there instead of retrying on other ports.
