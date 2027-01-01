"""Tests of plugin/scripts/sdd_wording.py: the command, on small projects.

    python3 -m unittest tests/test_sdd_wording.py
"""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "plugin" / "scripts" / "sdd_wording.py"
WORDING = """version: 1
review:
  documents: [brief.md, design.md, tasks.md]

# the list
checks:
- pattern: '青箱(?!根)'
  message: '「部品A」'
- {pattern: '(?i)blue box(?!es)', message: part A}
- pattern: '札 `x`'
  message: '目印 `x`'
"""
QUESTION = """id: 'Q-01'
title: '色を決めるか'
status: open            # open | answered
background: |
  画面の色が未定です。

  そのため、色を決める必要があります。
choices:
- id: A
  recommended: true
  text: |
    白: 白にします。
- id: B
  text: '黒: 黒にします。'
recommendation: |
  A。見やすい色です。
answer:
  selected: []
  text: '青箱'
conclusion: ''
history: []
"""


class Wording(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.spec = self.root / ".sdd" / "specs" / "demo"
        self.spec.mkdir(parents=True)
        self.write(".sdd/settings/wording.yaml", WORDING)

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def run_on(self, *paths, code=0):
        done = subprocess.run([sys.executable, str(SCRIPT), *map(str, paths)], capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(done.returncode, code, done.stdout + done.stderr)
        return done.stdout if code == 0 else done.stderr

    def git(self, *asked):
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *asked], cwd=self.root, check=True, capture_output=True)

    def on_origin(self):
        """What the project holds now is what the default branch on origin has."""
        self.git("init", "-b", "main")
        self.git("add", ".")
        self.git("commit", "-m", "x")
        self.git("update-ref", "refs/remotes/origin/main", "HEAD")

    def document(self, text):
        return self.run_on(self.write(".sdd/specs/demo/design.md", text)).splitlines()

    def question(self, old="", new=""):
        self.assertIn(old, QUESTION)
        return self.run_on(self.write(".sdd/specs/demo/qa/Q-01.yaml", QUESTION.replace(old, new, 1))).splitlines()

    def set_checks(self, checks, code=0):
        given = self.write("given.json", json.dumps(checks, ensure_ascii=False))
        return self.run_on("set", self.root, given, code=code)

    def test_lists_every_place_with_line_text_and_message(self):
        out = self.document("# 設計\n\n青箱を置き、青箱を開く。\nA Blue Box is here.\n")
        self.assertEqual(len(out), 4)
        self.assertRegex(out[0], r"^\[1\] .*design\.md:3: 青箱 -> 「部品A」 \| 青箱を置き")
        self.assertRegex(out[1], r"^\[2\] .*:3: ")
        self.assertRegex(out[2], r"^\[3\] .*:4: Blue Box -> part A")
        self.assertEqual(out[3], "3 places in 1 file.")

    def test_a_pattern_is_a_regular_expression(self):
        self.assertEqual(self.document("青箱根と blue boxes\n"), ["0 places in 1 file."])

    def test_leaves_out_quotations_and_code(self):
        text = "「青箱」と「外の「青箱」」、『青箱』、“青箱”、\"青箱\"、`青箱`、``青箱``。\n\n```\n青箱\n```\n"
        self.assertEqual(self.document(text), ["0 places in 1 file."])

    def test_a_quotation_or_code_that_is_not_closed_hides_nothing(self):
        out = self.document("「閉じない\n\n青箱\n\n` 青箱\n")
        self.assertEqual([line.split(":")[1] for line in out[:-1]], ["3", "5"])

    def test_text_behind_a_code_block_is_searched(self):
        self.assertIn("design.md:4:", self.document("```\n「\n```\n青箱\n")[0])

    def test_a_pattern_that_holds_code_is_found(self):
        self.assertIn("design.md:1: 札 `x` -> 目印 `x`", self.document("札 `x` を付ける\n")[0])

    def test_question_without_places(self):
        self.assertEqual(self.question(), ["0 places in 1 file."])

    def test_question_fields_with_the_line_in_the_file(self):
        self.assertIn("Q-01.yaml:2: title: 青箱 -> 「部品A」", self.question("色を決めるか", "青箱の色を決めるか")[0])
        self.assertIn("Q-01.yaml:7: background: 青箱", self.question("そのため、色", "そのため、青箱の色")[0])
        self.assertIn("Q-01.yaml:12: choice A: 青箱", self.question("白にします", "青箱にします")[0])
        self.assertIn("Q-01.yaml:14: choice B: 青箱", self.question("黒にします", "青箱にします")[0])
        self.assertIn("Q-01.yaml:16: recommendation: 青箱", self.question("見やすい色", "青箱の色")[0])

    def test_a_spec_folder_means_its_documents_and_unsettled_questions(self):
        for name in ("brief.md", "tasks.md", "implementation.md", "en/brief.md"):
            self.write(f".sdd/specs/demo/{name}", "青箱\n")
        self.write(".sdd/specs/demo/qa/Q-01.yaml", QUESTION.replace("白に", "青箱に"))
        self.write(".sdd/specs/demo/qa/Q-02.yaml", QUESTION.replace("白に", "青箱に").replace("status: open", "status: settled"))
        out = self.run_on(self.spec)
        self.assertEqual(out.splitlines()[-1], "3 places in 3 files.")
        self.assertNotIn("implementation.md", out)
        self.assertNotIn("en/", out)
        self.assertNotIn("Q-02", out)

    def test_a_document_written_in_english_is_searched_in_its_copy_in_the_users_language(self):
        self.write(".sdd/specs/demo/spec.json", '{"language": "ja"}')
        for name in ("design.md", "brief.md"):
            self.write(f".sdd/specs/demo/{name}", "Blue Box\n")
        self.write(".sdd/specs/demo/ja/design.md", "青箱\n")
        out = self.run_on(self.spec)
        self.assertIn("ja/design.md:1: 青箱", out.replace("\\", "/"))
        self.assertEqual(out.splitlines()[-1], "2 places in 2 files.")  # the copy, and brief.md, which has none

    def test_without_settings_the_template_counts(self):
        (self.root / ".sdd/settings/wording.yaml").unlink()
        self.write(".sdd/specs/demo/research.md", "青箱を確かめる。\n")
        out = self.run_on(self.spec).splitlines()
        self.assertIn("research.md:1: 確かめ -> 「確認」", out[0])
        self.assertEqual(out[-1], "1 place in 1 file.")

    def test_without_checks_in_the_file_the_list_of_the_template_counts(self):
        self.write(".sdd/settings/wording.yaml", "review:\n  documents: [design.md]\n")
        self.assertIn("確かめ -> 「確認」", self.document("青箱を確かめる。\n")[0])

    def test_an_empty_list_searches_for_nothing(self):
        self.write(".sdd/settings/wording.yaml", "checks: []\n")
        self.assertEqual(self.document("青箱を確かめる。\n"), ["0 places in 1 file."])

    def test_the_default_branch_on_origin_counts_before_a_spec_s_folder(self):
        self.on_origin()
        self.git("worktree", "add", "-b", "spec/demo", str(self.root) + ".worktrees/demo")
        self.addCleanup(shutil.rmtree, str(self.root) + ".worktrees", True)
        other = Path(str(self.root) + ".worktrees/demo")
        (other / ".sdd/settings/wording.yaml").write_text("checks:\n- {pattern: 緑箱, message: 部品C}\n", encoding="utf-8")
        (other / ".sdd/specs/demo").mkdir(parents=True)
        (other / ".sdd/specs/demo/design.md").write_text("緑箱と青箱\n", encoding="utf-8")
        out = self.run_on(other / ".sdd/specs/demo/design.md").splitlines()
        self.assertIn("青箱 -> 「部品A」", out[0])
        self.assertEqual(out[-1], "1 place in 1 file.")

    def test_a_change_in_the_main_checkout_that_is_not_on_origin_counts_instead(self):
        self.on_origin()
        self.write(".sdd/settings/wording.yaml", "checks:\n- {pattern: 緑箱, message: 部品C}\n")
        out = self.document("緑箱と青箱\n")
        self.assertIn("緑箱 -> 部品C", out[0])
        self.assertEqual(out[-1], "1 place in 1 file.")
        self.git("commit", "-m", "y", ".sdd/settings/wording.yaml")
        self.assertIn("緑箱 -> 部品C", self.document("緑箱と青箱\n")[0])

    def test_what_cannot_be_read_is_said_and_not_passed_over(self):
        self.assertIn("no such file", self.run_on(self.spec / "none.md", code=2))
        self.assertIn("no document and no unsettled question", self.run_on(self.spec, code=2))
        broken = self.write(".sdd/specs/demo/qa/Q-01.yaml", "title: |\n  a\n b: [\n")
        self.assertIn("Q-01.yaml, line 3", self.run_on(broken, code=2))
        document = self.write(".sdd/specs/demo/design.md", "青箱\n")
        self.write(".sdd/settings/wording.yaml", "checks:\n- message: x\n")
        self.assertIn("entry 1 of `checks` has no `pattern`", self.run_on(document, code=2))
        self.write(".sdd/settings/wording.yaml", "checks:\n- {pattern: '青(箱', message: x}\n")
        self.assertIn("entry 1 of `checks`: `青(箱` is no regular expression", self.run_on(document, code=2))
        self.write(".sdd/settings/wording.yaml", "words:\n- word: 青箱\n  instead: 部品A\n")
        self.assertIn("`words` is no longer read", self.run_on(document, code=2))

    def test_set_replaces_the_list_and_keeps_the_rest_of_the_file(self):
        self.write(".sdd/settings/wording.yaml", WORDING + "\n# after\nother: 1\n")
        self.set_checks([{"pattern": "緑箱", "message": "「部品C」"}, {"pattern": "it's|(?<!a)b: #", "message": "say 'x'"}])
        text = (self.root / ".sdd/settings/wording.yaml").read_text(encoding="utf-8")
        self.assertIn("  documents: [brief.md, design.md, tasks.md]\n\n# the list\nchecks:\n- pattern: '緑箱'\n  message: '「部品C」'\n", text)
        self.assertTrue(text.endswith("\n# after\nother: 1\n"), text)
        self.assertNotIn("青箱", text)
        out = self.document("緑箱と青箱、it's\n")
        self.assertIn("緑箱 -> 「部品C」", out[0])
        self.assertIn("it's -> say 'x'", out[1])
        self.assertEqual(out[-1], "2 places in 1 file.")

    def test_set_adds_the_list_to_a_file_without_one_and_makes_a_missing_file(self):
        self.write(".sdd/settings/wording.yaml", "version: 1\nreview:\n  documents: [design.md]\n")
        self.set_checks([{"pattern": "緑箱", "message": "部品C"}])
        text = (self.root / ".sdd/settings/wording.yaml").read_text(encoding="utf-8")
        self.assertEqual(text, "version: 1\nreview:\n  documents: [design.md]\n\nchecks:\n- pattern: '緑箱'\n  message: '部品C'\n")
        (self.root / ".sdd/settings/wording.yaml").unlink()
        self.set_checks([])
        self.assertEqual((self.root / ".sdd/settings/wording.yaml").read_text(encoding="utf-8"), "version: 1\n\nchecks: []\n")

    def test_set_refuses_what_the_search_could_not_read_and_changes_nothing(self):
        for checks, said in (
            ([{"pattern": "青(箱", "message": "x"}], "entry 1 of `checks`: `青(箱` is no regular expression"),
            ([{"pattern": "", "message": "x"}], "entry 1 of `checks` has no `pattern`"),
            ([{"pattern": "a", "message": "x\ny"}], "entry 1 of `checks`: more than one line"),
            ({"pattern": "a"}, "`checks` is not a list"),
        ):
            self.assertIn(said, self.set_checks(checks, code=2))
            self.assertEqual((self.root / ".sdd/settings/wording.yaml").read_text(encoding="utf-8"), WORDING)


if __name__ == "__main__":
    unittest.main()
