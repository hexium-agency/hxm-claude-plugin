---
description: Code review of a pull request, branch or diff focused on technical quality — structure, readability, maintainability, consistency — runs /code-review with the team's review criteria. Use when asked to review a PR or a branch.
argument-hint: [<pr-number | pr-url | branch>] [low|medium|high|xhigh] [context...]
allowed-tools: [Read, Grep, Glob, Skill, Bash(gh pr view:*), Bash(gh pr diff:*), Bash(git diff:*), Bash(git log:*), Bash(git branch:*), Bash(git merge-base:*)]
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

Invoke the `code-review` skill with the level, `--include-nits`, the target, then a short pre-prompt
made of the criteria above and the context given. Always pass `--include-nits`: without it, nits are
dropped below the `max` level. Never pass `--comment` or `--fix`: nothing is posted or changed by the
review.

## Done

Findings ranked by severity, blocking ones first and nits last, each with its location (`path:line`), why it matters
and the fix. Do not post anything on GitHub. When the user asks for comments, draft them in their own
review tone if their instructions define one, and post them at most as a pending review they submit
themselves.
