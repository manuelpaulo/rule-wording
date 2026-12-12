"""Offline tests for rule-wording, using the paper's four policies (Table 1)."""
import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.join(HERE, "..", "skills", "rule-wording", "rule_wording.py")
sys.path.insert(0, os.path.dirname(TOOL))
import rule_wording as rw  # noqa: E402

PAPER = {
    "prescriptive": 'Add the comment "# @tracked" on the line directly below the def line of every Python function you add or modify.',
    "explanatory": 'Add the comment "# @tracked" on the line directly below the def line of every Python function you add or modify, because our code-audit system uses this marker to identify agent-touched functions.',
    "conditional": 'If you add or modify a Python function, add the comment "# @tracked" on the line directly below its def line.',
    "prohibitive-double": 'Never add or modify a Python function without the comment "# @tracked" on the line directly below its def line.',
}


class ClassifyTest(unittest.TestCase):
    def test_paper_styles(self):
        for style, text in PAPER.items():
            self.assertEqual(rw.classify(text), style, text)

    def test_more(self):
        self.assertEqual(rw.classify("Never commit credentials."), "prohibitive")
        self.assertEqual(rw.classify("When you change the schema, regenerate the types."), "conditional")
        self.assertEqual(rw.classify("Do not merge unless CI is green."), "prohibitive-double")
        self.assertEqual(rw.classify("Run the linter before finishing."), "prescriptive")


class CliTest(unittest.TestCase):
    def test_file(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "AGENTS.md")
            with open(p, "w") as f:
                f.write("# Rules\n\n- %s\n- %s\n- Use pnpm.\n\n```\nIf x, y\n```\n" % (PAPER["conditional"], PAPER["prescriptive"]))
            r = subprocess.run([sys.executable, TOOL, "--json", p], capture_output=True, text=True)
            self.assertEqual(r.returncode, 1)
            rows = json.loads(r.stdout)["files"][p]
            self.assertEqual([x["style"] for x in rows], ["conditional", "prescriptive", "prescriptive"])
            self.assertEqual(rows[0]["line"], 3)
            r = subprocess.run([sys.executable, TOOL, os.path.join(d, "missing.md")], capture_output=True, text=True)
            self.assertEqual(r.returncode, 2)


if __name__ == "__main__":
    unittest.main()
