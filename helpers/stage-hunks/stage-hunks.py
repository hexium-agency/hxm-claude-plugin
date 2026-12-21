#!/usr/bin/env python3
"""Stage selected hunks of one tracked file, without interactive `git add -p`.

Usage:
  python3 stage-hunks.py <file> --list        # print the file's unstaged hunks, numbered from 1
  python3 stage-hunks.py <file> <n> [<n> ...] # stage only these hunks (numbers from --list)

Run it from inside the repository. The file must be tracked: an untracked file can only be staged whole.
"""
import argparse
import os
import subprocess
import sys
import tempfile


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("file")
    parser.add_argument("hunks", nargs="*", type=int)
    parser.add_argument("--list", action="store_true")
    args = parser.parse_args()

    if not args.list and not args.hunks:
        fail("Give hunk numbers to stage, or --list to see them.")

    diff = git("diff", "--no-color", "--no-ext-diff", "--", args.file)
    if not diff.strip():
        fail(f"No unstaged changes in {args.file} (untracked files can only be staged whole).")
    header, hunks = split(diff)
    if any(line.startswith(("Binary files", "GIT binary patch")) for line in header):
        fail(f"{args.file} is binary: stage it whole.")

    if args.list:
        for number, hunk in enumerate(hunks, 1):
            print(f"--- hunk {number} ---")
            print("".join(hunk), end="")
        return

    unknown = [n for n in args.hunks if n < 1 or n > len(hunks)]
    if unknown:
        fail(f"Unknown hunk numbers {unknown}: {args.file} has {len(hunks)} unstaged hunk(s).")

    patch = "".join(header) + "".join("".join(hunks[n - 1]) for n in sorted(set(args.hunks)))
    with tempfile.NamedTemporaryFile("w", suffix=".patch", delete=False) as handle:
        handle.write(patch)
    try:
        git("apply", "--cached", "--recount", handle.name)
    finally:
        os.unlink(handle.name)
    print(f"Staged hunks {sorted(set(args.hunks))} of {len(hunks)} in {args.file}.")


def fail(message):
    print(message, file=sys.stderr)
    sys.exit(1)


def git(*arguments):
    result = subprocess.run(["git", *arguments], capture_output=True, text=True)
    if result.returncode != 0:
        fail(result.stderr.strip() or f"git {arguments[0]} failed")
    return result.stdout


def split(diff):
    header, hunks = [], []
    for line in diff.splitlines(keepends=True):
        if line.startswith("@@"):
            hunks.append([line])
        elif hunks:
            hunks[-1].append(line)
        else:
            header.append(line)
    return header, hunks


if __name__ == "__main__":
    main()
