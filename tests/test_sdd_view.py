"""Tests of plugin/scripts/sdd_view.py: the server and the wait, on small projects.

    python3 -m unittest tests/test_sdd_view.py
"""

import http.client
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "plugin" / "scripts" / "sdd_view.py"
sys.path.insert(0, str(SCRIPT.parent))

import sdd_view  # noqa: E402

QUESTION = """id: 'Q-01'
title: '色'
status: open            # open | answered | settled | withdrawn
select: single
choices:
- id: A
  text: |
    赤
answer:
  selected: []          # letters
  text: ''

conclusion: ''         # the decision
history: []
"""
OPEN = {"approvals": {"requirements": {"generated": False, "approved": False}}}
WAITING = {"feature_name": "色", "change_size": "small", "approvals": {"requirements": {"generated": True, "approved": False}}}


def git(folder: Path, *words: str) -> None:
    subprocess.run(["git", "-C", str(folder), "-c", "user.name=t", "-c", "user.email=t@example.com", *words], check=True, capture_output=True)


def make(root: Path, name: str, state: dict, question: str = "") -> Path:
    spec = root / sdd_view.SPECS / name
    (spec / "qa").mkdir(parents=True, exist_ok=True)
    (spec / "spec.json").write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")
    (spec / "requirements.md").write_text("# 要件\n", encoding="utf-8")
    if question:
        (spec / "qa" / "Q-01.yaml").write_bytes(question.encode())
    return spec


class Answers(unittest.TestCase):
    def test_only_the_answer_changes(self) -> None:
        for text in (QUESTION, QUESTION.replace("\n", "\r\n")):
            given = sdd_view.with_answer(text, ["A"], "一行目: # 'x'\n\"二行目\"")
            end = "\r\n" if "\r\n" in text else "\n"
            before, after = text.split("answer:")[0], text[text.index(f"{end}{end}conclusion") :]
            self.assertTrue(given.startswith(before) and given.endswith(after))
            self.assertIn(f"""answer:{end}  selected: ["A"]{end}  text: "一行目: # 'x'\\n\\"二行目\\""{end}""", given)
            self.assertTrue(sdd_view.answered(given))
            self.assertFalse(sdd_view.answered(sdd_view.with_answer(given, [], "")))

    def test_what_counts_as_an_answer(self) -> None:
        for block, expected in {
            "answer:\n  selected: []\n  text: ''": False,
            "answer:\n  selected: []\n  text: |\n": False,
            "answer: {selected: [], text: ''}": False,
            "answer:\n  selected:\n  - A\n  text: ''": True,
            "answer:\n  selected: []\n  text: |\n    青\n": True,
            "answer:\n  selected: ['B']": True,
            "question: 青": False,
        }.items():
            self.assertEqual(sdd_view.answered(f"id: 'Q-01'\n{block}\nconclusion: 'x'\n"), expected, block)


class Served(unittest.TestCase):
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name) / "app"
        self.root.mkdir()
        git(self.root, "init", "-b", "main")
        make(self.root, "one", OPEN, QUESTION)
        make(self.root, "two", {})
        git(self.root, "add", ".")
        git(self.root, "commit", "-m", "x")
        self.tree = self.root.parent / "app.worktrees" / "two"
        git(self.root, "worktree", "add", str(self.tree), "-b", "spec/two")
        make(self.tree, "two", WAITING)
        make(self.tree, "one", WAITING)  # not this worktree's spec
        self.server = subprocess.Popen([sys.executable, str(SCRIPT), "serve", str(self.tree)], stdout=subprocess.PIPE, text=True)
        self.addCleanup(self.server.stdout.close)
        self.addCleanup(self.server.wait)
        self.addCleanup(self.server.kill)
        self.port = int(self.server.stdout.readline().rsplit(":", 1)[1])

    def call(self, method: str, path: str, body: object = None, **headers: str) -> tuple[int, object]:
        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        self.addCleanup(connection.close)
        connection.request(method, path, None if body is None else json.dumps(body), headers)
        reply = connection.getresponse()
        text = reply.read().decode()
        return reply.status, json.loads(text) if reply.headers["content-type"] == "application/json" else text

    def test_a_spec_is_read_in_its_own_worktree(self) -> None:
        found = self.call("GET", "/api/specs")[1]
        self.assertEqual(found["project"], "app")
        self.assertEqual({spec["name"]: spec["state"] for spec in found["specs"]}, {"one": OPEN, "two": WAITING})
        self.assertEqual([spec["open_questions"] for spec in found["specs"]], [1, 0])

    def test_an_answer_is_written_for_the_version_that_was_read(self) -> None:
        file = self.root / sdd_view.SPECS / "one" / "qa" / "Q-01.yaml"
        question = self.call("GET", "/api/specs/one")[1]["questions"][0]
        sent = {"answers": [{"id": "Q-01", "version": question["version"], "selected": ["A"], "text": "はい"}]}
        self.assertEqual(self.call("POST", "/api/specs/one/answers", sent)[0], 200)
        self.assertEqual(file.read_text(encoding="utf-8"), sdd_view.with_answer(QUESTION, ["A"], "はい"))
        self.assertEqual(self.call("POST", "/api/specs/one/answers", sent)[0], 409)  # the file is another one by now
        file.write_text(QUESTION.replace("status: open", "status: settled"), encoding="utf-8")
        sent["answers"][0]["version"] = self.call("GET", "/api/specs/one")[1]["questions"][0]["version"]
        self.assertEqual(self.call("POST", "/api/specs/one/answers", sent)[0], 409)

    def test_the_approval_is_written_once_and_only_for_what_was_read(self) -> None:
        def seen() -> str:
            return next(doc["version"] for doc in self.call("GET", "/api/specs/two")[1]["docs"] if doc["path"] == "requirements.md")

        spec, old = self.tree / sdd_view.SPECS / "two", seen()
        (spec / "requirements.md").write_text("# 変更後\n", encoding="utf-8")
        self.assertEqual(self.call("POST", "/api/specs/two/approve", {"version": old})[0], 409)
        self.assertEqual(self.call("POST", "/api/specs/two/approve", {"version": seen()})[0], 200)
        state = json.loads((spec / "spec.json").read_text(encoding="utf-8"))
        self.assertTrue(state["approvals"]["requirements"]["approved"] and state["ready_for_implementation"])
        self.assertEqual(state["feature_name"], "色")
        self.assertEqual(self.call("POST", "/api/specs/two/approve", {"version": seen()})[0], 409)

    def test_the_settings_are_written_for_the_version_that_was_read(self) -> None:
        file = self.root / sdd_view.SETTINGS  # of the main checkout, though the server was started in a worktree
        none = self.call("GET", "/api/settings")[1]
        self.assertEqual(none, {"text": "", "version": "", "changed_at": None})
        status, now = self.call("POST", "/api/settings", {"version": "", "text": "version: 1\n# 設定\n"})
        self.assertEqual((status, now["text"], file.read_text(encoding="utf-8")), (200, "version: 1\n# 設定\n", "version: 1\n# 設定\n"))
        self.assertEqual(self.call("POST", "/api/settings", {"version": "", "text": "x"})[0], 409)
        self.assertEqual(self.call("POST", "/api/settings", {"version": now["version"], "text": "version: 1\n"})[0], 200)

    def test_the_vocabulary_checks_are_the_files_or_the_templates_and_are_written_for_the_version_that_was_read(self) -> None:
        file = self.root / ".sdd/settings/wording.yaml"  # of the main checkout
        none = self.call("GET", "/api/checks")[1]
        self.assertEqual((none["version"], none["changed_at"]), ("", None))
        self.assertGreater(len(none["checks"]), 10)  # the list of the plugin's template
        wanted = [{"pattern": "青(?!空)", "message": "「部品 A」"}]
        self.assertEqual(self.call("POST", "/api/checks", {"version": "", "checks": [{"pattern": "青(", "message": ""}]}), (400, {"message": "正規表現エラー: 青("}))
        self.assertFalse(file.exists())
        status, now = self.call("POST", "/api/checks", {"version": "", "checks": wanted})
        self.assertEqual((status, now["checks"]), (200, wanted))
        self.assertTrue(now["changed_at"])
        self.assertIn("- pattern: '青(?!空)'", file.read_text(encoding="utf-8"))
        self.assertEqual(self.call("POST", "/api/checks", {"version": "", "checks": []})[0], 409)
        self.assertEqual(self.call("POST", "/api/checks", {"version": now["version"], "checks": []})[1]["checks"], [])

    def test_a_spec_gets_settings_of_its_own(self) -> None:
        file = self.tree / sdd_view.SPECS / "two" / "spec.json"
        sent = {"version": sdd_view.version(file), "settings": {"review": "task", "implementer": "project", "lean": "off"}}
        self.assertEqual(self.call("POST", "/api/specs/two/settings", sent)[0], 200)
        state = json.loads(file.read_text(encoding="utf-8"))
        self.assertEqual((state["settings"], state["feature_name"]), ({"review": "task", "lean": "off"}, "色"))
        self.assertEqual(self.call("POST", "/api/specs/two/settings", sent)[0], 409)

    def test_nothing_else_is_reached(self) -> None:
        self.assertEqual(self.call("GET", "/api/specs/two/files/requirements.md"), (200, "# 要件\n"))
        (self.root / "secret.md").write_text("x", encoding="utf-8")
        for path in ("/api/specs/one/files/../../../secret.md", "/api/specs/one/files/%2e%2e%2f%2e%2e%2f%2e%2e%2fsecret.md", "/api/specs/none", "/assets/none.js", "/api/x"):
            self.assertEqual(self.call("GET", path)[0], 404, path)
        self.assertEqual(self.call("GET", "/api/specs", host="example.com")[0], 403)
        self.assertEqual(self.call("GET", "/api/specs", origin="http://example.com")[0], 403)
        self.assertEqual(self.call("POST", "/api/specs/one/answers", {})[0], 400)


class Waits(unittest.TestCase):
    def test_it_ends_when_everything_is_answered_and_approved(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            asked, asks = make(Path(folder), "asked", OPEN, QUESTION), make(Path(folder), "asks", WAITING)
            waiting = subprocess.Popen([sys.executable, str(SCRIPT), "wait", str(asked), str(asks)], stdout=subprocess.PIPE, text=True)
            try:
                (asked / "qa" / "Q-01.yaml").write_text(sdd_view.with_answer(QUESTION, ["A"], ""), encoding="utf-8")
                (asks / "spec.json").write_text("{", encoding="utf-8")  # half written
                time.sleep(2.5)
                self.assertIsNone(waiting.poll())
                WAITING_DONE = json.dumps(WAITING).replace('"approved": false', '"approved": true')
                (asks / "spec.json").write_text(WAITING_DONE, encoding="utf-8")
                self.assertIn("asked, asks", waiting.communicate(timeout=10)[0])
                self.assertEqual(waiting.returncode, 0)
            finally:
                waiting.kill()

    def test_it_refuses_a_folder_that_is_no_spec(self) -> None:
        done = subprocess.run([sys.executable, str(SCRIPT), "wait", os.devnull], capture_output=True, text=True)
        self.assertEqual(done.returncode, 1)


if __name__ == "__main__":
    unittest.main()
