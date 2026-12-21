---
name: hxm-estimate-ticket
description: Use when the user asks to estimate, size or quote a ticket, asks how long a ticket will take, or shares a ClickUp ticket URL with a request such as "estimate this ticket" or "can you estimate this", in any language. Reads the ticket, maps it onto the codebase and returns a reasoned estimate with its risks.
---

# Estimate Ticket

Size a ClickUp ticket: what it requires, how complex it is, a time range, and the risks behind the
range. Read-only: change no file and do not update the ticket. Free text after the ticket is extra
context (team familiarity, ongoing refactors); images pasted with it are part of the ticket.

## Read the ticket

Read it as $hxm-plan-ticket does: workspace ID from the URL passed to every ClickUp call (or
each workspace tried in turn), description, every comment and threaded reply (**a decision in a
comment overrides the description**), image and PDF attachments downloaded once into a scratch
directory outside the repository and read, linked documents. Also read its list, tags, custom fields
and subtasks. Without the ClickUp MCP server, ask for the ticket content and continue.

Look for up to ten similar completed tasks in the same list or project (tags, title keywords) and
use their scope to calibrate.

## Map it onto the code

When a codebase is open, check the areas the ticket touches: whether they exist, how large they are,
whether patterns exist to follow. **Before counting a work item as to build (endpoint, list, field,
component), check it does not already exist**: grep its routes, consumers and the API schema. Mark
each item **verified** or **assumed**: estimates inflated by work that already exists are the most
common error. Check for an existing branch (`git branch -a --list '*<ticketId>*'`).

## The estimate

- Ticket, list and priority; what it requires in two or three sentences.
- Work items, each **verified** or **assumed**; what already exists is listed as such, never counted.
- Complexity, with scope, technical depth, requirements clarity and testing effort:

  | Level | Typical range |
  |-------|---------------|
  | Simple: one area, clear, existing patterns | 1h–4h |
  | Medium: a few areas, some new logic | 4h–12h |
  | Complex: several areas, some ambiguity, new patterns or integrations | 12h–30h |
  | Very complex: cross-cutting, architectural, highly ambiguous | 30h+ |

- Optimistic, realistic and pessimistic times, with a short justification.
- Risks with their time impact, dependencies and blockers, and up to three recommendations (clarify X
  first, split the ticket).

The estimate is a rough assessment, not a commitment. For an implementation plan, suggest
$hxm-plan-ticket.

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
