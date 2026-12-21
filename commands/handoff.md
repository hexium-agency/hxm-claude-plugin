---
description: Generate a handoff prompt for an agent working in another repo, worktree or branch, based on the work done in the current session and branch — copy-paste ready, or sent directly to a named agent
argument-hint: <target-context> [--to <agent-name>]
allowed-tools: [Read, Grep, Glob, Bash(git log:*), Bash(git diff:*), Bash(git branch:*), Bash(git merge-base:*), Bash(git reflog:*), AskUserQuestion, ListAgents, SendMessage]
model: opus
---

# Handoff

Write a briefing that lets an agent with zero context continue the work elsewhere: another repository
(`frontend`, `lambda`, `backend`), or another worktree or branch of this one. Modify no file.

- `<target-context>`: where the work continues. Ask when it does not say whether it is another
  repository or this one.
- `--to <agent-name>`: also send the briefing to that agent.

## Gather

Take the work from the conversation (what changed and why) and from the branch since its real fork
point (`git log` and `git diff` from `git merge-base HEAD <parent>`; find the parent with `git reflog`
or ask). When the session covers several independent topics, ask which one to hand off.

For **another repository**, extract the interface contract from the code as it is on the branch: API
routes (method, path, request and response payloads, status codes), events and their payloads, exposed
schemas, enum values, constants, headers, query parameters. **Quote the exact names, types and casing
from the source, never from memory**: the other side builds against them, and a paraphrased field name
is a bug shipped in two repositories.

## The briefing

1. **Context**: what was done and why, naming the source repository and branch.
2. **Interface contract (do not break)**, in code blocks, for another repository. For the same
   repository, **Starting point** instead: the branch to start from and the commits or files to build
   on.
3. **Tasks** for the target, ordered by dependency.
4. **Constraints**: the target's conventions when known, and implementing exactly these tasks, nothing
   more.
5. **Verification**: what to test, and which flows to exercise end-to-end against the contract.

No session shorthand: never "here" or "the fix above" without naming the repository, branch or file.

## Done

The briefing alone in a single markdown code block, for a one-action copy-paste.

With `--to`, check with `ListAgents` that exactly one agent matches the name (case-insensitive) and send
the briefing unchanged with `SendMessage`. No match or several: show the names and ask, never send to
a guessed agent. If the send fails, say so; the code block remains.

