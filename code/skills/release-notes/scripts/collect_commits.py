#!/usr/bin/env python3
"""Skill helper (Chapter 5): group commits since a ref into Markdown sections. Deterministic, no model needed.

Usage: collect_commits.py [REF]   REF defaults to the latest tag; with no tag, the whole history.
Commit subjects in Conventional Commits style ("feat: ...", "fix(api): ...") are grouped; the rest go to Other.
"""

import re
import subprocess
import sys

SECTIONS = {"feat": "Features", "fix": "Fixes"}
PATTERN = re.compile(r"^(?P<type>[a-z]+)(\([^)]*\))?(?P<bang>!)?:\s*(?P<text>.+)$")


def git(*args: str) -> str:
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout.strip()


def latest_tag() -> str | None:
    try:
        return git("describe", "--tags", "--abbrev=0")
    except subprocess.CalledProcessError:
        return None


def collect(ref: str | None) -> dict[str, list[str]]:
    span = f"{ref}..HEAD" if ref else "HEAD"
    log = git("log", "--no-merges", "--format=%h%x09%s", span)
    groups: dict[str, list[str]] = {"Breaking changes": [], "Features": [], "Fixes": [], "Other": []}
    for line in filter(None, log.splitlines()):
        sha, subject = line.split("\t", 1)
        match = PATTERN.match(subject)
        if match and match["bang"]:
            groups["Breaking changes"].append(f"{match['text']} ({sha})")
        elif match and match["type"] in SECTIONS:
            groups[SECTIONS[match["type"]]].append(f"{match['text']} ({sha})")
        else:
            groups["Other"].append(f"{subject} ({sha})")
    return groups


def render(ref: str | None, groups: dict[str, list[str]]) -> str:
    lines = [f"Changes since {ref or 'the first commit'}:"]
    for title, items in groups.items():
        if items:
            lines += ["", f"## {title}", *[f"- {item}" for item in items]]
    if not any(groups.values()):
        lines.append("(no commits)")
    return "\n".join(lines)


def main() -> int:
    ref = sys.argv[1] if len(sys.argv) > 1 else latest_tag()
    try:
        print(render(ref, collect(ref)))
    except subprocess.CalledProcessError as error:
        print(f"git failed: {error.stderr.strip()}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
