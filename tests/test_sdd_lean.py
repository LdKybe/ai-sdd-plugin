"""Tests of plugin/scripts/sdd_lean.py, on small models that the real Lean builds.

    python3 -m unittest discover tests

Needs `lake` on the PATH or in ~/.elan/bin. Without it these tests fail; they do not skip.
"""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "plugin" / "scripts" / "sdd_lean.py"
LAKEFILE = """name = "models"
defaultTargets = [{targets}]

[[lean_lib]]
name = "Models"
globs = ["Models.+"]

[[lean_lib]]
name = "Other"
"""
DEFS = "namespace Counter\ndef up (n : Nat) : Nat := n + 1\nend Counter\n"
STATEMENTS = """import Models.Counter.Defs
namespace Counter
def grows (n : Nat) : Prop := n < up n
-- 増やすと、必ず大きくなる。
def alwaysGrows : Prop := ∀ n, grows n
def
  neverZero :
    Prop := ∀ n, up n ≠ 0
end Counter
"""
PROOFS = """import Models.Counter.Statements
namespace Counter
theorem alwaysGrows_proved : alwaysGrows := fun n => Nat.lt_succ_self n
theorem neverZero_proved : neverZero := fun n => Nat.succ_ne_zero n
end Counter
"""


class LeanCheck(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.project = Path(scratch.name)
        self.lean = self.project / "lean"
        self.model("Counter", DEFS, STATEMENTS, PROOFS)
        (self.lean / "Other.lean").write_text("")
        (self.lean / "lean-toolchain").write_text("leanprover/lean4:v4.37.1\n")
        self.targets('"Models"')

    def targets(self, targets):
        (self.lean / "lakefile.toml").write_text(LAKEFILE.format(targets=targets))

    def model(self, name, defs, statements, proofs, readme="# Model\n"):
        folder = self.lean / "Models" / name
        folder.mkdir(parents=True, exist_ok=True)
        for file, text in (("Defs.lean", defs), ("Statements.lean", statements), ("Proofs.lean", proofs), ("README.md", readme)):
            (folder / file).write_text(text, encoding="utf-8")

    def check(self, code, *arguments, **environment):
        done = subprocess.run([sys.executable, str(SCRIPT), *arguments], cwd=self.project, capture_output=True,
                              text=True, encoding="utf-8", env={**os.environ, **environment})  # fmt: skip
        self.assertEqual(done.returncode, code, done.stdout + done.stderr)
        return done.stdout

    def test_passes_when_every_condition_is_proved(self):
        output = self.check(0)
        self.assertIn("proved    Counter.alwaysGrows (axioms: none)", output)
        self.assertIn("proved    Counter.neverZero", output)
        self.assertIn("not conditions, because they take arguments: Counter.grows", output)
        self.assertIn("PASSED", output)

    def test_takes_the_folder_as_an_argument(self):
        self.lean.rename(self.project / "models")
        self.check(0, "models")
        self.assertIn("NOT RUN", self.check(2))

    def test_fails_when_a_proof_does_not_build(self):
        self.model("Counter", DEFS, STATEMENTS, PROOFS.replace("Nat.succ_ne_zero n", "Nat.lt_succ_self n"))
        output = self.check(1)
        self.assertIn("`lake build` failed", output)
        self.assertIn("Proofs.lean:4", output)
        self.assertNotIn("PASSED", output)

    def test_builds_a_model_the_default_targets_leave_out(self):
        self.targets('"Other"')
        self.check(0)
        self.model("Counter", DEFS, STATEMENTS, PROOFS.replace("Nat.succ_ne_zero n", "Nat.lt_succ_self n"))
        self.check(1)

    def test_fails_on_every_forbidden_word_in_every_file(self):
        words = "sorry axiom native_decide unsafe partial"
        self.model("Counter", f"-- {words}\n{DEFS}", f"-- {words}\n{STATEMENTS}", f"-- {words}\n{PROOFS}")
        output = self.check(1)
        for file in ("Defs", "Statements", "Proofs"):
            for word in words.split():
                self.assertIn(f"Counter: {file}.lean:1: forbidden word `{word}`", output)

    def test_a_longer_word_is_not_a_forbidden_one(self):
        self.model("Counter", f"-- partially axioms partial_fixpoint\n{DEFS}", STATEMENTS, PROOFS)
        self.check(0)

    def test_fails_when_a_condition_has_no_theorem(self):
        self.model("Counter", DEFS, STATEMENTS, PROOFS.replace("neverZero_proved", "other"))
        self.assertIn("Counter.neverZero has no theorem `neverZero_proved : neverZero`", self.check(1))

    def test_fails_when_the_theorem_states_something_else(self):
        self.model("Counter", DEFS, STATEMENTS, PROOFS.replace("neverZero := fun n => Nat.succ_ne_zero n", "True := trivial"))
        self.assertIn("Counter.neverZero has no theorem", self.check(1))

    def test_an_unproved_condition_passes_only_on_its_own_line_of_the_readme(self):
        proofs = PROOFS.replace("neverZero_proved", "other")
        self.model("Counter", DEFS, STATEMENTS, proofs, "| `Statements.lean` | `alwaysGrows`, `neverZero` |\n")
        self.check(1)
        self.model("Counter", DEFS, STATEMENTS, proofs, "- unproved: `neverZero` (`tests/test_counter.py`)\n")
        self.assertIn("unproved  Counter.neverZero (listed in README.md)", self.check(0))

    def test_reports_a_readme_that_is_out_of_date(self):
        self.model("Counter", DEFS, STATEMENTS, PROOFS, "- unproved: `neverZero`\n- unproved: `gone`\n")
        output = self.check(0)
        self.assertIn("README.md still lists Counter.neverZero as unproved", output)
        self.assertIn("there is no such condition: gone", output)

    def test_fails_on_an_axiom_that_is_not_permitted(self):
        self.model("Counter", DEFS, STATEMENTS.replace("∀ n, up n ≠ 0", "up 3 = 4"),
                   PROOFS.replace("fun n => Nat.succ_ne_zero n", "by unfold neverZero; decide +native"))  # fmt: skip
        self.assertIn("neverZero_proved rests on an axiom that is not permitted", self.check(1))

    def test_allows_the_permitted_axioms(self):
        self.model("Counter", DEFS, STATEMENTS.replace("∀ n, up n ≠ 0", "∀ p : Prop, p ∨ ¬p"),
                   PROOFS.replace("fun n => Nat.succ_ne_zero n", "Classical.em"))  # fmt: skip
        self.assertIn("(axioms: Classical.choice, Quot.sound, propext)", self.check(0))

    def test_fails_when_there_is_no_condition(self):
        self.model("Counter", DEFS, "import Models.Counter.Defs\n", "import Models.Counter.Statements\n")
        self.assertIn("Statements.lean has no condition", self.check(1))

    def test_fails_when_a_file_is_missing(self):
        (self.lean / "Models" / "Counter" / "Proofs.lean").unlink()
        self.assertIn("Proofs.lean is missing", self.check(1))

    def test_checks_every_model(self):
        self.model("Second", "", "namespace Second\ndef fine : Prop := True\nend Second\n", "import Models.Second.Statements\n")
        output = self.check(1)
        self.assertIn("proved    Counter.neverZero", output)
        self.assertIn("Second: Second.fine has no theorem", output)

    def test_does_not_pass_without_lake(self):
        output = self.check(2, PATH="", HOME=str(self.project), USERPROFILE=str(self.project))
        self.assertIn("NOT RUN: `lake`", output)


if __name__ == "__main__":
    unittest.main()
