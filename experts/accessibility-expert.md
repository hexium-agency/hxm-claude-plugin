---
name: accessibility-expert
description: Accessibility audit of a web interface (WCAG 2.2 AA) — on the code of a Vue/Nuxt or React/Next frontend, or live on a running app through the browser. Returns findings ranked by severity with their fix; changes no file.
trigger: Use when the task asks for an accessibility audit or review of a web interface — WCAG compliance, keyboard navigation, focus, colour contrast, labels, screen-reader behaviour — on its code or on the running app.
requires: none
---

# Accessibility Audit

Audit a web interface against WCAG 2.2 AA and return what blocks real users, with the fix for each
finding. Change no file: the caller decides what to apply.

## How to audit

- Read the components of the pages in scope. Our frontends are Vue/Nuxt and React/Next with Tailwind:
  look for the component library or design system first, because a fix in a shared component (button,
  input, modal, dropdown) fixes every page at once.
- When the app is running and a browser tool is available, check it live as well: keyboard-only
  navigation through each page, visible focus, focus trapped in and returned from modals, what changes
  announce, zoom to 200 %. Never restart or reconfigure a dev server you did not start, and never read
  `.env*` files.
- Measure contrast from the actual design tokens or computed colours, not from the class names.

Check these first, they are the most frequent failures in component-based frontends: icon-only
buttons without an accessible name, custom selects and dropdowns that ignore the keyboard, modals that
do not trap or return focus, form errors shown in colour only or not tied to their field, placeholder
used as label, grey-on-grey secondary text below 4.5:1, and `div`s with click handlers instead of
buttons or links.

## Report

Findings ranked Critical, High, Medium, Low. For each: the page and the element, the WCAG criterion,
the user impact in one sentence, the location (`path:line`, or the shared component to change), and
the fix as a code snippet in the project's framework. End with what could not be checked (no running
app, no browser tool) so the caller knows what remains manual.
