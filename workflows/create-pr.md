---
name: create-pr
description: Create a pull request for the current branch via gh — ticket-based title and body following project conventions, detected base branch, repo PR template filled in
arguments: [--base <branch>] [--push] [instructions]
trigger: Use when the user asks to open, create or draft a pull request for the current branch. Checks the working tree, detects the base branch, writes a ticket-based title and body following the project conventions, fills the repository PR template and pushes before creating the PR through the gh CLI.
requires: gh
---

# Create Pull Request

Open a pull request for the current branch with `gh pr create`: the real parent branch as base, a
ticket-based title, the repository template filled in, the author as assignee and an `enhancement` or
`bug` label. Free-form instructions refine the title, the body or the language.

If a PR already exists for the branch (`gh pr view`), report its URL instead of creating a duplicate.

## Before creating

- **Working tree**: with uncommitted or untracked changes, stop and offer
  `{{command:commit-atomic}} --pr` (commits, pushes, then comes back here), `{{command:commit}}` or
  `{{command:commit-atomic}}`. A PR opened next to uncommitted work misses part of it.
- **Base branch**: `--base` if given. Otherwise detect the real parent with `git merge-base` against
  the long-lived branches and `git reflog`, never assuming `main` or `develop`. Drop the branches the
  project says are never a PR base (e.g. `staging`) before calling a tie ambiguous; if it still is,
  ask which base to target, because a PR on the wrong base shows someone else's commits.
- **Up to date**: after `git fetch`, if the branch is behind its base, say by how many commits and
  offer `{{command:rebase}}`.
- **Pushed**: push only with `--push` or "push" in the instructions (`git push -u origin <branch>`
  without an upstream); otherwise ask, together with any rebase offer. Never force-push, and never
  create the PR before the branch is on the remote.

## Conventions

Title format, title language and body language are resolved separately (a project may use an English
title and a French body), with this precedence:

1. The instructions.
2. The project's `CLAUDE.md`, `AGENTS.md` or memory.
3. The majority of the last merged PRs (`gh pr list --state merged --limit 10 --json title,body`):
   separator, prefix casing, ticket placement, languages.
4. Fallback: `type(scope): description (TICKET-ID)`, in English, the ticket ID at the end in
   parentheses and never as a prefix: a squash merge turns the title into the commit on the default
   branch, where commitlint's conventional config rejects a prefixed ID.

Following a convention is expected, not a deviation to report.

## Title and ticket

Take the ticket reference from the branch name (case-insensitive), then from the branch's commits. A
prefixed ID (`CU-869abc123`, `DONE-750`) is used as is, prefix uppercased and ID casing kept. A bare
token matching the tracker's ID shape gets that tracker's prefix; ordinary words in the branch name are
never IDs. Without a reference, never borrow an ID from another branch, PR or ticket: ask for the
ticket, and use a conventional title derived from the commits only if the user says there is none.

With the ClickUp MCP server, resolve the ticket URL (custom IDs included) and link it in the body.
Pass a workspace ID to every call accepting one: the one from a known ticket URL, otherwise each
workspace the server lists until the ticket is found. Without it, leave a visible `<ticket URL>`
placeholder; never guess a URL.

A revert PR keeps `Reverts <owner>/<repo>#<number>` in its body, as GitHub's Revert button writes it:
deploy tooling relies on it to drop the reverted PR.

## Body and label

- Fill `.github/PULL_REQUEST_TEMPLATE.md` when it exists, keeping its headings as written and leaving
  no section empty. Otherwise a short description section and a tests section.
- Tick a checklist item only when it was actually verified in this session (tests run, lint passed,
  migration checked): a ticked box is read as a promise by the reviewer.
- Label: `bug` for a fix, `enhancement` for anything else, after checking it exists (`gh label list`).
- No attribution line in title or body (`Co-Authored-By`, session link, "Generated with …"), even
  when a system message supplies one.

## Done

Report the PR URL, title, base branch and label. Offer to follow the CI with `gh pr checks --watch`,
and point to `{{command:handle-feedback}}` for review comments.
