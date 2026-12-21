---
name: hxm-staging
description: Use when the user asks to merge the current branch into staging or another deployment environment branch, send it to staging, or deploy it there. Merges without rebasing, resolves trivial conflicts, stops on business-logic ones and never force-pushes.
---

# Staging

Merge the current feature branch into an environment branch (`staging` by default), push it, and
follow the deployment to its end. Running the command is the consent to push the environment branch;
`--no-push` stops after the merge.

The steps run in this order: the merge happens on a detached checkout of the remote environment
branch, so no local copy of it is created or rewritten, and the session must end back on the feature
branch.

## 1. Environment branch

The argument, otherwise the project's convention (deployment workflows in `.github/workflows/`,
`CLAUDE.md`, `README`, remote branches), otherwise `staging` when it exists on the remote. None or
several candidates: ask.

**Refuse**, even if the user insists, when the target is a production or integration branch (`main`,
`master`, `develop`, `production`, `prod`, `release`, `release/*`, `live`), the base of the current
branch's PR, or the current branch itself: this command merges without review, which only an
environment branch tolerates. Tell the user to do it by hand.

## 2. Starting point

The working tree is clean (otherwise ask what to do with the changes) and `HEAD` is on the named
feature branch, remembered for the end. If the feature branch has commits not pushed to its own remote
branch, say so: they will reach the environment without being on the feature branch's remote.

## 3. Merge

`git fetch origin`, then `git switch --detach origin/<env-branch>`; if that remote branch does not
exist, stop: never create an environment branch. Then
`git merge --no-ff -m "Merge branch '<feature-branch>' into <env-branch>" <feature-branch>`: always
pass the message, or git titles it "into HEAD" on a detached checkout.

**Merge only: never rebase the feature branch onto the environment branch, and never rebase, reset or
force-push the environment branch.** Other features live on it, and other people deploy from it. A
rejected push means the remote moved: fetch and restart this step. Resetting an environment branch is
a manual operation outside this command.

Conflicts follow the $hxm-rebase rules: mechanical ones (lockfiles, import lists, formatting,
independent additions, a mechanical transformation against additions) are resolved, anything touching
business logic goes to the user with both versions and their intents. The environment branch often
carries other features' unmerged work: keep code that exists only there and fit the feature's change
around it, unless the intents clash. When in doubt, ask. Abort (`git merge --abort`) only if the user
asks.

Once resolved, `git add` then `git commit --no-edit`, which keeps the merge message. Never bypass a git
hook (`--no-verify`, `HUSKY=0`, `core.hooksPath` override) without asking the user first: hooks run the
checks the project relies on, and this merge is about to be deployed.

## 4. Push and deployment

Show the summary (branches, merge commit, conflicts and how they were resolved), then, unless
`--no-push`, `git push origin HEAD:<env-branch>`.

A push is not a deployment: never report the environment as deployed without checking.

- Find what deploys the branch: a workflow in `.github/workflows/` triggered on push to it, or the
  statuses and check runs a hosting integration (e.g. Vercel) reports on the pushed SHA.
- Follow it to the end: `gh run list --branch <env-branch>` for the run of the pushed SHA, then
  `gh run watch <id> --exit-status`; or poll `gh api repos/{owner}/{repo}/commits/<sha>/status` and
  `.../check-runs` until they settle.
- Nothing found, or nothing reported after a few minutes: say so.
- Failed because another deployment was running ("already deploying"): offer `gh run rerun <id>` once
  it is over. Any other failure: report the failing step and a log excerpt.

## 5. Back to the feature branch

`git switch <feature-branch>`, also when the process stopped or was aborted, once the merge is
committed or aborted. If the user is still resolving a conflict, stay and say how to finish
(`git add`, `git commit --no-edit`, push, `git switch <feature-branch>`).

## Done

Report the environment and feature branches, the conflicts (resolved automatically and how, or by the
user), the merge commit and push status, the deployment status (succeeded, failed with the step, or not
verifiable and why), and the branch `HEAD` is now on. The feature branch itself is untouched.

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
