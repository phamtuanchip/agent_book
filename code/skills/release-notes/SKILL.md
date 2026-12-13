---
name: release-notes
description: Drafts release notes from the git history since the last tag (or a given ref). Use when the user asks for release notes, a changelog entry or "what changed since X".
allowed-tools: Bash(python3 *)
---
# Release notes

1. Collect the facts with the bundled script, which groups commits deterministically, so you do not have to read the
   whole log:

   ```bash
   python3 ${CLAUDE_SKILL_DIR}/scripts/collect_commits.py            # since the last tag
   python3 ${CLAUDE_SKILL_DIR}/scripts/collect_commits.py v1.2.0     # since a ref the user named
   ```

2. Write the notes from the script's output only:
   - One short paragraph for users first: what they will notice.
   - Then the sections the script printed (Features, Fixes, Other), rewritten as plain sentences. Keep commit
     hashes in parentheses so readers can check.
   - Drop "Other" entries that do not matter to users (formatting, CI) unless the user asked for everything.
3. Never invent a change that is not in the script's output. If the output is empty, say there is nothing to release.
