#!/usr/bin/env python3
"""rule-wording: find the rules in AGENTS.md / CLAUDE.md that agents follow least, by how they are worded.

Tsuchida, Fan, Shimari, Kula and Matsumoto, "Do Coding Agents Follow
AGENTS.md? The Effect of Policy Wording on Instruction Compliance"
(arXiv:2611.04367), put one policy in four styles into the context files of
86 benchmark tasks. Compliance (Claude Code with claude-sonnet-5):

  Prescriptive  "Add X to every function you add or modify."          71.6%
  Explanatory   "... because our audit system uses this marker."      49.4%
  Conditional   "If you add or modify a function, add X."             35.6%
  Prohibitive   "Never add or modify a function without X."           17.3%

With claude-opus-5: 78.0 / 77.2 / 64.2 / 70.7. Conditional was followed less
than Prescriptive and Explanatory in their tests; which of those two was best
varied by harness and model.

This linter classifies each rule (list item or imperative line) in a context
file and flags the Conditional and Prohibitive ones, with a Prescriptive
rewrite hint. It does not rewrite your file.

  rule_wording.py [FILE ...]      # default: AGENTS.md CLAUDE.md .claude/CLAUDE.md
  rule_wording.py --json FILE

Exit 0: nothing flagged; 1: rules flagged; 2: no file found. Python 3.8+.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys

DEFAULT_FILES = ["AGENTS.md", "CLAUDE.md", ".claude/CLAUDE.md", "GEMINI.md", ".github/copilot-instructions.md"]
NEG = r"(never|do\s+not|don't|must\s+not|mustn't|should\s+not|shouldn't|no\s+one\s+may|avoid)"
PROHIBITIVE_DOUBLE = re.compile(r"\b%s\b[^.;]*\b(without|unless|except\s+(when|if))\b" % NEG, re.I)
PROHIBITIVE = re.compile(r"^\s*(\*\*)?%s\b" % NEG, re.I)
CONDITIONAL = re.compile(r"^\s*(\*\*)?(if|when|whenever|in\s+case|once|after|before|unless)\b[^,:]{3,}[,:]", re.I)
EXPLANATORY = re.compile(r"\b(because|so\s+that|since|otherwise|as\s+it|this\s+(keeps|ensures|prevents|avoids))\b", re.I)
LIST_ITEM = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+(.*)$")
IMPERATIVE = re.compile(r"^(always|never|do|don't|use|run|add|keep|write|prefer|avoid|make|put|call|check|commit|test|ensure|follow|read|update|if|when|whenever)\b", re.I)


def classify(rule: str) -> str:
    r = rule.strip()
    if PROHIBITIVE_DOUBLE.search(r):
        return "prohibitive-double"
    if CONDITIONAL.search(r):
        return "conditional"
    if PROHIBITIVE.search(r):
        return "prohibitive"
    if EXPLANATORY.search(r):
        return "explanatory"
    return "prescriptive"


HINTS = {
    "prohibitive-double": "Never ... without/unless is the least-followed style in the paper (17% vs 72% for Sonnet). "
                          "State the required action: \"Add X to every Y you add or modify.\"",
    "conditional": "Conditional rules were followed less than direct ones. Drop the condition into the object: "
                   "\"Add X to every Y you add or modify\" instead of \"If you add Y, add X.\"",
    "prohibitive": "Plain prohibitions are fine for one forbidden action; if the rule really requires something, "
                   "say what to do instead.",
}


def rules(text):
    in_code = False
    for n, line in enumerate(text.splitlines(), 1):
        if line.strip().startswith("```"):
            in_code = not in_code
            continue
        if in_code or not line.strip() or line.lstrip().startswith(("#", ">", "|", "<!--")):
            continue
        m = LIST_ITEM.match(line)
        body = m.group(1) if m else line.strip()
        body = re.sub(r"^\*\*[^*]+\*\*[:.]?\s*", lambda x: x.group(0) if re.match(r"^\*\*(never|if|when|do not|don't)", x.group(0), re.I) else "", body)
        if m or IMPERATIVE.match(body):
            yield n, body


def lint(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        text = f.read()
    out = []
    for n, body in rules(text):
        style = classify(body)
        out.append({"line": n, "style": style, "rule": body[:200], "flag": style in ("prohibitive-double", "conditional"),
                    "hint": HINTS.get(style)})
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="rule-wording", description=__doc__.split("\n")[0])
    ap.add_argument("files", nargs="*")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--all", action="store_true", help="list every rule with its style, not only flagged ones")
    a = ap.parse_args(argv)
    files = a.files or [f for f in DEFAULT_FILES if os.path.exists(f)]
    files = [f for f in files if os.path.isfile(f)]
    if not files:
        print("rule-wording: no context file found (looked for %s)" % ", ".join(a.files or DEFAULT_FILES), file=sys.stderr)
        return 2
    report = {f: lint(f) for f in files}
    flagged = sum(r["flag"] for rs in report.values() for r in rs)
    if a.json:
        print(json.dumps({"files": report, "flagged": flagged}, indent=1))
        return 1 if flagged else 0
    for f, rs in report.items():
        counts = {}
        for r in rs:
            counts[r["style"]] = counts.get(r["style"], 0) + 1
        print("%s: %d rules (%s)" % (f, len(rs), ", ".join("%d %s" % (v, k) for k, v in sorted(counts.items())) or "none"))
        for r in rs:
            if r["flag"] or a.all:
                print("  %s:%d  [%s] %s" % (f, r["line"], r["style"], r["rule"][:110]))
                if r["flag"]:
                    print("      → %s" % r["hint"])
    print("%d rule(s) flagged." % flagged if flagged else "No conditional or never-without rules.")
    return 1 if flagged else 0


if __name__ == "__main__":
    sys.exit(main())
