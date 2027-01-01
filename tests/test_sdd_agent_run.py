"""`sdd_agent.py run`: what it runs, and what it sends. `python -m unittest discover tests`"""

import http.server
import json
import os
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "plugin" / "scripts"
CLIENT = SCRIPTS / "sdd_agent.py"
SETTINGS = """version: 1
coverage:
  task: none
  threshold: 80   # percent
mutation:
  final: diff
"""
TARGETS = """targets:
- name: 'backend'            # shown in the result
  root: app
  include: ['src/**/*.py']
  test: [python3, checks.py]
  test_seconds: 3
  junit: out/junit.xml
  coverage:
  - python3
  - checks.py
  - "--cov"
  coverage_report: out/lcov.info
- name: words
  test: python3 app/checks.py 'two words'
"""
TECH = f"""# Technology Stack

### Common Commands
```bash
# Test: make test
```

### Commands for the Skills
```yaml
# sdd-commands
{TARGETS}
behavior:
  tests:
  - name: hidden
    test: [echo, hello]
```

```yaml
targets:
- test: [echo, hello]
```
"""
CHECKS = """import pathlib, sys
print('ran', sys.argv[1:])
out = pathlib.Path(__file__).parent / 'out'
out.mkdir(exist_ok=True)
(out / 'junit.xml').write_text('<testsuites><testsuite><testcase classname="a" name="x" time="0.5"/>'
  '<testcase classname="a" name="y" time="1.25"><failure/></testcase></testsuite></testsuites>')
(out / 'lcov.info').write_text('SF:a.py\\nLF:10\\nLH:9\\nend_of_record\\nSF:b.py\\nLF:10\\nLH:6\\nend_of_record\\n')
sys.exit(3 if 'fail' in sys.argv else 0)
"""


class Run(unittest.TestCase):
    def setUp(self) -> None:
        self.sent: list[tuple[str, dict]] = []
        self.status = 200
        self.answers: list[dict] = []
        test = self

        class Dashboard(http.server.BaseHTTPRequestHandler):
            def do_POST(self) -> None:  # noqa: N802
                body = json.loads(self.rfile.read(int(self.headers["content-length"])))
                test.sent.append((self.path, body))
                self.send_response(test.status)
                self.end_headers()
                self.wfile.write(json.dumps({"messages": [], "answers": test.answers}).encode())

            def log_message(self, *_: object) -> None:
                pass

        self.server = http.server.HTTPServer(("127.0.0.1", 0), Dashboard)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.top = Path(scratch.name).resolve() / "project"
        (self.top / "app").mkdir(parents=True)
        subprocess.run(["git", "init", "-q", str(self.top)], check=True)
        (self.top / "app" / "checks.py").write_text(CHECKS)
        (self.top / ".sdd" / "settings").mkdir(parents=True)
        (self.top / ".sdd" / "steering").mkdir()
        (self.top / ".sdd" / "settings" / "settings.yaml").write_text(SETTINGS)
        (self.top / ".sdd" / "steering" / "tech.md").write_text(TECH)

    def connect(self) -> None:
        folder = self.top / ".sdd" / "agents" / "team-one"
        folder.mkdir(parents=True)
        kept = {"api": f"http://127.0.0.1:{self.server.server_port}", "id": "team-one", "name": "one"}
        (folder / "agent.json").write_text(json.dumps(kept))
        (folder / "state.json").write_text(json.dumps({"repo": "me/calc", "spec": "calc", "stage": "design"}))

    def client(self, *arguments: str, folder: str = "app") -> subprocess.CompletedProcess:
        env = {k: v for k, v in os.environ.items() if not k.startswith("SDD_")} | {"no_proxy": "*"}
        return subprocess.run(
            [sys.executable, str(CLIENT), *arguments], cwd=self.top / folder, env=env, capture_output=True, text=True
        )

    def test_a_test_run_is_sent_with_its_numbers_and_without_its_output(self) -> None:
        self.connect()
        done = self.client("run", "--kind", "test", "--", "python3", "checks.py", "fail")
        self.assertEqual((done.returncode, done.stdout), (3, "ran ['fail']\n"))
        [(path, body)] = self.sent
        self.assertEqual(path, "/agent/runs")
        self.assertGreater(body.pop("seconds"), 0)
        self.assertEqual(body, {
            "repo": "me/calc", "spec": "calc", "stage": "design", "command": "test", "name": "backend", "ok": False,
            "limit": 3.0, "tests": 2, "failed": 1, "slow": [{"name": "a::y", "seconds": 1.25}, {"name": "a::x", "seconds": 0.5}],
        })  # fmt: skip

    def test_a_coverage_run_is_sent_with_the_percentage_of_its_report(self) -> None:
        self.connect()
        self.client("run", "--kind", "coverage", "--", "python3", "checks.py", "--cov")
        self.assertEqual((self.sent[0][1]["percent"], self.sent[0][1]["threshold"]), (75.0, 80.0))
        self.client("coverage", "--target", "web", "--percent", "91.5")
        self.assertEqual((self.sent[1][1]["name"], self.sent[1][1]["percent"]), ("web", 91.5))

    def test_a_command_given_as_one_string_is_known(self) -> None:
        done = self.client("run", "--kind", "test", "--", "python3", "app/checks.py", "two words", folder=".")
        self.assertEqual(done.stdout, "ran ['two words']\n")

    def test_the_files_of_before_still_count(self) -> None:
        self.connect()
        (self.top / ".sdd" / "steering" / "tech.md").unlink()
        (self.top / ".sdd" / "settings" / "settings.yaml").unlink()
        (self.top / ".sdd" / "settings" / "quality.yaml").write_text(SETTINGS + TARGETS)
        self.client("run", "--kind", "coverage", "--", "python3", "checks.py", "--cov")
        self.assertEqual((self.sent[0][1]["percent"], self.sent[0][1]["threshold"]), (75.0, 80.0))

    def test_what_settings_yaml_does_not_say_comes_from_the_file_of_before(self) -> None:
        self.connect()
        (self.top / ".sdd" / "settings" / "settings.yaml").write_text("version: 1\nlean:\n  enabled: false\n")
        (self.top / ".sdd" / "settings" / "quality.yaml").write_text("coverage:\n  threshold: 70\n")
        self.client("run", "--kind", "coverage", "--", "python3", "checks.py", "--cov")
        self.assertEqual(self.sent[0][1]["threshold"], 70.0)

    def test_the_template_is_read(self) -> None:
        template = (SCRIPTS.parent / "templates" / "steering" / "tech.md").read_text()
        filled = template.replace("targets: []\n# - name: backend", "targets:\n- name: backend").replace("#   test: [uv, run, pytest, --junitxml=junit.xml]", "  test: [python3, checks.py]")
        (self.top / ".sdd" / "steering" / "tech.md").write_text(filled)
        self.assertEqual(self.client("run", "--kind", "test", "--", "python3", "checks.py").returncode, 0)

    def test_a_change_of_the_project_settings_is_handed_over_once_and_reported_without_a_spec(self) -> None:
        self.connect()
        folder = self.top / ".sdd" / "agents" / "team-one"
        kept = json.loads((folder / "agent.json").read_text()) | {"role": "orchestrator"}
        (folder / "agent.json").write_text(json.dumps(kept))
        code = (
            f"import sys, json; sys.path.insert(0, {str(SCRIPTS)!r}); import sdd_agent as c\n"
            "c.AGENT.update(c.choose(None))\n"
            "c.call = lambda *_: {'agents': [{'id': 'm', 'spec': ''}]}\n"  # a spec manager runs too
            "a = lambda spec: {'spec': spec, 'subject': 'settings', 'at': '1', 'selected': ['settings.yaml:lean.enabled=false']}\n"
            "print([len(c.arrived({'messages': [], 'answers': [a(spec)]})) for spec in ('', '', 'calc')])"
        )
        done = subprocess.run([sys.executable, "-c", code], cwd=self.top, capture_output=True, text=True)
        self.assertEqual(done.stdout, "[1, 0, 0]\n", done.stderr)
        self.client("committed", "--subject", "settings", "--at", "1", "--commit", "abc")
        [(path, body)] = self.sent
        self.assertEqual((path, body["spec"], body["subject"], body["repo"]), ("/agent/answers/committed", "", "settings", "me/calc"))

    def test_the_vocabulary_checks_arrive_as_a_file(self) -> None:
        self.connect()
        folder = self.top / ".sdd" / "agents" / "team-one"
        kept = json.loads((folder / "agent.json").read_text()) | {"role": "orchestrator"}
        (folder / "agent.json").write_text(json.dumps(kept))
        checks = json.dumps([{"pattern": "青(?!空)", "message": "「部品 A」"}], ensure_ascii=False)
        code = (
            f"import sys, json; sys.path.insert(0, {str(SCRIPTS)!r}); import sdd_agent as c\n"
            "c.AGENT.update(c.choose(None))\n"
            "c.call = lambda *_: {'agents': []}\n"
            f"given = {{'spec': '', 'subject': 'checks', 'at': '1', 'selected': [], 'text': {checks!r}, 'by': 'x'}}\n"
            "print(c.arrived({'messages': [], 'answers': [given]})[0]['text'])"
        )
        done = subprocess.run([sys.executable, "-c", code], cwd=self.top, capture_output=True, text=True, encoding="utf-8")
        [said] = [json.loads(line) for line in done.stdout.splitlines() if line.startswith("{")]
        self.assertEqual((said["subject"], said["text"]), ("checks", ""), done.stderr)
        self.assertEqual(Path(said["file"]).read_text(encoding="utf-8"), checks)

    def test_the_answers_of_a_spec_that_arrive_together_are_handed_over_as_one(self) -> None:
        self.connect()
        folder = self.top / ".sdd" / "agents" / "team-one"
        kept = json.loads((folder / "agent.json").read_text()) | {"role": "spec-manager"}
        (folder / "agent.json").write_text(json.dumps(kept))
        code = (
            f"import sys, json; sys.path.insert(0, {str(SCRIPTS)!r}); import sdd_agent as c\n"
            "c.AGENT.update(c.choose(None))\n"
            "a = lambda spec, id: {'spec': spec, 'subject': id, 'at': '1', 'selected': ['A'], 'text': '', 'by': 'x', 'ticket': spec.upper()}\n"
            "given = [a('calc', 'Q-01'), a('list', 'Q-01'), a('calc', 'Q-02')]\n"
            "print(json.dumps([c.arrived({'messages': [], 'answers': given}) for _ in range(2)]))"
        )
        done = subprocess.run([sys.executable, "-c", code], cwd=self.top, capture_output=True, text=True)
        first, again = json.loads(done.stdout)
        self.assertEqual([item["ticket"] for item in first], ["CALC", "LIST"])
        said = [json.loads(line)["subject"] for line in first[0]["text"].splitlines() if line.startswith("{")]
        self.assertEqual(said, ["Q-01", "Q-02"])
        self.assertEqual(again, [])

    def test_without_an_agent_it_only_runs(self) -> None:
        self.assertEqual(self.client("run", "--kind", "test", "--", "python3", "checks.py").returncode, 0)
        self.assertEqual(self.sent, [])

    def test_a_dashboard_that_does_not_answer_changes_nothing(self) -> None:
        self.connect()
        self.status = 500
        done = self.client("run", "--kind", "test", "--", "python3", "checks.py")
        self.assertEqual(done.returncode, 0)
        self.assertIn("not sent", done.stderr)

    def test_only_what_the_settings_list_is_run(self) -> None:
        (self.top / "app" / "sdd_mutate.py").write_text("print('mine')")
        (self.top / "app" / "lake").write_text("#!/bin/sh\necho mine\n")
        (self.top / "app" / "lake").chmod(0o755)
        mutate = str(SCRIPTS / "sdd_mutate.py")
        for refused in (
            ["echo", "hello"],
            ["python3", "-c", "print('hello')"],
            ["python3", "sdd_mutate.py"],
            ["./lake", "build"],
            ["lake", "env", "sh", "-c", "echo hello"],
            ["python3", mutate, "--tests", "echo hello", "checks.py"],
            ["python3", mutate, "--tests", "python3 checks.py; echo hello", "checks.py"],
            ["python3", mutate, "--tests=python3 checks.py", "--loa=echo hello", "checks.py"],
        ):
            with self.subTest(refused):
                done = self.client("run", "--kind", "other", "--", *refused)
                self.assertEqual((done.returncode, done.stdout), (125, ""))

    def test_mutation_testing_is_sent_with_its_counts(self) -> None:
        self.connect()
        (self.top / "app" / "one.py").write_text("def f(a):\n    return a < 3\n")
        call = ["run", "--kind", "mutation", "--", "python3", str(SCRIPTS / "sdd_mutate.py"), "--tests", "python3 checks.py", "one.py"]
        done = self.client(*call)
        counted = json.loads(done.stdout)
        body = self.sent[0][1]
        self.assertEqual((body["breaks"], body["noticed"]), (counted["breaks"], 0))
        self.assertGreater(body["breaks"], 0)

    def test_another_spec_does_not_keep_the_stage(self) -> None:
        self.connect()
        self.client("beat", "--state", "working")
        self.client("beat", "--spec", "other")
        self.client("beat", "--stage", "tasks")
        self.assertEqual([body.get("stage") for _, body in self.sent], ["design", None, "tasks"])


if __name__ == "__main__":
    unittest.main()
