"""`sdd_agent.py listen`: the model chosen on the dashboard. `python -m unittest discover tests`"""

import http.server
import json
import os
import stat
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path

CLIENT = Path(__file__).resolve().parent.parent / "plugin" / "scripts" / "sdd_agent.py"
# Stands in for `claude`: keeps its arguments, and answers, or fails as asked.
CLAUDE = f"""#!{sys.executable}
import json, os, sys
with open(os.environ["CALLS"], "a", encoding="utf-8") as file:
    file.write(json.dumps(sys.argv[1:]) + "\\n")
sys.stdin.read()
print("-")
sys.exit(int(os.environ["CODE"]))
"""


class Dashboard(http.server.BaseHTTPRequestHandler):
    waiting: list[dict[str, str]] = []
    model: str | None = ""  # None: a dashboard that knows no models

    def do_POST(self) -> None:  # noqa: N802
        self.rfile.read(int(self.headers["content-length"]))
        cls = type(self)
        result = {"messages": cls.waiting, "answers": []} | ({} if cls.model is None else {"model": cls.model})
        cls.waiting = []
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

    def called(self, model: str | None, code: int = 0) -> str | None:
        """The model one call of the agent passes to Claude Code."""
        Dashboard.model, Dashboard.waiting = model, [{"ticket": "SDD-1", "by": "dana", "text": "@one Go"}]
        calls = self.top / "calls"
        env = {name: value for name, value in os.environ.items() if name != "SDD_HOME"}
        env |= {"HOME": str(self.top), "CALLS": str(calls), "CODE": str(code), "PATH": f"{self.top / 'bin'}{os.pathsep}{os.environ['PATH']}"}
        listen = [sys.executable, str(CLIENT), "listen", "--until-done"]
        done = subprocess.run(listen, cwd=self.top, env=env, capture_output=True, text=True, timeout=60)
        self.assertEqual(done.returncode, 0, done.stderr)
        argv = json.loads(calls.read_text(encoding="utf-8").splitlines()[-1])
        return argv[argv.index("--model") + 1] if "--model" in argv else None

    def test_the_choice_is_passed_at_every_call(self) -> None:
        self.assertEqual([self.called(model) for model in ("opus", "opus", "sonnet")], ["opus", "opus", "sonnet"])

    def test_without_a_choice_claude_code_decides(self) -> None:
        self.assertEqual([self.called(""), self.called(""), self.called(None)], [None, None, None])

    def test_a_choice_taken_back_does_not_stay_with_the_session(self) -> None:
        self.called("sonnet")
        self.assertEqual(self.called("", code=1), "default")
        self.assertEqual(self.called(""), "default")
        self.assertIsNone(self.called(""))


if __name__ == "__main__":
    unittest.main()
