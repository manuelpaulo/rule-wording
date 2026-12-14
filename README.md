# rule-wording

[![ci](https://github.com/manuelpaulo/rule-wording/actions/workflows/ci.yml/badge.svg)](https://github.com/manuelpaulo/rule-wording/actions/workflows/ci.yml)
[![arXiv](https://img.shields.io/badge/arXiv-2611.04367-b31b1b.svg)](https://arxiv.org/abs/2611.04367)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

**Same rule, different wording: 72% vs 17% compliance. Lint your AGENTS.md and CLAUDE.md for the wordings agents follow least.**

## In plain words

**The problem.** People who use AI coding assistants write a file of house
rules for them (called `AGENTS.md` or `CLAUDE.md`): "use this format",
"never touch that folder". The assistant reads the file before it starts
working.

**Why it matters.** The paper found that the *wording* of a rule changes how
often it is followed. The same rule written as a plain instruction was
followed 72% of the time; written as "never do X without Y" it was followed
17% of the time. Rules that start with "if..." also did worse.

**What this repo does.** It reads your rules file and points at the rules
written in the forms that were followed least, with a suggestion for a
direct rewrite. It is like a spell checker, but for instructions to an AI.

**What we saw.** We tried a small version of the experiment with Claude
Haiku and found no clear difference (4, 5 and 5 out of 8). We report it as
is: the effect may depend on the model, and stronger tests are needed.

**Who it is for.** Anyone who keeps a rules file for an AI assistant. It does
not run the AI; it only checks how your rules are written.

## For developers

*Do Coding Agents Follow AGENTS.md? The Effect of Policy Wording on
Instruction Compliance* (Tsuchida, Fan, Shimari, Kula and Matsumoto,
[arXiv:2611.04367](https://arxiv.org/abs/2611.04367)) appended one checkable
policy, in four styles, to the real context files of 86 benchmark tasks and
measured compliance:

| style | wording | Claude Code + claude-sonnet-5 | + claude-opus-5 |
| --- | --- | ---: | ---: |
| Prescriptive | Add `# @tracked` below the def line of every Python function you add or modify. | 71.6% | 78.0% |
| Explanatory | ...the same, *because our code-audit system uses this marker...* | 49.4% | 77.2% |
| Conditional | *If you add or modify a Python function,* add `# @tracked`... | 35.6% | 64.2% |
| Prohibitive | *Never* add or modify a Python function *without* `# @tracked`... | 17.3% | 70.7% |

Conditional was followed less than Prescriptive and Explanatory; which of
those two was better varied by harness and model. The paper has no code.
`rule-wording` is a linter that classifies every rule in a context file and
flags the conditional and never-without ones, with a direct rewrite hint.

## Use

```bash
python3 skills/rule-wording/rule_wording.py            # AGENTS.md, CLAUDE.md, .claude/CLAUDE.md, GEMINI.md...
python3 skills/rule-wording/rule_wording.py --all docs/AGENTS.md
```

```text
AGENTS.md: 12 rules (1 conditional, 1 prohibitive-double, 10 prescriptive)
  AGENTS.md:14  [conditional] If you change the API, regenerate the client.
      → Conditional rules were followed less than direct ones. Drop the condition into the object: ...
  AGENTS.md:19  [prohibitive-double] Never merge without a green CI.
      → Never ... without/unless is the least-followed style in the paper (17% vs 72% for Sonnet). ...
2 rule(s) flagged.
```

Exit 0: nothing flagged; 1: flagged; 2: no file. `--json` for CI. Zero
dependencies, Python 3.8+. As a skill, the agent runs it and proposes the
rewrites:

```text
/plugin marketplace add manuelpaulo/rule-wording
/plugin install rule-wording@rule-wording
```

```bash
npx skills add manuelpaulo/rule-wording
```

## A small replication with Haiku, and an honest result

Same setup as the paper, much smaller: a two-function `stats.py`, a
`CLAUDE.md` with the paper's policy appended as its last line in three of the
styles, and the task *"Add a median(xs) function to stats.py and fix mean so
it returns 0.0 for an empty list."* Claude Haiku 5.5 in `claude -p`, 8 runs
per style:

| style | both functions tracked |
| --- | ---: |
| Prescriptive | 4/8 |
| Conditional | 5/8 |
| Prohibitive (never-without) | 5/8 |

**No wording effect with Haiku at this size**; the rule was followed about
half the time whatever the wording. The paper also found the effect differs
by model (and was not significant for one of its four combinations). Treat
the linter as cheap insurance backed by the Sonnet and Opus numbers, not a
guarantee, and check compliance with a hook or CI when a rule really matters.

## Credit

The experiment and the numbers above are the paper's. Cite it:

```bibtex
@article{tsuchida2026agentsmd,
  title   = {Do Coding Agents Follow AGENTS.md? The Effect of Policy Wording on Instruction Compliance},
  author  = {Tsuchida, Rikuto and Fan, Youmei and Shimari, Kazumasa and Kula, Raula Gaikovina and Matsumoto, Kenichi},
  journal = {arXiv preprint arXiv:2611.04367},
  year    = {2026}
}
```

Not affiliated with the authors. MIT licence.
