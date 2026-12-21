---
description: Estimate complexity and effort for a ClickUp ticket — use when asked "how long", "estimate this ticket" or given a ClickUp URL to size
argument-hint: <ticket> [--context "additional context"]
allowed-tools: [Read, Glob, Grep, Bash(git branch:*), mcp__clickup]
model: sonnet
---

# Estimate Ticket

Size a ClickUp ticket: what it requires, how complex it is, a time range, and the risks behind the
range. Read-only: change no file and do not update the ticket. Free text after the ticket is extra
context (team familiarity, ongoing refactors); images pasted with it are part of the ticket.

## Read the ticket

Read it as /hxm:plan-ticket does: workspace ID from the URL passed to every ClickUp call (or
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
/hxm:plan-ticket.
