"""`sdd_agent.py listen`: what it starts Claude Code with. `python -m unittest discover tests`"""

import http.server
import hashlib
import json
import os
import signal
import stat
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path

CLIENT = Path(__file__).resolve().parent.parent / "plugin" / "scripts" / "sdd_agent.py"
# Stands in for `claude`: keeps its arguments, and answers, or fails as asked.
CLAUDE = f"""#!{sys.executable}
import json, os, sys, time
if "status" in sys.argv[1:3]:
    sys.exit(0)  # signed in
if sys.argv[1:3] == ["plugin", "list"]:
    sys.exit(print(os.environ.get("PLUGINS", "[]")))
with open(os.environ["CALLS"], "a", encoding="utf-8") as file:
    file.write(json.dumps([*sys.argv[1:], sys.stdin.read()]) + "\\n")
began = time.monotonic()
time.sleep(float(os.environ.get("TAKES", 0)))
with open(os.environ["CALLS"] + ".talks", "a", encoding="utf-8") as file:
    argv = sys.argv
    session = next((argv[argv.index(name) + 1] for name in ("--resume", "--session-id") if name in argv), "")
    file.write(json.dumps([os.environ.get("SDD_TALK"), session, "--resume" in argv, began, time.monotonic()]) + "\\n")
print(os.environ.get("EVENTS") or "-")
sys.exit(int(os.environ["CODE"]))
"""


class Dashboard(http.server.BaseHTTPRequestHandler):
    waiting: list[dict[str, str]] = []
    model: str | None = ""  # None: a dashboard that knows no models
    effort = ""
    beats: list[dict[str, object]] = []

    def do_POST(self) -> None:  # noqa: N802
        sent = json.loads(self.rfile.read(int(self.headers["content-length"])))
        cls = type(self)
        cls.beats.append(sent)
        if sent.get("talk"):  # nothing is handed to one conversation: the agent hands it out
            return self.give({"messages": [], "answers": [], "model": cls.model or "", "effort": cls.effort})
        result = {"messages": cls.waiting, "answers": []} | ({} if cls.model is None else {"model": cls.model, "effort": cls.effort})
        cls.waiting = []
        self.give(result)

    def give(self, result: dict[str, object]) -> None:
        data = json.dumps(result).encode()
        self.send_response(200)
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *shown: object) -> None:
        pass


@unittest.skipIf(os.name == "nt", "the stand-in for claude is a script with a first line that names Python")
class Models(unittest.TestCase):
    def setUp(self) -> None:
        server = http.server.ThreadingHTTPServer(("localhost", 0), Dashboard)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.top = Path(folder.name).resolve()
        self.folder = self.top / ".sdd" / "agents" / "sdd-one"
        self.folder.mkdir(parents=True)
        agent = {"id": "sdd-one", "name": "one", "role": "validator", "project": "SDD", "api": f"http://localhost:{server.server_port}"}
        (self.folder / "agent.json").write_text(json.dumps(agent), encoding="utf-8")
        claude = self.top / "bin" / "claude"
        claude.parent.mkdir()
        claude.write_text(CLAUDE, encoding="utf-8")
        claude.chmod(claude.stat().st_mode | stat.S_IXUSR)
        (claude.parent / "codex").symlink_to(claude)

    def called(self, model: str | None, code: int = 0) -> str | None:
        """The model one call of the agent passes to Claude Code."""
        argv = self.call(model, code)
        return argv[argv.index("--model") + 1] if "--model" in argv else None

    def call(self, model: str | None, code: int = 0, *more: str) -> list[str]:
        """What one call of the agent starts Claude Code with; the prompt is the last."""
        return self.calls(model, code, [{"ticket": "SDD-1", "by": "dana", "text": "@one Go"}], *more)[-1]

    def calls(self, model: str | None, code: int, waiting: list[dict[str, str]], *more: str) -> list[list[str]]:
        Dashboard.model, Dashboard.waiting, Dashboard.beats = model, waiting, []
        calls = self.top / "calls"
        env = {name: value for name, value in os.environ.items() if name != "SDD_HOME"}
        env |= {"HOME": str(self.top), "CALLS": str(calls), "CODE": str(code), "PATH": f"{self.top / 'bin'}{os.pathsep}{os.environ['PATH']}"}
        listen = [sys.executable, str(CLIENT), "listen", "--until-done", *more]
        done = subprocess.run(listen, cwd=self.top, env=env, capture_output=True, text=True, timeout=60)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertTrue(calls.exists(), done.stdout)
        return [json.loads(line) for line in calls.read_text(encoding="utf-8").splitlines()]

    def talks(self, *waiting: tuple[str, str]) -> list[list[object]]:
        """What the messages, each with its issue and the conversation the dashboard names, were answered by: the
        conversation, its session, whether that was resumed, when it began and ended."""
        os.environ["TAKES"] = "0.6"
        self.addCleanup(os.environ.pop, "TAKES", None)
        file = self.top / "calls.talks"
        file.unlink(missing_ok=True)
        self.calls("", 0, [{"ticket": ticket, "by": "dana", "text": "@one Go"} | ({"talk": talk} if talk else {}) for ticket, talk in waiting])
        return [json.loads(line) for line in file.read_text(encoding="utf-8").splitlines()]

    def test_each_spec_has_a_session_of_its_own_and_they_run_side_by_side(self) -> None:
        said = self.talks(("SDD-1", "SDD-1"), ("SDD-2", "SDD-2"), ("SDD-1", "SDD-1"))
        one, two = [a for a in said if a[0] == "SDD-1"], [a for a in said if a[0] == "SDD-2"]
        self.assertEqual((len(one), len(two)), (2, 1))
        self.assertLess(two[0][3], one[0][4])  # began before the other ended
        self.assertGreaterEqual(one[1][3], one[0][4])  # the same spec: one after the other
        self.assertEqual((one[0][1], one[0][2], one[1][2]), (one[1][1], False, True))
        self.assertNotEqual(one[0][1], two[0][1])
        states = {(beat.get("talk", ""), beat["state"]) for beat in Dashboard.beats if "state" in beat}
        self.assertEqual(states, {(talk, state) for talk in ("", "SDD-1", "SDD-2") for state in ("working", "waiting")})

    def test_another_issue_of_the_same_spec_goes_on_in_its_session(self) -> None:
        said = self.talks(("SDD-1", "")) + self.talks(("SDD-3", "SDD-1"))
        self.assertEqual([(a[0], a[1]) for a in said], [("SDD-1", said[0][1])] * 2)

    def test_what_was_stopped_with_the_agent_is_no_answer(self) -> None:
        os.environ["TAKES"] = "20"
        self.addCleanup(os.environ.pop, "TAKES", None)
        Dashboard.model, Dashboard.beats = "", []
        Dashboard.waiting = [{"ticket": "SDD-1", "by": "dana", "text": "@one Go"}]
        env = os.environ | {"HOME": str(self.top), "CALLS": str(self.top / "calls"), "CODE": "0", "PATH": f"{self.top / 'bin'}{os.pathsep}{os.environ['PATH']}"}
        listener = subprocess.Popen([sys.executable, str(CLIENT), "listen", "--no-live", "--every", "5"], cwd=self.top, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, text=True)
        for _ in range(100):
            if (self.top / "calls").exists():
                break
            time.sleep(0.1)
        listener.send_signal(signal.SIGINT)
        said = listener.communicate(timeout=15)[0]
        self.assertNotIn("->", said)
        self.assertNotIn("comment", {name for beat in Dashboard.beats for name in beat})
        self.assertEqual(Dashboard.beats[-1]["state"], "stopped")

    def test_the_orchestrator_has_one_session_for_the_project(self) -> None:
        file = self.folder / "agent.json"
        file.write_text(json.dumps(json.loads(file.read_text(encoding="utf-8")) | {"role": "orchestrator"}), encoding="utf-8")
        said = self.talks(("SDD-1", "SDD-1"), ("SDD-2", "SDD-2"))
        self.assertEqual([(a[0], a[1], a[2]) for a in said], [("", said[0][1], False), ("", said[0][1], True)])
        self.assertTrue((self.folder / "session").exists())

    def test_the_choice_is_passed_at_every_call(self) -> None:
        self.assertEqual([self.called(model) for model in ("opus", "opus", "sonnet")], ["opus", "opus", "sonnet"])

    def test_without_a_choice_claude_code_decides(self) -> None:
        self.assertEqual([self.called(""), self.called(""), self.called(None)], [None, None, None])

    def test_the_effort_is_passed_at_every_call_while_one_is_chosen(self) -> None:
        self.addCleanup(setattr, Dashboard, "effort", "")
        Dashboard.effort = "high"
        for _ in range(2):  # a new session, and a resumed one
            argv = self.call("")
            self.assertEqual(argv[argv.index("--effort") + 1], "high")
        (self.folder / "talks" / "SDD-1" / "session").unlink()
        for _ in range(2):
            argv = self.call("gpt-6-luna", 0, "--codex")
            self.assertEqual(argv[argv.index("model_reasoning_effort=high") - 1], "--config")
            self.assertNotIn("--effort", argv)
        Dashboard.effort = ""
        self.assertNotIn("effort", " ".join([*self.call("", 0, "--codex")[:-1], *self.call("")[:-1]]))

    def with_plugin(self, version: str) -> Path:
        root = self.top / "cache" / "sdd" / version
        (root / ".claude-plugin").mkdir(parents=True)
        (root / ".claude-plugin" / "plugin.json").write_text(json.dumps({"version": version}), encoding="utf-8")
        os.environ["PLUGINS"] = json.dumps([{"id": "sdd@x", "scope": "project", "projectPath": str(self.top), "installPath": str(root)}])
        self.addCleanup(os.environ.pop, "PLUGINS", "")
        return root

    def test_the_same_commands_are_allowed_in_bash_and_in_powershell_and_the_plugin_can_be_read(self) -> None:
        root = self.with_plugin("1.0")
        argv = self.call("")
        rules = [one for one in argv if one.startswith(("Bash(", "PowerShell(", "Read("))]
        client = f"python3 {self.top}/.sdd/sdd_agent.py --as sdd-one"
        self.assertEqual(rules, [f"{tool}({client} {name} *)" for tool in ("Bash", "PowerShell") for name in ("ticket", "agents", "committed")]
                         + [f"Read(/{self.folder}/images/**)", f"Read(/{root.parent}/**)"])  # fmt: skip

    def test_a_resumed_session_is_told_once_of_a_newer_plugin(self) -> None:
        said = "The plugin was updated to "
        self.with_plugin("1.0")
        self.assertNotIn(said, self.call("")[-1])
        self.assertNotIn(said, self.call("")[-1])
        root = self.with_plugin("1.1")
        self.assertIn(said, self.call("", code=1)[-1])  # it failed: said again
        self.assertIn(f"read `{root}/agents/validator.md`", self.call("")[-1])
        self.assertNotIn(said, self.call("")[-1])

    def test_a_choice_taken_back_does_not_stay_with_the_session(self) -> None:
        self.called("sonnet")
        self.assertEqual(self.called("", code=1), "default")
        self.assertEqual(self.called(""), "default")
        self.assertIsNone(self.called(""))

    def test_codex_names_its_session_and_goes_on_in_it(self) -> None:
        events = [{"type": "thread.started", "thread_id": "t-1"}, {"type": "item.completed", "item": {"type": "agent_message", "text": "-"}}]
        os.environ["EVENTS"] = "\n".join(json.dumps(event) for event in events)
        self.addCleanup(os.environ.pop, "EVENTS")
        first, second = self.call("", 0, "--codex"), self.call("", 0, "--codex")
        self.assertEqual((first[:2], second[:2]), (["exec", "--approve-for-me"], ["exec", "resume"]))
        self.assertIn("agents/validator.md` and follow it", first[-1])
        self.assertNotIn("t-1", first)
        self.assertEqual(second[-3:-1], ["t-1", "-"])

    def test_codex_may_write_the_sign_in_and_the_worktrees(self) -> None:
        logins = self.top / ".sdd" / "logins"
        logins.mkdir(parents=True, exist_ok=True)
        os.environ["SDD_LOGINS"] = str(logins)
        self.addCleanup(os.environ.pop, "SDD_LOGINS")
        api = json.loads((self.folder / "agent.json").read_text(encoding="utf-8"))["api"]
        kept = {"api": api, "access_token": "a", "expires_at": 9e12}
        (logins / (hashlib.sha256(api.encode()).hexdigest()[:16] + ".json")).write_text(json.dumps(kept), encoding="utf-8")
        said = " ".join(self.call("", 0, "--codex"))
        self.assertIn(f"writable_roots=['{logins}', '{self.top}.worktrees']", said)
        self.assertNotIn("writable_roots", " ".join(self.call("")))

    def test_only_a_new_session_of_the_orchestrator_is_told_to_load_its_skill(self) -> None:
        file = self.folder / "agent.json"
        said = "load the skill of the plugin `sdd` that makes a session the orchestrator"
        self.assertNotIn(said, self.call("")[-1])
        (self.folder / "talks" / "SDD-1" / "session").unlink()
        file.write_text(json.dumps(json.loads(file.read_text(encoding="utf-8")) | {"role": "orchestrator"}), encoding="utf-8")
        first, second = self.call("")[-1], self.call("")[-1]
        self.assertTrue(first.startswith("You are the agent"))
        self.assertIn(said, first)
        self.assertNotIn(said, second)


if __name__ == "__main__":
    unittest.main()
