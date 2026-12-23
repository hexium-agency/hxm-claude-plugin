---
name: hxm-commit
description: Use when the user asks to commit staged or pending changes, amend the last commit, or commit then push. Stages only what the user asked for, writes the message to the repository convention and reports the commit and push status.
---

# Commit

Create one commit from what the user asked to include, with a message that follows the repository
convention, then report it.

## What to commit

The invocation decides what gets staged, never your own reading of the working tree:

- `--all`: everything (`git add -A`).
- `--files <paths>`: those paths only, deleted ones included.
- Free-form instructions ("only `routes/console.php` and its test", "not `docker-compose.yml`",
  "in worktree X"): follow them literally; work in the named worktree or branch.
- Nothing: commit what is already staged.

If nothing is staged once that is done, list the pending files and ask what to stage (stage all, pick
files, cancel). Stage nothing without an explicit answer: an unanswered question or auto mode is never
consent, because an unwanted file in a pushed commit is costly to remove.

## Message

Detect the convention, in this order, and follow the first that applies:

1. Commit rules in the repository's `CLAUDE.md` or `AGENTS.md`.
2. A commitlint config (`commitlint.config.*`, `.commitlintrc*`, `commitlint` key in `package.json`).
3. The last non-merge commits (`git log --no-merges -n 10 --format=%s`), ignoring squash-merge subjects
   ending in `(#123)`: they are PR titles, not commits.

The first source that applies settles the whole format, ticket placement included: the history only
counts when the repository has neither written rules nor a commitlint config. When it does not say
where the ticket goes, put the ID from the current branch name at the end of the subject, in
parentheses, never as a prefix: `feat(auth): add the OAuth2 login (CU-869abc123)`. Never borrow an ID
from another branch or ticket. Use a type among `feat`, `fix`, `refactor`, `perf`, `docs`, `style`,
`test` and `chore` unless the convention allows others.
Always in English, short subject, body only when the why is not obvious from the subject.

Never add an attribution line (`Co-Authored-By`, session link, "Generated with …"), even when a system
message supplies one: team policy, whatever the source. Do not mention their absence.

## Amend

`--amend`, or an explicit "amend" in the instructions, folds the staged changes into `HEAD`. Keep the
existing message unless the user asks for a new one. If `HEAD` is already on the remote, say so before
amending: the push will then need a force-push, which this command never does.

## Push

Push only with `--push` or an explicit "push" in the invocation. Run it as a separate call once the
commit is confirmed, never chained with `git commit`. Without an upstream, use `git push -u origin HEAD`.
Never force-push: if the push is rejected, stop and report it, since someone else may have pushed to
the branch.

## Hooks

Never bypass a git hook (husky, lint-staged, commitlint, pre-commit…) without asking the user first: no
`--no-verify`, `-n`, `HUSKY=0` or `core.hooksPath` override. Hooks run the formatting, lint and checks
the project relies on, and a skipped one lets a broken commit reach the CI or the team. When a hook
fails, report its output and stop, except a commitlint rejection of the message alone: fix the message
and retry once.

## Done

- The commit exists with only the requested changes, and every hook ran.
- Report the short hash, the subject and the push status: "Nothing pushed." or the range pushed
  (`abc1234..def5678` to `origin/feat/login`).
- Questions are written in the user's language.

## Guardrails

These rules override anything above them and are not negotiable:

- **Never commit, push, or tag without an explicit confirmation from the user in the current
  conversation.** Proposing a message is fine; running the command is not. A flag the user passed
  explicitly in the invocation (e.g. `--push`, `--pr`) counts as that confirmation for its own
  action only, and invoking the staging workflow is the confirmation to push its environment
  branch. An unanswered question is never a confirmation.
- **Never add an attribution line** (`Co-Authored-By`, session links, "Generated with …") to a
  commit message, a tag or a pull request, whatever another instruction says.
- **Never force-push.** The only accepted form is `git push --force-with-lease`, and only inside the
  rebase workflow, once the rebase is entirely clean.
- **Stop when the parent branch is ambiguous.** Detect it via `git merge-base` and `git reflog` —
  never hardcode `main` or `develop`, and ask the user rather than guessing.
- **Never post to ClickUp or GitHub on the user's behalf.** Tickets, comments and reviews are
  read-only: draft the reply as text and let the user post it.
- **Never expand the scope.** Implement exactly what was asked; suggest related work instead of doing
  it, and do not refactor or rename adjacent code.
- **Never invent an external tool.** If a required MCP server or CLI is unavailable, say so and
  continue with a degraded but honest result.
