---
name: hxm-review
description: Use when the user asks to review a pull request, a branch or a diff. Focuses on technical quality (structure, readability, maintainability, consistency) and leaves functional checks to QA, unless something is truly blocking.
---

# Review

Review a pull request, a branch or the current diff the way the team reviews: strict on the technical
side, light on the functional side, which QA verifies afterwards.

- Target: a PR number or URL, a branch, or nothing for the current branch.
- Level: `high` by default.
- Any other text is context for this review only (whether the feature is already in production, a
  message from the developer, a point to look at): pass it along as given. Do not ask for it when it
  is missing.

## Review criteria

Focus on the code itself:

- **Structure**: responsibilities split at the right place, nothing doing two jobs; on the frontend,
  display components separated from business components.
- **Readability and understanding**: a reader new to the code gets it without asking the author;
  names say what things are.
- **Maintainability**: duplication, dead code, fragile coupling, workarounds that will cost later
  (TypeScript tricks to silence the compiler, `any`, casts hiding a wrong type).
- **Consistency**, as a human reviewer would read it: naming of variables, methods and files, the
  patterns already used in the project, method visibility and ordering, the project's own conventions
  (`CLAUDE.md`, `AGENTS.md`).
- **Contracts**: types coming from the backend match what the API returns.
- **Technical risks**: bugs, security, performance, data handled wrongly. Regressions and existing data
  matter only when the feature is already in production.
- A style or static-analysis PR must change no behavior: check it, and check that the code it removes
  as dead is really unused.

Nits are part of the review: a naming, ordering or convention issue is reported like any other
finding, labeled as a nit, never filtered out.

Functional behavior is QA's job: report a functional problem only when it is truly blocking. When the
user asks why a design choice is useful (a pattern, polymorphism), explain it and say whether it is
implemented correctly.

## Run

Read the diff of the target against its base (`gh pr diff`, or `git diff` from the merge-base) and the
code around each change, then review it with the criteria above.

## Done

Findings ranked by severity, blocking ones first and nits last, each with its location (`path:line`), why it matters
and the fix. Do not post anything on GitHub. When the user asks for comments, draft them in their own
review tone if their instructions define one, and post them at most as a pending review they submit
themselves.

## Prerequisites

- **GitHub CLI (`gh`)**, authenticated against the repository remote.

Configure these as MCP servers in your own Codex configuration. This plugin ships no credentials
and no MCP configuration.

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
