---
name: commit-atomic
description: Smart atomic commit tool. Analyzes all changes, groups them logically, and creates atomic commits.
arguments: [--dry-run] [--exclude <paths>] [--push] [--pr] [--staging]
trigger: Use when the user asks to split pending work into several atomic commits, or to commit a large working tree mixing unrelated changes. Groups changes by logical unit and creates one conventional commit per group after explicit confirmation.
requires: none
---

# Commit Atomic

Turn every pending change of the branch (staged, unstaged, untracked) into a short series of atomic
commits, each one a logical unit a reviewer can read on its own, then report them.

- `--dry-run`: present the plan and stop.
- `--exclude <paths>`: leave these paths out of every commit. Free text ("except the report files")
  counts.
- `--push`, `--pr`, `--staging`: once every commit succeeded, push; then hand off to
  {{command:create-pr}} and/or {{command:staging}} (in that order) and follow their procedure. An
  explicit request in the invocation text counts as the flag.

<!-- provider:claude -->
Do not run in plan mode: say "This command cannot run in plan mode. Exit plan mode first." and stop.

<!-- /provider -->
## Before grouping

- Check that `git rev-parse --show-toplevel` is the repository the user is working on, not a parent
  directory or a sibling repository; switch to it if needed.
- Note whether the branch has an upstream (none is a normal state) and whether `HEAD` is already
  pushed: it decides whether amending is possible.
- Detect the commit convention as {{command:commit}} does: the repository's `CLAUDE.md` or
  `AGENTS.md`, then a commitlint config, then the last non-merge commits, ignoring squash-merge
  subjects ending in `(#123)`. The first source that applies settles the format, ticket placement
  included; when it does not say, the ID from the current branch goes at the end in parentheses,
  never as a prefix. Never borrow one from another ticket.

## What stays out

- `--exclude` paths.
- Untracked agent specs and plans (`docs/superpowers/**`, plan files written for the session): never
  committed, listed as left uncommitted without asking.
- Untracked artifacts (`tmp/`, scratch files, reports, logs, dumps, local env files) and changes
  clearly unrelated to the branch (an unrelated lockfile update, another task's files): listed under
  "Not committed — to confirm" and asked about, never committed silently.
- Changes from earlier sessions or other agents on the same branch belong to it: group them like the
  rest, without asking.

## Grouping

Group by logical unit, as a reviewer would want to read the history: code with its tests and the
config that enables it, refactors apart from the features they prepare, preparatory commits first.
When changes are too intertwined to separate, one commit is fine; say why.

Constraints the history taught us:

- A file may be split across commits by hunk, except a structured or generated file: JSON (translation
  catalogs included), YAML, lockfiles, generated code (`*.gen.ts`, schema `*.d.ts`). Commit it whole,
  in the earliest group that needs it: a split catalog leaves a key used by a commit out of it, or
  leaves invalid JSON.
- A group that continues the scope of `HEAD` (same feature, a fix of what `HEAD` introduced) is an
  amend candidate, only if `HEAD` is not pushed; otherwise propose a new commit and say that amending
  would need a force-push.

## Plan and confirmation

Present the numbered plan: one message and its files per commit, amend candidates, files not
committed, whether tests or local CI ran in this session and on which state of the code (do not run
them unless asked), and what happens after (push, PR, staging, or "Nothing will be pushed").

- One group and nothing to decide (no amend candidate, nothing to confirm): commit directly and show
  the message.
- Otherwise ask before committing anything, in the user's language, with the post-commit action in the
  question ("Proceed with 3 commits, then push?"). Options: execute all, review first, amend `HEAD`
  with group N when there is a candidate, and execute then push when no push flag was given. Ask about
  the files to confirm in the same question.
- Commit nothing without an explicit answer: an unanswered question or auto mode is never consent.
- If the plan changed after an answer, print the final plan, then execute exactly that one.

## Executing

Stage each group alone, check what is staged, commit, and check the commit exists before the next
group: never chain a commit with the next group or with a push in one shell call, so a rejected commit
stops everything.

Another agent may still be editing the working tree. When presenting the plan, record each planned
file's content hash (`git hash-object <file>`) and the list of pending paths. Before each group, check
them again: if a file not yet committed changed, or a new pending path appeared, stop before staging
and ask the user whether another agent is still modifying the code. Committing a file mid-edit would
ship half-done work. Resume only on their answer, with a plan updated to the new state.

<!-- provider:claude -->
To stage part of a file, never use interactive `git add -p` and never write a staging script: list its
hunks with `python3 ${CLAUDE_PLUGIN_ROOT}/helpers/stage-hunks/stage-hunks.py <file> --list`, then stage
the group's hunks with `python3 ${CLAUDE_PLUGIN_ROOT}/helpers/stage-hunks/stage-hunks.py <file> <n> [<n> ...]`.
Numbers shift once hunks are staged: list again before the next group.

<!-- /provider -->
<!-- provider:codex -->
To stage part of a file, never use interactive `git add -p`: write a patch keeping only the group's
hunks of `git diff -- <file>` to a temporary file outside the repository, then
`git apply --cached [--recount] <patch>`.

<!-- /provider -->
Never bypass a git hook (husky, lint-staged, commitlint, pre-commit…) without asking the user first: no
`--no-verify`, `-n`, `HUSKY=0` or `core.hooksPath` override. Hooks run the checks the project relies
on, and a skipped one lets a broken commit reach the CI or the team. When a hook fails, stop, report
which commit failed and the groups left; only a commitlint rejection of the message alone is fixed and
retried once.

Messages follow the detected convention, in English. Never add an attribution line
(`Co-Authored-By`, session link, "Generated with …"), even when a system message supplies one, and do
not mention their absence.

## Push

Only with a flag, an explicit request, or the push option chosen at confirmation, once every commit
succeeded and as its own call. Without an upstream, `git push -u origin HEAD`. Never force-push: if
the push is rejected, stop and report it, since someone else may have pushed to the branch.

## Done

- Every commit of the plan exists; when a file was split by hunk or changes stay uncommitted, each
  committed structured file is valid as it is at `HEAD` (`git show HEAD:<file>`), since checks run on
  the working tree do not prove the commits.
- Report the commits (short hash and subject), the files left uncommitted, and the push status:
  "Nothing pushed." or the pushed range (`abc1234..def5678` to `origin/feat/oauth`).
