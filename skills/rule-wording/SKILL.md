---
name: rule-wording
description: "Check how the rules in AGENTS.md, CLAUDE.md or other agent context files are worded, and rewrite conditional (If you X, do Y) and never-without rules as direct instructions. Use when writing or reviewing an agent context file or when an agent keeps ignoring a rule. Based on arXiv:2611.04367."
---

# rule-wording

Coding agents followed "Never X without Y" and "If X, do Y" rules less often
than direct "Do Y for every X" rules (arXiv:2611.04367).

## Procedure

1. Run `python3 rule_wording.py` (next to this file) in the repository root,
   or pass the context files as arguments.
2. For each flagged rule, propose a direct rewrite that keeps the meaning:
   - `If you add a migration, update schema.sql.` →
     `Update schema.sql in every change that adds a migration.`
   - `Never merge without a green CI.` → `Merge only after CI is green.`
3. Show the rewrites to the user before changing the file; run the linter
   again after editing.

## Example

```text
$ python3 rule_wording.py AGENTS.md
AGENTS.md: 12 rules (1 conditional, 11 prescriptive)
  AGENTS.md:14  [conditional] If you change the API, regenerate the client.
      → Conditional rules were followed less than direct ones. ...
1 rule(s) flagged.
```

## Validation

Exit 0 means no conditional or never-without rules remain.

## If something goes wrong

- A rule is misclassified (for example a heading or a sentence that is not a
  rule): ignore it; the linter only reports.
- No file found (exit 2): pass the path of the context file explicitly.
