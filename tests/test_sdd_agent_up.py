"""`sdd_agent.py setup`, `up`, and `open`: all of a person's agents, in one window. `python -m unittest discover tests`"""

import http.server
import importlib.util
import json
import os
import signal
import stat
import subprocess
import sys
import tempfile
import threading
import time
import types
import unittest
from pathlib import Path
from unittest import mock

CLIENT = Path(__file__).resolve().parent.parent / "plugin" / "scripts" / "sdd_agent.py"


class Dashboard(http.server.BaseHTTPRequestHandler):
    agents: list[dict[str, object]] = []
    beats: list[tuple[str, str]] = []

    def reply(self, result: object) -> None:
        data = json.dumps(result).encode()
        self.send_response(200)
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:  # noqa: N802
        self.reply({"agents": type(self).agents if self.path == "/agent/mine?project=SDD" else []})

    def do_POST(self) -> None:  # noqa: N802
        sent = json.loads(self.rfile.read(int(self.headers["content-length"])))
        me = self.headers["x-sdd-agent"]
        type(self).beats.append((me, sent["state"]))
        self.reply({"messages": [], "answers": [], "id": me, "name": me, "role": "validator", "project": "SDD"})

    def log_message(self, *shown: object) -> None:
        pass


def agent(name: str, engine: str = "claude", running: bool = False) -> dict[str, object]:
    return {"id": name, "name": name, "engine": engine, "running": running}


@unittest.skipIf(os.name == "nt", "stops the window with a signal")
class Up(unittest.TestCase):
    def setUp(self) -> None:
        Dashboard.agents, Dashboard.beats = [], []
        server = http.server.ThreadingHTTPServer(("localhost", 0), Dashboard)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        self.api = f"http://localhost:{server.server_port}"
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.top = Path(folder.name).resolve()
        self.project = self.top / "project"
        self.project.mkdir()
        (self.top / "bin").mkdir()
        for name in ("claude", "codex"):
            program = self.top / "bin" / name
            program.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
            program.chmod(program.stat().st_mode | stat.S_IXUSR)
        self.env = {name: value for name, value in os.environ.items() if name not in ("SDD_HOME", "SDD_AGENT")}
        self.env |= {"HOME": str(self.top), "PATH": f"{self.top / 'bin'}{os.pathsep}{os.environ['PATH']}"}

    def begin(self, *argv: str, cwd: Path | None = None) -> subprocess.Popen[str]:
        out = (self.top / "out").open("w", encoding="utf-8")
        self.addCleanup(out.close)
        window = subprocess.Popen([sys.executable, *argv], cwd=cwd or self.project, env=self.env, stdin=subprocess.DEVNULL, stdout=out, stderr=out, start_new_session=True)

        def close() -> None:
            if window.poll() is None:
                os.killpg(window.pid, signal.SIGKILL)
                window.wait()

        self.addCleanup(close)
        return window

    def asked(self, command: str) -> list[str]:
        return [str(CLIENT), command, "--api", self.api, "--site", "https://sdd.example.com", "--project", "SDD"]

    def until(self, seen: object, seconds: float = 20) -> None:
        end = time.monotonic() + seconds
        while not seen():  # type: ignore[operator]
            self.assertLess(time.monotonic(), end, (self.top / "out").read_text(encoding="utf-8"))
            time.sleep(0.1)

    def out(self) -> str:
        return (self.top / "out").read_text(encoding="utf-8")

    def stop(self, window: subprocess.Popen[str]) -> None:
        os.killpg(window.pid, signal.SIGINT)
        self.assertEqual(window.wait(20), 0, self.out())

    def test_every_agent_that_does_not_run_yet_is_started_and_stopped_together(self) -> None:
        Dashboard.agents = [agent("one"), agent("two", "codex"), agent("busy", running=True)]
        window = self.begin(*self.asked("up"))
        self.until(lambda: {("one", "waiting"), ("two", "waiting")} <= set(Dashboard.beats))
        self.assertIn("[busy] Runs already", self.out())
        self.assertNotIn("busy", {name for name, _ in Dashboard.beats})
        again = subprocess.run([sys.executable, *self.asked("up")], cwd=self.project, env=self.env, capture_output=True, text=True, timeout=30)
        self.assertEqual(again.returncode, 1)
        self.assertIn("started already", again.stderr)
        Dashboard.beats = []
        self.stop(window)
        self.assertEqual(sorted(Dashboard.beats), [("one", "stopped"), ("two", "stopped")])

    def test_an_agent_that_ends_is_started_again(self) -> None:
        Dashboard.agents = [agent("one")]
        window = self.begin(*self.asked("up"))
        self.until(lambda: ("one", "waiting") in Dashboard.beats)
        listener = subprocess.run(["pgrep", "-g", str(window.pid), "-f", "listen"], capture_output=True, text=True).stdout.split()
        Dashboard.beats = []
        os.kill(int(listener[0]), signal.SIGKILL)
        self.until(lambda: ("one", "waiting") in Dashboard.beats)
        self.assertIn("[one] Trying again in 5 seconds.", self.out())
        self.stop(window)

    def test_a_link_starts_only_a_project_that_was_set_up(self) -> None:
        Dashboard.agents = [agent("one")]
        window = self.begin(*self.asked("setup"))
        self.until(lambda: ("one", "waiting") in Dashboard.beats)
        self.stop(window)
        script = str(self.top / ".sdd" / "sdd_agent.py")
        for link in ("sdd://start/sdd.example.com/OTHER", "sdd://start/evil.example.com/SDD", "sdd://start/sdd.example.com/SDD/x --api y", "--help"):
            done = subprocess.run([sys.executable, script, "open", link], cwd=self.top, env=self.env, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=30)
            self.assertNotIn("Starting the agents", done.stdout)
        Dashboard.beats = []
        window = self.begin(script, "open", "sdd://start/sdd.example.com/SDD", cwd=self.top)
        self.until(lambda: ("one", "waiting") in Dashboard.beats)
        self.stop(window)
        self.assertTrue((self.project / ".sdd" / "agents" / "one").is_dir())

    def test_the_home_folder_is_no_project(self) -> None:
        done = subprocess.run([sys.executable, *self.asked("setup")], cwd=self.top, env=self.env, capture_output=True, text=True, timeout=30)
        self.assertIn("home folder", done.stderr)
        self.assertFalse((self.top / ".sdd").exists())


class Registered(unittest.TestCase):
    def test_windows_opens_the_link_as_one_argument(self) -> None:
        spec = importlib.util.spec_from_file_location("sdd_agent", CLIENT)
        client = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(client)
        winreg = mock.MagicMock(spec=types.ModuleType("winreg"), CreateKey=mock.MagicMock(), SetValueEx=mock.Mock(), HKEY_CURRENT_USER="user", REG_SZ=1)
        with mock.patch.dict(sys.modules, {"winreg": winreg}):
            client.register(Path("/home/a b/.sdd/sdd_agent.py"))
        self.assertEqual({call.args for call in winreg.CreateKey.call_args_list}, {("user", r"Software\Classes\sdd"), ("user", r"Software\Classes\sdd\shell\open\command")})
        self.assertEqual(winreg.SetValueEx.call_args.args[-1], f'"{sys.executable}" "/home/a b/.sdd/sdd_agent.py" open "%1"')


if __name__ == "__main__":
    unittest.main()
