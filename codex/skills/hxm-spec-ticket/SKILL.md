---
name: hxm-spec-ticket
description: Use when the user asks for the full specification of a ticket, or to check what a ticket really requires against the codebase. Extracts the requirements, checks the Figma design when one is referenced and lists the gaps.
---

# Spec Ticket

Produce a read-only report on a ClickUp ticket: its complete specification, then what the codebase is
missing to cover every case. No ordered implementation plan: the user builds their own checklist from
the report and iterates in small increments; $hxm-plan-ticket is there for a turnkey plan.
Change no file, update no ticket, run no git action.

- `--feedback`: the ticket is already partly implemented and the latest comments are client feedback.
- Free text after the ticket, or `--context`, is extra context; images pasted with it are part of the
  specification.

## Read the ticket

Read it as $hxm-plan-ticket does: workspace ID from the URL passed to every ClickUp call (or
each workspace tried in turn), description, every comment and threaded reply, the `?comment=<id>`
thread first when given, image and PDF attachments downloaded once into a scratch directory outside the
repository and read, linked documents. **A decision recorded in a comment overrides the description**;
state each override. Without the ClickUp MCP server, ask for the ticket content and continue.

## Specification

Extract exhaustively from the whole corpus:

- the goal (why) and the functional requirements (what);
- **every case**: nominal, edge, error, permissions and roles, empty states. This is the basis of the
  user's checklist, so it is the most thorough section;
- technical constraints and acceptance criteria;
- **client-specific work rules**: imposed wording or labels, date and currency formats, naming, process
  or QA requirements, "never do X". They hide in comments and are the easiest to miss;
- ambiguities and missing information, listed without asking (the report is read-only).

With `--feedback`: focus on the latest feedback, separate what is done from what changes, and tell bug
fixes from modifications and new requirements.

## Design

When the ticket references a Figma design, read it with the Figma MCP tools and compare it with the
specification: elements present on one side only, uncovered states or screens, diverging labels. They
feed the cases and the ambiguities. No design: say "No design provided". Figma MCP unavailable: say so
and continue.

## Gap analysis

Explore the code of the affected area
and classify each case and requirement as **covered**, **partially covered** or **missing**, with
the files involved (`path:line`). With `--feedback`, focus on the requested deltas.

## Done

The report, in markdown, directly in the conversation: ticket title, ID, status and priority; goal;
specification; client-specific work rules (or "No specific rules identified"); design consistency; a
gap table (case, code state, gap to close, files); ambiguities to resolve; with `--feedback`, a
feedback summary marking each item as fix or enhancement.

## Prerequisites

- **ClickUp MCP server** — ticket lookup, comments and metadata. Without it, the skill falls back to details pasted by the user.
- **Figma MCP server** — design context, screenshots and metadata. Without it, the design check is reported as skipped.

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
