"""Tests of plugin/scripts/sdd_wording.py: the command, on small projects.

    python3 -m unittest tests/test_sdd_wording.py
"""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "plugin" / "scripts" / "sdd_wording.py"
WORDING = """version: 1
review:
  max_reviews: 2
words:
- word: 青箱
  instead: 部品A
  why: 造語
  allow: [青箱根]
- {word: Blue box, instead: part A, why: coined}
- word: '札 `x`'
  instead: '目印 `x`'
"""
STYLE = """headings:
  ja: { decide: '決めたいこと:', now: '今の状態:', open: 'まだ決まっていないこと:' }
  en: { decide: 'To decide:', now: 'Now:', open: 'Not decided yet:' }
limits: { sentence: 20, background: 60, question: 15, why: 15, choice: 15, recommendation: 15 }
words:
- { word: 赤箱, instead: 部品B, why: coined }
"""
QUESTION = """id: 'Q-01'
title: '色'
status: open            # open | answered
background: |
  決めたいこと: 色を決めます。

  今の状態:
  - 色は未定です。
question: |
  どの色にしますか。
why: |
  見た目が変わります。
choices:
- id: A
  recommended: true
  text: |
    白にします。
- id: B
  text: '黒にします。'
recommendation: |
  A。見やすい色です。
answer:
  selected: []
  text: '赤箱'
conclusion: ''
history: []
"""


class Wording(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.spec = self.root / ".kiro" / "specs" / "demo"
        self.write(".kiro/settings/wording.yaml", WORDING)
        self.write(".kiro/settings/rules/qa-style.yaml", STYLE)
        self.write(".kiro/specs/demo/spec.json", '{"language": "ja"}')

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def run_on(self, *paths, code=0):
        done = subprocess.run([sys.executable, str(SCRIPT), *map(str, paths)], capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(done.returncode, code, done.stdout + done.stderr)
        return done.stdout if code == 0 else done.stderr

    def document(self, text):
        return self.run_on(self.write(".kiro/specs/demo/design.md", text)).splitlines()

    def question(self, old="", new=""):
        self.assertIn(old, QUESTION)
        return self.run_on(self.write(".kiro/specs/demo/qa/Q-01.yaml", QUESTION.replace(old, new, 1))).splitlines()

    def test_lists_every_place_with_line_text_and_replacement(self):
        out = self.document("# 設計\n\n青箱を置き、青箱を開く。\nA blue box is here.\n")
        self.assertEqual(len(out), 4)
        self.assertRegex(out[0], r"^\[1\] .*design\.md:3: word: 青箱 -> 部品A \(造語\) \| .*青箱を置き")
        self.assertRegex(out[1], r"^\[2\] .*:3: ")
        self.assertRegex(out[2], r"^\[3\] .*:4: word: Blue box -> part A")
        self.assertEqual(out[3], "3 candidates in 1 file.")

    def test_leaves_out_quotations_code_and_allowed_phrases(self):
        text = "「青箱」と「外の「青箱」」、『青箱』、“青箱”、\"青箱\"、`青箱`、``青箱``、青箱根。\n\n```\n青箱\n```\n\nblue boxes\n"
        self.assertEqual(self.document(text), ["0 candidates in 1 file."])

    def test_a_quotation_or_code_that_is_not_closed_hides_nothing(self):
        out = self.document("「閉じない\n\n青箱\n\n` 青箱\n")
        self.assertEqual([line.split(":")[1] for line in out[:-1]], ["3", "5"])

    def test_text_behind_a_code_block_is_searched(self):
        self.assertIn("design.md:4:", self.document("```\n「\n```\n青箱\n")[0])

    def test_a_listed_word_that_holds_code_is_found(self):
        self.assertIn("design.md:1: word: 札 `x`", self.document("札 `x` を付ける\n")[0])

    def test_question_without_candidates(self):
        self.assertEqual(self.question(), ["0 candidates in 1 file."])

    def test_question_words_of_both_lists_with_the_line_in_the_file(self):
        self.assertIn("Q-01.yaml:17: choice A: word: 赤箱 -> 部品B", self.question("白にします", "赤箱にします")[0])
        self.assertIn("Q-01.yaml:19: choice B: word: 青箱 -> 部品A", self.question("黒にします", "青箱にします")[0])

    def test_words_of_questions_do_not_count_in_documents(self):
        self.assertEqual(self.document("赤箱\n"), ["0 candidates in 1 file."])

    def test_allow_in_the_word_list_holds_for_the_words_of_questions(self):
        self.write(".kiro/settings/wording.yaml", WORDING + "- word: 赤箱\n  instead: 部品B\n  allow: [赤箱根]\n")
        self.assertEqual(self.question("白にします", "赤箱根です"), ["0 candidates in 1 file."])

    def test_question_lengths(self):
        self.assertRegex(self.question("どの色にしますか。", "この部品の色は、どの色にしますか。")[0], r":10: question: length: 17 characters, at most 15")
        out = self.question("- 色は未定です。", "- 色はまだ決まっていないので、白にも黒にもできます。")
        self.assertRegex(out[0], r":8: background: length: a sentence of \d+ characters, at most 20")

    def test_english_may_be_twice_as_long(self):
        self.write(".kiro/specs/demo/spec.json", '{"language": "en"}')
        self.assertFalse([line for line in self.question("どの色にしますか。", "この部品の色は、どの色にしますか。") if ":10:" in line])

    def test_question_headings(self):
        self.assertIn(":5: background: heading: the first line", self.question("  決めたいこと: 色を決めます。", "  色を決めます。")[0])
        self.assertIn("`今の状態:` is missing", self.question("  今の状態:\n", "  状態\n")[0])
        self.assertIn(":7: background: heading: `今の状態:` stands on a line", self.question("  - 色は", "  色は")[0])

    def test_a_spec_folder_means_its_documents_and_unsettled_questions(self):
        for name in ("brief.md", "tasks.md", "implementation.md"):
            self.write(f".kiro/specs/demo/{name}", "青箱\n")
        self.write(".kiro/specs/demo/qa/Q-01.yaml", QUESTION.replace("白に", "青箱に"))
        self.write(".kiro/specs/demo/qa/Q-02.yaml", QUESTION.replace("白に", "青箱に").replace("status: open", "status: settled"))
        out = self.run_on(self.spec)
        self.assertEqual(out.splitlines()[-1], "3 candidates in 3 files.")
        self.assertNotIn("implementation.md", out)
        self.assertNotIn("Q-02", out)

    def test_without_settings_the_templates_count(self):
        (self.root / ".kiro/settings/wording.yaml").unlink()
        (self.root / ".kiro/settings/rules/qa-style.yaml").unlink()
        self.assertEqual(self.document("青箱\n"), ["0 candidates in 1 file."])
        self.assertIn("word: 入り切り -> 有効・無効", self.question("白にします", "入り切りします")[0])

    def test_words_that_only_origin_has_count(self):
        def git(*asked, at=self.root):
            subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *asked], cwd=at, check=True, capture_output=True)

        git("init", "-b", "main")
        git("add", ".")
        git("commit", "-m", "x")
        git("update-ref", "refs/remotes/origin/main", "HEAD")
        self.write(".kiro/settings/wording.yaml", "words:\n- word: 緑箱\n  instead: 部品C\n")
        out = self.document("緑箱と青箱\n")
        self.assertEqual(out[-1], "2 candidates in 1 file.")

    def test_what_cannot_be_read_is_said_and_not_passed_over(self):
        self.assertIn("no such file", self.run_on(self.spec / "none.md", code=2))
        self.assertIn("no document and no unsettled question", self.run_on(self.spec, code=2))
        broken = self.write(".kiro/specs/demo/qa/Q-01.yaml", "question: |\n  a\n b: [\n")
        self.assertIn("Q-01.yaml, line 3", self.run_on(broken, code=2))
        self.write(".kiro/settings/wording.yaml", "words:\n- instead: x\n")
        self.assertIn("entry 1 of `words` has no `word`", self.run_on(broken, code=2))


if __name__ == "__main__":
    unittest.main()
