---
name: hxm-plan-ticket
description: Use when the user asks to plan, prepare or scope a ticket before implementing it. Reads the ticket, explores the codebase, resolves ambiguities with the user and produces a step-by-step implementation plan. Coordinates with peer sessions planning other parts of the same ticket, the backend session leading.
---

# Plan Ticket

Read a ticket completely, set up its branch, explore the code and produce an implementation plan the
user can approve and verify. Write the plan and the questions in the user's language. Tickets are
read-only.

- `<ticket>`: ClickUp URL or ID (`abc123`, `CU-abc123`). Free text after it is extra context; images
  pasted with it are part of the specification.
- `--feedback`: the ticket is already partly implemented and the latest comments are client feedback.
- `--context`: extra context.
- `--scope <role>`: the part of the ticket this session plans (`backend`, `frontend`), when other
  sessions plan the rest. Free text such as "you plan the backend" counts.
- `--peer <sessions>`: those other sessions. Free text naming a session counts. Discovered when
  omitted.

Read the ticket and set up the branch first, then plan: plan mode forbids the branch operations and the
attachment downloads.

## 1. Read the whole ticket

- Strip `CU-` and `#` from the ID. When the URL has the form `.../t/<workspace_id>/<task_id>`, pass the
  workspace ID to every ClickUp call accepting one; without it, try each workspace the server lists
  until the ticket is found.
- Fetch the description, every comment and the thread of every comment with replies. A URL with
  `?comment=<id>` points at the thread the user wants handled: fetch it first. **A decision recorded in
  a comment or a reply overrides the description**: clients and project managers settle things in
  threads and rarely update the description. State each override in the plan.
- Download every image and PDF attachment once, immediately, into a scratch directory outside the
  repository, and read it. Skip images under about 1 KB and signature or tracking images (`pixel.png`,
  logos), naming them as skipped. List the ones that failed and ask the user to paste them.
- Read the linked ClickUp documents.
- Without the ClickUp MCP server, say so and ask for the ticket content.

## 2. Set up the branch

Do this before anything else, and run the git command as soon as the user answers: deferring it to the
plan leaves the work on the wrong branch.

Hexium naming, unless the repository's recent branches follow another scheme: `feat/` or `fix/`, then
`cu-<ticketId>-<summary>`, all lowercase (some tools such as Orca reject uppercase, and
macOS's case-insensitive filesystem makes `CU-x` and `cu-x` collide). The summary is
English, kebab-case, at most 50 characters, and describes what the ticket requires rather than the
client's title: `feat/cu-abc123-add-user-export-csv`, not `feat/cu-abc123-export-problem`.

- On `main`, `master`, `develop` or `staging` (never renamed): offer to create the suggested branch,
  a custom name, or to stay.
- On a branch carrying the same ticket ID, in any case (`fix/cu-abc123-…`): keep it without asking.
- On a branch carrying another ticket ID: ask whether it holds several tickets, whether to switch, or
  whether to continue.
- On a branch without ticket ID: offer to rename it to the suggested name, keep it, or use a custom
  name.

## 3. Plan read-only

From now on, modify no file and run no write command until the user approves the plan. A clarification
round (section 6) may come first when the ticket raises many open questions.

## 4. Analyze and explore

Compile the ticket corpus chronologically, then extract the requirements, constraints, acceptance
criteria and open points. Explore the code of the affected area to find the existing patterns and the
files to change, and say whether another repository (frontend, backend, a sibling service) needs
changes.

With `--feedback`: focus on the latest comments, separate what is already done from what changes, tell
bug fixes from modifications and new requirements, and find the files and tests of the first
implementation.

## 5. Coordinate with peer sessions

Skip when no other session plans this ticket.

- Peers come from `--peer` only: Codex cannot discover other sessions. Write each message to a peer as
  a copy-paste block for the user to relay, and wait for the pasted answer.
- A peer's role comes from its name suffix: `backend`, `back`, `api`, `server` or `frontend`, `front`,
  `app`, `client`.
- **The backend session leads**, because it owns the contract. Without a backend participant, ask the
  user once who leads.
- The lead sends the scope split and a draft contract (endpoints, payloads, fields, events), owns every
  question concerning more than one scope (asks the user once, relays the answers), and notifies the
  peers of any change, including ticket updates during planning.
- A peer sends its needs, reviews the contract, forwards cross-cutting questions to the lead, and asks
  the user only about decisions confined to its scope.
- Plan once the contract is agreed. A peer that does not answer is marked as not having confirmed it.

## 6. Clarify

Do not plan while critical information is missing. Ask one decision per question, with shared facts in
a short preamble, at most two lines per question, and a recommended option when there is one. For a
`fix/` ticket, an option changing behavior beyond the reported bug (visible to every user, every
document, existing data) is asked about, with the least disruptive option recommended: a bug fix must
stay minimal. With peers, only the lead asks cross-cutting questions.

## 7. The plan

- Ticket summary (title, URL, key requirements), with the comment overrides.
- Approach, files to create or change, ordered steps, testing strategy.
- **Verification prerequisites**, so the user approves them with the plan instead of being interrupted
  later:
  - the stack to start, detached so it survives the session (`sail up -d`), its current state and the
    checkout it mounts; when switching it to this worktree needs an interactive or shared command
    (e.g. `make worktree`), name the command as a user action; when it must be started, whether every
    port it publishes is free (projects share the same defaults, see $hxm-conventions), naming
    what holds a taken one;
  - the test accounts and data to seed, and how (seeder, factory, tinker);
  - the local HTTP calls to run, which need approval;
  - any throwaway probe script, in the scratch directory, never in the repository;
  - any browser automation needed, and whether it is connected now;
  - ports, services and credentials taken from `.env.example`, `docker-compose.yml` or project memory,
    never from `.env*` files.
- Risks, including every user-visible change outside the reported bug.
- Other repositories: what they need and the contract between them, or "None". When the invocation
  asked about it, answer first in the summary.
- With `--feedback`: a feedback summary, each item marked as fix or enhancement.
- With peers: an "Agreed contract" section identical in every peer's plan, stating who confirmed it,
  and an "Out of scope" section. A plan concluding this scope has nothing to implement is valid.

Present the plan and wait for explicit approval before implementing.
End with a **Next steps** line, proposed and never run: verify, then `$hxm-commit-atomic` with
`--push` or `--pr`, or `$hxm-create-pr`; `$hxm-handoff` when another repository needs
changes and no peer session handles them.

## Prerequisites

- **ClickUp MCP server** — ticket lookup, comments and metadata. Without it, the skill falls back to details pasted by the user.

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
