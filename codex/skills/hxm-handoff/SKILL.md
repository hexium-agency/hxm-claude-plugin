---
name: hxm-handoff
description: Use when the user asks for a handoff, for a prompt aimed at another repository, worktree or branch, or wants to pass part of the current work to another agent. Produces a briefing ready to copy-paste or to send to a named agent.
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

With `--to`, Codex cannot message other sessions: tell the user to paste the block into that agent.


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
