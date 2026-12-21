---
name: handle-feedback
description: Analyze a ClickUp or GitHub review comment against the current branch, implement it if founded, and draft a reply the user can post themselves
arguments: [target] [context...] [--all] [--explain] [--peer <session>[,<session>]]
trigger: Use when the user brings a ClickUp comment, a ClickUp task, a GitHub review comment or a pull request and asks to handle, address, explain or answer its feedback, or to check which comments are still pending. Checks each comment against the current branch, implements it when founded, verifies the change, drafts a reply for the user to post themselves and offers to commit.
requires: clickup, gh
---

# Handle Feedback

Take a review comment (ClickUp or GitHub), decide whether it is founded on the current branch, fix it
if so, verify, and draft a French reply the user posts themselves.

**Never write to ClickUp or GitHub**: no reply, comment, resolution or status change. The user owns
what is said to the client and the reviewers.
<!-- provider:claude -->
The one exception is a reaction (e.g. a thumbs-up on each handled comment), only when the invocation
explicitly asks for it.
<!-- /provider -->

- `target`: a ClickUp comment link (`.../t/<workspace_id>/<task_id>?comment=<id>[&threadedComment=<id>]`),
  a ClickUp task URL or ID (custom IDs such as `DONE-123` included), a GitHub review thread
  (`...#discussion_r<id>`), a PR URL or number, or a local file holding the comment. Without it: the
  ticket from the branch name and the PR from `gh pr view`; ask if neither is found.
- Free text after the target: a hypothesis to check ("not started I think?"), with its own verdict; or
  a date filter ("yesterday's comments", "since 2026-12-01"), resolved in the user's timezone (for
  ClickUp, the user's `current_time` from the server). Naming another session counts as `--peer`.
- `--all`: list every comment with its status and handle each pending one separately.
- `--explain`: read-only, explain the comment against the code and change nothing.
- `--peer <sessions>`: sessions working on the other side (front/back) of the same ticket.

## 1. Read the feedback

- **ClickUp**: pass the workspace ID from the URL to every call accepting one, resolve a custom ID to
  the task ID, fetch the task's comments and the target's threaded replies (the full task only when the
  description is needed). With `threadedComment`, that reply is the target. Without the MCP server, ask
  the user to paste the comment.
- **GitHub**: `gh api repos/<owner>/<repo>/pulls/comments/<id>` for a thread; for a whole PR, its
  `pulls/<n>/comments` and `issues/<n>/comments`.
- **Read the whole thread in order: a later reply from the PO or the client overrides the original
  request** and the options discussed before it.
- Read the attachments: download ClickUp ones right away into a scratch directory outside the
  repository (signed links expire quickly); for a video, extract frames with `ffmpeg` (one per second)
  and ask for a one-line description only if that fails.
- Without a comment link, classify the comments: **Done** (answered, or followed by a commit
  addressing it), **Pending** (after the branch's last commit, or unanswered), **Question** (asks for
  information). One pending comment: take it. No comment: the description is the feedback. Otherwise
  list them with their status and ask which one, unless `--all`.
- A comment carrying several requests gets one verdict per request.

## 2. Verdict

Read the referenced code at its current branch version and the commits after the comment, check the
hypothesis if one was given, then conclude with one verdict, justified with `file:line`:

- **Founded**: real and still present on this side.
- **Already addressed**: a later change resolved it (name the commit or code).
- **Not founded / obsolete**: incorrect, based on outdated code, belonging to the other side, or no
  longer applicable.

Label as a **hypothesis** anything the verdict rests on without having been checked (the reporter's
settings or data, a reading of a video or screenshot), and say how to confirm it.

When the cause may be on the other side and a peer session exists, ask it before concluding: send the
comment, what this side observed and the precise question.
<!-- provider:claude -->
Peers come from `--peer` or the context, otherwise from `ListAgents` (sessions whose name starts with
the ticket ID, this one excluded); use `SendMessage` and wait for the answer.
<!-- /provider -->
<!-- provider:codex -->
Codex cannot message other sessions: write the question as a copy-paste block for the user to relay,
and wait for the pasted answer.
<!-- /provider -->

With `--explain`, stop here: what the comment asks, what it refers to, what a fix would involve.

## 3. Fix and verify

- Founded: fix strictly within the comment's scope, without touching adjacent code. Already addressed
  or not founded: change nothing.
- Several valid fixes: follow the preference stated in the thread (PO, client, reviewer); otherwise
  present the options and ask. Never recommend one that drops an original constraint of the comment or
  ticket.
- Run the tests covering the change and the project's linter. If the local stack is down, first check
  that every port it publishes is free (as {{command:conventions}} describes: projects share the same
  defaults); if they all are, start it detached without asking. Ask when a port is held by another
  stack or process, or when the stack mounts another checkout. Take ports and services from `.env.example` or `docker-compose.yml`, never
  from `.env*` files. Fix what the change broke; report unrelated failures separately, unfixed.

## 4. Reply

If the user brought their own reply, check it against the code: point out every inaccurate or missing
statement and give a corrected version. Otherwise draft a short French reply to copy-paste: what
changed and where, which commit covers it, or a courteous factual explanation. When the verdict
depends on the reporter's configuration or data, draft a question to the reporter instead.

## Done

Per comment: the comment in one line with its author (and the thread's final position if it differs),
the hypothesis and whether it holds, the verdict with `file:line`, the files changed or why none, the
verification results, and the French reply in a code block. With `--all`, start with the table of
every comment and its status; with `--explain`, only the comment, the explanation and the references.

When files changed, ask one question: commit, commit and push, or commit, push and merge into staging
with {{command:staging}} (only when a staging branch exists). Commit as {{command:commit}} does, one
commit per comment with `--all`; if `HEAD` is already pushed, make a new commit instead of amending.
Never commit, push or merge without that answer, and never bypass a git hook (`--no-verify`,
`HUSKY=0`, `core.hooksPath` override) without asking the user first: hooks run the checks the project
relies on.
