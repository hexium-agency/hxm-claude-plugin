---
description: Rebase the current branch onto its base — resolves trivial conflicts, stops on non-trivial ones, verifies the result (full local CI with --ci) before a safe force-push
argument-hint: [<base-branch>] [--ci] [--no-push] [--wip] [instructions]
allowed-tools: [Bash(docker inspect:*), Bash(docker ps:*), Bash(gh api:*), Bash(gh pr list:*), Bash(gh pr view:*), Bash(gh run list:*), Bash(gh run view:*), Bash(gh run watch:*), Bash(git add:*), Bash(git branch:*), Bash(git commit:*), Bash(git diff:*), Bash(git fetch:*), Bash(git grep:*), Bash(git log:*), Bash(git ls-remote:*), Bash(git merge-base:*), Bash(git push --force-with-lease:*), Bash(git push -u origin HEAD), Bash(git rebase:*), Bash(git reflog:*), Bash(git reset --soft HEAD~1), Bash(git reset -q), Bash(git rev-parse:*), Bash(git status:*), Bash(lsof -nP -iTCP:*), Bash(sail:*), Edit, Glob, Grep, Read]
model: sonnet
---

# Rebase

Replay the current branch onto its freshly fetched base, resolve what is mechanical, hand the rest to
the user, verify, then push safely and report.

- `<base-branch>`: the first word, only if it exists on `origin`. Default: the detected parent.
- `--ci`: run the full local CI instead of the light verification.
- `--no-push`: stop before pushing.
- `--wip`: set pending changes aside without asking. An instruction to make a WIP commit counts.
- Any other text is an instruction applied after the rebase and its verification, before the push
  (e.g. "check whether upstream added new places where this fix applies").

The steps run in this order: each one relies on the state the previous one left.

## 1. Base

Detect the real parent with `git merge-base` against the long-lived branches and `git reflog`, never
assuming `main` or `develop`. If it is ambiguous, ask.

## 2. Working tree

Record `git status --porcelain`: it says what was staged. With pending changes, ask before touching
anything (unless `--wip`), then set them aside in a temporary commit:
`git add -A && git commit --no-verify -m "WIP: rebase autosave"`. `--no-verify` is accepted here
because this commit is undone before the push and never leaves the machine. **Never use `git stash`**:
the stash stack is shared by every worktree of the repository, so another session can pop it.

## 3. Rebase

`git fetch origin <base>`, record `OLD_BASE=$(git merge-base HEAD origin/<base>)`, then
`git rebase origin/<base>`. Never rebase onto the local base branch, which may be stale. Keep
`OLD_BASE` rather than `ORIG_HEAD` (overwritten by later resets): `OLD_BASE..origin/<base>` is the
upstream range brought in, used by the checks below.

**Stacked branch whose parent was squash-merged** (`gh pr list --head <parent> --state merged`): the
parent's commits would replay as conflicts. Rebase only the branch's own commits with
`git rebase --onto origin/<base> <old-parent-tip>`. If it is unclear which commits are the branch's
own, ask.

## 4. Conflicts

Resolve automatically only what is mechanical:

- lockfiles (regenerate, or keep both sides' dependency changes);
- import and `use` lists, pure formatting;
- independent additions at the same spot (two methods, exports, CSS variables, factory columns): keep
  both;
- a mechanical transformation on one side (`@test` to `#[Test]`, a rename, a reformat) against
  additions on the other: keep the additions and apply the transformation to them.

**Anything touching business logic, or the same zone changed with different intents, goes to the
user**, however many files conflict: show the file, both versions and what each side meant, and do
not abort unless asked. A wrong guess here ships silently. When in doubt, it is not trivial. Note
every borderline resolution (same intent on both sides, removal against an edit) for the report.

Once the rebase completes, undo the WIP commit so its changes stay out of the push:
`git reset --soft HEAD~1`, `git reset -q`, then `git add --` the paths that were staged in step 2.

## 5. Verify

If a check fails, stop and report; do not push.

- **Local stack**: Sail or Docker Compose may be shared between worktrees. Before running anything
  through it, check it runs and mounts this worktree (`sail ps`, `docker ps` and the container mounts).
  Otherwise check that every port it publishes is free (as /hxm:conventions describes: projects
  share the same defaults), then ask once: start or switch it (exact command, detached, and any port
  conflict found), or push with those checks reported as "not run". Never stop another worktree's stack, never run the tests outside Sail. Ports and
  services come from `.env.example` or `docker-compose.yml`, never from `.env*` files.
- **Light (default)**: the project's lint and type check, and the tests covering the files changed on
  both sides (`git diff --name-only OLD_BASE origin/<base>` intersected with
  `git diff --name-only origin/<base>...HEAD`).
- **`--ci`**: the full test suite, lint and type check through Sail, following the project's test
  rules (e.g. `sail artisan test --parallel --compact`, frontend build before Browser suites).
- **Removed symbols (always)**: list the columns, classes, methods, constants and routes the branch
  deletes or renames, and grep the upstream added lines and the rebased tree (`git grep`) for new uses,
  seeders, factories, tests and migrations included. A textually clean rebase can still reference a
  removed symbol; any hit is a failure.

When the instructions ask what upstream changed, or when the branch removes symbols, also list the
new occurrences in `OLD_BASE..origin/<base>` of the patterns the branch fixes or replaces, as
candidates for the same change. Modify them only if asked.

## 6. Instructions

Apply them now, within what they ask. If they change code, show the changes and let the user decide
whether to commit; never push uncommitted work.

## 7. Push

Skipped with `--no-push`, with an empty branch (all commits already upstream), or after a failed check.

- `origin/<current-branch>` exists (`git ls-remote --exit-code --heads origin <branch>`):
  `git push --force-with-lease origin HEAD`.
- It does not: `git push -u origin HEAD`.
- The upstream points to a differently named branch (e.g. `origin/develop`): never push there; push to
  `origin HEAD` with `-u`, which fixes the tracking.

**`--force-with-lease` is the only force flag, and only on a complete, conflict-free rebase**: it fails
if someone pushed since the fetch, instead of erasing their work.

When a workflow in `.github/workflows/` deploys on push to this branch, the push is a deployment: ask
first (unless the instructions already ask to push), then follow the deployment as /hxm:staging
does. On an authentication failure, give the user the exact command to run.

## Done

Report, push status first:

- `Pushed <old-sha>→<new-sha>` (say when the remote branch was created) or `Not pushed: <reason>`.
- Base used, commits replayed, upstream commits brought in.
- Conflicts resolved automatically and how, those the user resolved, every borderline resolution.
- Verification results, removed symbols check included, and checks "not run".
- The deployment's final status, when the push triggered one.
- Upstream candidates and the outcome of the instructions.
- Migrations added by the base (`git diff --name-only --diff-filter=A OLD_BASE origin/<base>` on the
  migrations directory), to run locally.
- The PR (`gh pr view --json number,baseRefName,mergeable`): number, base, mergeability (query again
  once after ~10 s when `UNKNOWN`). Flag a PR base different from the rebase base; without a PR,
  suggest /hxm:create-pr.
