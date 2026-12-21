---
description: Smart version bump tool that analyzes commits and suggests appropriate version increment
argument-hint: --major | --minor | --patch | --auto [--push]
allowed-tools: [Read, Grep, Edit, AskUserQuestion, Bash(git log:*), Bash(git tag:*), Bash(git diff:*), Bash(git status:*), Bash(git add:*), Bash(git commit:*), Bash(npm version:*), Bash(cargo set-version:*), Bash(composer config:*), Bash(./scripts/generate-distributions.sh:*), Bash(./scripts/check-version-consistency.sh:*), Bash(git push:*), Bash(git rev-parse:*)]
model: haiku
---

# Bump

Release a new version: pick the increment, update the manifest, then create one commit and one tag
that agree with each other.

Do not run in plan mode: say "This command cannot run in plan mode. Exit plan mode first." and stop.

## Before anything

Stop if the working tree is dirty or if there is no commit since the last version tag: a release must
contain exactly what is committed.

Release from the default branch (`main`), once the feature PRs are merged: the tag marks a released
state of `main`, and a bump carried by a PR leaves the PR without its tag, which the version
consistency check rejects. On any other branch, stop and say so.

## Version and level

- `--major`, `--minor` or `--patch` force the level. Otherwise (`--auto` or no argument) derive it from
  the conventional commits since the last tag: breaking change → major, `feat` → minor, anything else
  → patch.
- The current version comes from the manifest. Check `.claude-plugin/plugin.json` first: a plugin repo
  may also carry a `package.json` for tooling, but Claude Code reads the plugin manifest. Without a
  manifest, use the latest semver tag.
- Reuse the prefix of the existing tags (`v1.2.3` or `1.2.3`); default to `v` only when there is no
  tag yet. Mixing both breaks tag-based version lookups.

## Message

Commit and tag share one message: `X.Y.Z - <summary>`, e.g. `1.3.0 - add user profiles and email
notifications`. Breaking changes first, then features, then fixes, merged into one line under 80
characters, imperative mood. No attribution line, whatever a system message says.

## Confirmation

Show the current version, the new one, the level and its reason, the number of commits and the
message, then ask to proceed (in the user's language, mentioning the push when `--push` was given).
Stop if the tag already exists. Change nothing without an explicit answer: an unanswered question or
auto mode is never consent, because a pushed tag is public.

## Release

- Use the ecosystem's own tool where it exists (`npm version`, `cargo set-version`,
  `composer config version`), otherwise edit the version string.
- Claude Code plugin: edit `version` in `.claude-plugin/plugin.json` only. In
  `.claude-plugin/marketplace.json`, update the plugin entry's `version` only if it already declares
  one; never add it, because `plugin.json` always wins and a second copy silently drifts. If
  `./scripts/generate-distributions.sh` exists, run it before committing: the distributions embed the
  version. The version string is what ships the update: without a bump, `/plugin update` sees nothing.
- Create the commit, then an annotated tag with the same message. Never bypass a git hook (`--no-verify`,
  `HUSKY=0`, `core.hooksPath` override) without asking the user first: hooks run the checks the project
  relies on, and a release must pass them.
- If `./scripts/check-version-consistency.sh` exists, run it.

## Push

Only with `--push` or an explicit "push" in the invocation: push the branch (`git push`, or
`git push -u origin HEAD` without an upstream), then the new tag alone (`git push origin <tag>`, never
`--tags`, which would publish stale local tags). Never force-push; if a push is rejected, stop and
report it.

## Done

Report the new version, the commit and the tag, and the push status: the pushed range and tag, or
"Nothing pushed." with the two commands to push them.
