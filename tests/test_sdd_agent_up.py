"""`sdd_agent.py setup`, `up`, and `open`: all of a person's agents, in one window. `python -m unittest discover tests`"""

import http.server
import importlib.util
import json
import os
import shutil
import signal
import socket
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
    repos: list[str] = []

    def reply(self, result: object) -> None:
        data = json.dumps(result).encode()
        self.send_response(200)
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:  # noqa: N802
        self.reply({"agents": type(self).agents if self.path == "/agent/mine?project=SDD" else [], "repos": type(self).repos})

    def do_POST(self) -> None:  # noqa: N802
        sent = json.loads(self.rfile.read(int(self.headers["content-length"])))
        me = self.headers["x-sdd-agent"]
        type(self).beats.append((me, sent["state"]))
        self.reply({"messages": [], "answers": [], "id": me, "name": me, "role": "validator", "project": "SDD"})

    def log_message(self, *shown: object) -> None:
        pass


def agent(name: str, engine: str = "claude", running: bool = False, location: str = "") -> dict[str, object]:
    return {"id": name, "name": name, "engine": engine, "running": running, "location": location}


@unittest.skipIf(os.name == "nt", "stops the window with a signal")
class Up(unittest.TestCase):
    def setUp(self) -> None:
        Dashboard.agents, Dashboard.beats, Dashboard.repos = [], [], []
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
        subprocess.run(["git", "init", "-q", str(self.project)], check=True)
        (self.top / "bin").mkdir()
        for name in ("claude", "codex"):
            program = self.top / "bin" / name
            program.write_text(f'#!/bin/sh\necho {name} "$@" >> "{self.top}/called"\n[ "$FAILS" = "$2" ] && {{ echo no network; exit 3; }}\n[ "$2" = list ] && cat "{self.top}/list-{name}"\n[ "$2" = status ] && [ -e "{self.top}/out-{name}" ] && exit 1\n[ "$2" = login ] && {{ sleep 1; rm "{self.top}/out-{name}"; }}\nexit 0\n', encoding="utf-8")
            (self.top / f"list-{name}").write_text("[]", encoding="utf-8")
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

    def asked(self, command: str, *more: str) -> list[str]:
        return [str(CLIENT), command, "--api", self.api, "--site", "https://sdd.example.com", "--project", "SDD", *more]

    def set_up(self, *more: str) -> list[str]:
        """The setup, from a clone of the plugin's repository where the command from the dashboard puts it."""
        self.source, fetched = self.top / "some" / "plugin", self.top / ".sdd" / "plugin"
        if not fetched.exists():
            for folder in (".claude-plugin", "plugin/.claude-plugin", "plugin/agents", "plugin/scripts"):
                shutil.copytree(CLIENT.parents[2] / folder, self.source / folder)
            subprocess.run(["git", "init", "-q", str(self.source)], check=True)
            self.publish()
            subprocess.run(["git", "clone", "-q", str(self.source), str(fetched)], check=True)
        return [str(fetched / "plugin" / "scripts" / "sdd_agent.py"), *self.asked("setup", "--source", str(self.source), *more)[1:]]

    def publish(self) -> None:
        subprocess.run(["git", "-C", str(self.source), "add", "-A"], check=True)
        subprocess.run(["git", "-C", str(self.source), "-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-qm", "new"], check=True)

    def called(self) -> list[str]:
        file = self.top / "called"
        return [line for line in file.read_text(encoding="utf-8").splitlines() if " plugin " in line and " list " not in line] if file.exists() else []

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
        window = self.begin(*self.set_up())
        self.until(lambda: ("one", "waiting") in Dashboard.beats)
        self.stop(window)
        script = str(self.top / ".sdd" / "plugin" / "plugin" / "scripts" / "sdd_agent.py")
        for link in ("sdd://start/sdd.example.com/OTHER", "sdd://start/evil.example.com/SDD", "sdd://start/sdd.example.com/SDD/x --api y", "--help"):
            done = subprocess.run([sys.executable, script, "open", link], cwd=self.top, env=self.env, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=30)
            self.assertNotIn("Starting the agents", done.stdout)
        Dashboard.beats = []
        window = self.begin(script, "open", "sdd://start/sdd.example.com/SDD", cwd=self.top)
        self.until(lambda: ("one", "waiting") in Dashboard.beats)
        self.stop(window)
        self.assertTrue((self.project / ".sdd" / "agents" / "one").is_dir())

    def started_from_home(self) -> str:
        """The folder the setup chooses when it is run in the home folder."""
        Dashboard.agents, Dashboard.beats = [agent("one")], []
        window = self.begin(*self.set_up(), cwd=self.top)
        self.until(lambda: ("one", "waiting") in Dashboard.beats)
        self.stop(window)
        self.assertFalse((self.top / ".sdd" / "agents").exists())
        return next(line for line in self.out().splitlines() if line.startswith("Folder: ")).removeprefix("Folder: ")

    def test_the_folder_is_found_from_the_home_folder(self) -> None:
        Dashboard.repos = ["Some/App"]
        clone = self.top / "work" / "app copy"
        subprocess.run(["git", "init", "-q", str(clone)], check=True)
        subprocess.run(["git", "-C", str(clone), "remote", "add", "origin", "git@github.com:some/app.git"], check=True)
        self.assertEqual(self.started_from_home(), str(clone))
        joined = self.top / "prog" / "test"
        shutil.move(clone / ".sdd", self.top / "kept")
        joined.mkdir(parents=True)
        shutil.move(self.top / "kept", joined / ".sdd")
        (self.top / ".sdd" / "projects.json").unlink()
        self.assertEqual(self.started_from_home(), str(joined))  # where the agent was, before any clone
        joined.rename(self.top / "moved")
        shutil.move(self.top / "moved" / ".sdd", self.top / "gone")
        self.assertEqual(self.started_from_home(), str(clone))  # the folder of the last start is gone

    def test_a_machine_with_nothing_of_the_project_gets_a_folder(self) -> None:
        self.assertEqual(self.started_from_home(), str(self.top / "sdd" / "SDD"))
        self.assertTrue(all("--scope project" in line or "marketplace update" in line for line in self.called()))
        self.assertEqual(self.started_from_home(), str(self.top / "sdd" / "SDD"))

    def test_the_plugin_goes_into_the_project_and_never_into_codex(self) -> None:
        Dashboard.agents = [agent("one"), agent("two", "codex")]
        window = self.begin(*self.set_up())
        self.until(lambda: {("one", "waiting"), ("two", "waiting")} <= set(Dashboard.beats))
        self.stop(window)
        self.assertEqual(self.called(), [
            f"claude plugin marketplace add {self.source} --scope project", "claude plugin marketplace update ai-sdd-plugin",
            "claude plugin install sdd@ai-sdd-plugin --scope project", "claude plugin update sdd@ai-sdd-plugin --scope project",
        ])  # fmt: skip

    def test_what_an_earlier_command_installed_in_the_home_folder_is_taken_back(self) -> None:
        Dashboard.agents = [agent("one", "codex")]
        plugin = {"id": "sdd@ai-sdd-plugin", "installPath": "/nowhere"}
        for home_too in ({"scope": "project", "projectPath": str(self.top)}, {"scope": "user"}):
            (self.top / "called").unlink(missing_ok=True)
            (self.top / "list-claude").write_text(json.dumps([plugin | home_too, plugin | {"scope": "project", "projectPath": str(self.project)}]), encoding="utf-8")
            Dashboard.beats = []
            window = self.begin(*self.set_up())
            self.until(lambda: ("one", "waiting") in Dashboard.beats)
            self.stop(window)
            taken = [line for line in self.called() if "uninstall" in line]
            self.assertEqual(taken, ["claude plugin uninstall sdd@ai-sdd-plugin --scope project"] if "projectPath" in home_too else [])

    def test_without_an_agent_of_claude_code_nothing_is_installed(self) -> None:
        Dashboard.agents = [agent("one", location="elsewhere"), agent("two", "codex")]
        window = self.begin(*self.set_up())
        self.until(lambda: ("two", "waiting") in Dashboard.beats)
        self.stop(window)
        self.assertEqual(self.called(), [])

    def test_the_button_finds_what_the_terminal_of_the_setup_found(self) -> None:
        Dashboard.agents = [agent("one"), agent("two", "codex")]
        (self.top / "session").symlink_to(self.top / "bin")  # what fnm makes for one terminal
        bare = os.pathsep.join(folder for folder in os.environ["PATH"].split(os.pathsep) if not (Path(folder) / "claude").exists() and not (Path(folder) / "codex").exists())
        self.env["PATH"] = f"{self.top / 'session'}{os.pathsep}{bare}"
        window = self.begin(*self.set_up())
        self.until(lambda: {("one", "waiting"), ("two", "waiting")} <= set(Dashboard.beats))
        self.stop(window)
        (self.top / "session").unlink()
        self.env["PATH"], Dashboard.beats = bare, []
        script = str(self.top / ".sdd" / "plugin" / "plugin" / "scripts" / "sdd_agent.py")
        window = self.begin(script, "open", "sdd://start/sdd.example.com/SDD", cwd=self.top)
        self.until(lambda: {("one", "waiting"), ("two", "waiting")} <= set(Dashboard.beats))
        self.stop(window)

    def older(self) -> str:
        """The client in another version."""
        script = self.top / "older" / "sdd_agent.py"
        script.parent.mkdir()
        script.write_text(CLIENT.read_text(encoding="utf-8") + "\n# older\n", encoding="utf-8")
        return str(script)

    def test_the_button_starts_the_newest_version(self) -> None:
        Dashboard.agents = [agent("one")]
        window = self.begin(*self.set_up())
        self.until(lambda: ("one", "waiting") in Dashboard.beats)
        self.stop(window)
        kept_path = (self.top / ".sdd" / "path.json").read_text(encoding="utf-8")
        script = self.source / "plugin" / "scripts" / "sdd_agent.py"
        script.write_text(script.read_text(encoding="utf-8").replace("Leave it open; Ctrl+C stops them all.", "This is the newest."), encoding="utf-8")
        self.publish()
        for reachable in (True, False):
            if not reachable:
                self.source.rename(self.top / "moved")
            Dashboard.beats = []
            self.env["PATH"] += os.pathsep + str(self.top)
            window = self.begin(str(self.top / ".sdd" / "plugin" / "plugin" / "scripts" / "sdd_agent.py"), "open", "sdd://start/sdd.example.com/SDD", cwd=self.top)
            self.until(lambda: ("one", "waiting") in Dashboard.beats)
            self.stop(window)
            self.assertIn("This is the newest.", self.out())
            self.assertEqual("could not be updated" in self.out(), not reachable)
        self.assertEqual((self.top / ".sdd" / "path.json").read_text(encoding="utf-8"), kept_path)

    def test_a_window_of_an_older_version_makes_room(self) -> None:
        Dashboard.agents = [agent("one")]
        old = self.begin(self.older(), *self.asked("up")[1:])
        self.until(lambda: ("one", "waiting") in Dashboard.beats)
        Dashboard.beats = []
        window = self.begin(*self.asked("up"))
        self.until(lambda: ("one", "waiting") in Dashboard.beats, 40)
        self.assertIsNotNone(old.poll())
        self.assertIn("older version", self.out())
        self.stop(window)

    def test_an_older_listener_that_was_left_behind_is_replaced(self) -> None:
        here = agent("one", running=True, location=socket.gethostname())
        Dashboard.agents = [agent("one")]
        script = self.older()
        subprocess.run([sys.executable, script, "join", "--api", self.api, "--agent", "one"], cwd=self.project, env=self.env, check=True, capture_output=True)
        left = self.begin(script, "--as", "one", "listen")
        self.until(lambda: ("one", "waiting") in Dashboard.beats)
        Dashboard.agents, Dashboard.beats = [here], []
        window = self.begin(*self.asked("up"))
        self.until(lambda: "[one] Ready." in self.out(), 40)
        left.wait(5)
        self.stop(window)
        # One of this version in another window stays.
        alone = self.begin(*self.asked("up")[:1], "--as", "one", "listen")
        time.sleep(2)
        window = self.begin(*self.asked("up"))
        self.until(lambda: "[one] Runs already." in self.out())
        self.assertIsNone(alone.poll())
        self.stop(window)

    def test_the_agents_end_with_their_window(self) -> None:
        Dashboard.agents = [agent("one")]
        window = self.begin(*self.asked("up"))
        self.until(lambda: ("one", "waiting") in Dashboard.beats)
        os.kill(window.pid, signal.SIGKILL)
        self.until(lambda: Dashboard.beats[-1] == ("one", "stopped"), 40)

    def test_a_program_that_is_not_signed_in_is_signed_in_once_and_the_others_do_not_wait(self) -> None:
        Dashboard.agents = [agent("one"), agent("also"), agent("two", "codex")]
        (self.top / "out-claude").touch()
        window = self.begin(*self.asked("up"))
        self.until(lambda: {("one", "waiting"), ("also", "waiting"), ("two", "waiting")} <= set(Dashboard.beats))
        self.stop(window)
        self.assertEqual((self.top / "called").read_text(encoding="utf-8").splitlines().count("claude auth login"), 1)
        self.assertLess(self.out().index("[two] Ready."), self.out().index("Claude Code is signed in."))
        self.assertLess(self.out().index("Claude Code is signed in."), self.out().index("[one] Ready."))

    def test_a_missing_program_is_told_once_and_the_other_agents_start(self) -> None:
        Dashboard.agents = [agent("one"), agent("two", "codex")]
        (self.top / "bin" / "claude").unlink()
        self.env["PATH"] = os.pathsep.join([str(self.top / "bin"), *(folder for folder in os.environ["PATH"].split(os.pathsep) if not (Path(folder) / "claude").exists())])
        window = self.begin(*self.asked("up"))
        self.until(lambda: ("two", "waiting") in Dashboard.beats)
        time.sleep(7)
        self.stop(window)
        self.assertEqual(self.out().count("`claude` command was not found"), 1)
        self.assertNotIn("Trying again", self.out())

    def test_a_failed_install_stops_with_its_reason_in_the_log(self) -> None:
        Dashboard.agents, self.env["FAILS"] = [agent("one")], "install"
        done = subprocess.run([sys.executable, *self.set_up()], cwd=self.project, env=self.env, capture_output=True, text=True, timeout=30)
        self.assertEqual((done.returncode, Dashboard.beats), (1, []))
        kept = (self.top / ".sdd" / "start.log").read_text(encoding="utf-8")
        self.assertIn("no network", kept)
        self.assertIn("Failed (exit code 3): claude plugin install", kept)

    def test_an_agent_that_ran_somewhere_else_is_left_alone(self) -> None:
        Dashboard.agents = [agent("web", location="elsewhere"), agent("one", location=socket.gethostname())]
        window = self.begin(*self.asked("up"))
        self.until(lambda: ("one", "waiting") in Dashboard.beats)
        self.stop(window)
        self.assertIn("[web] Not started: it runs on elsewhere.", self.out())
        self.assertNotIn("web", {name for name, _ in Dashboard.beats})

    def test_one_agent_alone_is_started_wherever_it_ran(self) -> None:
        Dashboard.agents = [agent("web", "codex", location="elsewhere"), agent("one")]
        window = self.begin(*self.set_up("--agent", "web"))
        self.until(lambda: ("web", "waiting") in Dashboard.beats)
        self.stop(window)
        self.assertEqual({name for name, _ in Dashboard.beats}, {"web"})
        self.assertEqual(self.called(), [])

    def test_a_plugin_that_codex_has_everywhere_is_told_and_kept(self) -> None:
        (self.top / ".codex").mkdir()
        config = self.top / ".codex" / "config.toml"
        config.write_text('[plugins."sdd@ai-sdd-plugin"]\nenabled = true\n', encoding="utf-8")
        Dashboard.agents = [agent("two", "codex")]
        self.env = {k: v for k, v in self.env.items() if k not in ("CODEX_HOME", "CLAUDE_CONFIG_DIR")}
        window = self.begin(*self.set_up())
        self.until(lambda: ("two", "waiting") in Dashboard.beats)
        self.stop(window)
        self.assertIn("codex plugin remove sdd@ai-sdd-plugin", self.out())
        self.assertIn("enabled = true", config.read_text(encoding="utf-8"))


def loaded() -> types.ModuleType:
    spec = importlib.util.spec_from_file_location("sdd_agent", CLIENT)
    client = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(client)
    return client


@unittest.skipIf(os.name == "nt", "the stand-in for the program is a shell script")
class SignedOut(unittest.TestCase):
    def comment(self, signs_in: bool, **options: object) -> tuple[list[str], int]:
        """What is posted for a call that finds Claude Code signed out, and how often its sign-in was begun."""
        client, posted = loaded(), []
        with tempfile.TemporaryDirectory() as top:
            folder = Path(top)
            (folder / "claude").write_text(f'#!/bin/sh\n[ "$1" = auth ] && exec test -e "{top}/in"\ncat >/dev/null\ncase "$*" in *--resume*) echo resumed; exit 1;; esac\n[ -e "{top}/in" ] && echo Hello || {{ echo "Not logged in · Please run /login"; exit 1; }}\n', encoding="utf-8")
            (folder / "claude").chmod(0o755)

            def sign_in(program: str, say: object, ended: bool = False) -> bool:
                if signs_in:
                    (folder / "in").touch()
                return signs_in

            args = types.SimpleNamespace(**({"codex": False, "limit": 20, "permission_mode": "acceptEdits", "every": 30, "timeout": 30, "until_done": False} | options))
            begun = mock.Mock(side_effect=sign_in)
            with mock.patch.dict(os.environ, {"PATH": f"{top}{os.pathsep}{os.environ['PATH']}"}), mock.patch.multiple(
                client, program_sign_in=begun, me=lambda: {"folder": folder, "id": "one", "name": "one", "role": "validator", "project": "SDD"},
                told=lambda **state: {}, call=lambda method, path, body: posted.append(body["comment"]), client_of=lambda agent: "sdd"), mock.patch("builtins.print"):  # fmt: skip
                client.answer(args, {"ticket": "SDD-1", "by": "dana", "text": "Hi"})
        return posted, begun.call_count

    def test_the_call_is_answered_after_the_sign_in(self) -> None:
        self.assertEqual(self.comment(True), (["Hello"], 1))

    def test_what_the_program_says_is_not_posted(self) -> None:
        for options, begun in (({}, 1), ({"until_done": True}, 0)):
            posted, count = self.comment(False, **options)
            self.assertEqual((len(posted), count), (1, begun))
            self.assertIn("Could not answer: Claude Code is not signed in on ", posted[0])

    def test_a_sign_in_error_is_told_from_an_answer_about_one(self) -> None:
        said = loaded().SAID_SIGNED_OUT.fullmatch
        for error in ("Not logged in · Please run /login", "OAuth token has expired · Please run /login\n", "Invalid API key · Fix external API key"):
            self.assertTrue(said(error), error)
        for text in ("Hello", "The page shows: Not logged in", "Not logged in users see the form.\n\nI changed two files."):
            self.assertFalse(said(text), text)


class OwnFolder(unittest.TestCase):
    """On Windows what was in the home folder moves to the application data. Windows itself is stood in for."""

    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.top = Path(folder.name).resolve()
        self.old, self.new = self.top / ".sdd", self.top / "Local" / "ai-sdd-dashboard"
        self.client = loaded()
        self.link = f'"C:\\Py\\python.exe" "{self.old}/plugin/plugin/scripts/sdd_agent.py" open "%1"'
        winreg = mock.MagicMock(QueryValueEx=lambda key, name: (self.link, 1), SetValueEx=lambda key, name, _, kind, value: setattr(self, "link", value))
        windows = mock.MagicMock(wraps=os, environ={"LOCALAPPDATA": str(self.top / "Local")}, path=os.path)
        windows.name = "nt"
        for patch in (mock.patch.dict(sys.modules, {"winreg": winreg}), mock.patch.object(self.client, "os", windows), mock.patch.object(self.client.Path, "home", return_value=self.top)):
            patch.start()
            self.addCleanup(patch.stop)
        (self.old / "logins").mkdir(parents=True)
        (self.old / "plugin" / "plugin" / "scripts").mkdir(parents=True)
        (self.old / "plugin" / ".git").mkdir()
        self.kept = {"projects.json": json.dumps({"one": {"folder": str(self.top / "project")}}), "path.json": "[]", "start.log": "l", "logins/a.json": "secret", "plugin/plugin/scripts/sdd_agent.py": "x", "plugin/.git/object": "o"}
        for name, text in self.kept.items():
            (self.old / name).write_text(text, encoding="utf-8")
        (self.old / "plugin" / ".git" / "object").chmod(0o444)
        self.copy = self.top / "project" / ".sdd" / "sdd_agent.py"
        self.copy.parent.mkdir(parents=True)
        self.copy.write_text("an earlier version", encoding="utf-8")

    def test_everything_comes_along_and_the_home_folder_is_clean(self) -> None:
        with mock.patch.object(self.client, "scripts_running", return_value=[]):
            self.client.bring_over()
            self.assertTrue((self.old / "logins" / "a.json").exists())  # an agent may still run on it
            self.client.clear_former()
        self.assertEqual({name: (self.new / name).read_text(encoding="utf-8") for name in self.kept}, self.kept)
        self.assertFalse(self.old.exists())
        self.assertEqual(self.copy.read_bytes(), CLIENT.read_bytes())  # it looks for the sign-in in the new place
        self.assertIn(f'"{self.new}/plugin/plugin/scripts/sdd_agent.py" open "%1"', self.link)

    def test_it_stays_while_an_agent_runs_on_it_and_what_is_newer_is_kept(self) -> None:
        (self.new / "logins").mkdir(parents=True)
        (self.new / "logins" / "a.json").write_text("newer", encoding="utf-8")
        with mock.patch.object(self.client, "scripts_running", return_value=[(1, '"C:\\python.exe" "C:\\p\\.sdd\\sdd_agent.py" --as one listen')]):
            self.client.bring_over()
            self.client.clear_former()
        self.assertTrue((self.old / "logins" / "a.json").exists())
        self.assertEqual((self.new / "logins" / "a.json").read_text(encoding="utf-8"), "newer")

    def test_the_copy_in_the_home_folder_hands_over_to_the_new_one(self) -> None:
        self.client.bring_over()
        scripts = Path("plugin", "plugin", "scripts", "sdd_agent.py")
        with (mock.patch.object(self.client, "__file__", str(self.old / scripts)), mock.patch.object(sys, "argv", ["x", "setup", "--from-link"]),
              mock.patch.object(subprocess, "Popen") as started, mock.patch.object(signal, "signal"), self.assertRaises(SystemExit) as ended):  # fmt: skip
            started.return_value.wait.return_value = 3
            self.client.go_on_in_own_folder()
        self.assertEqual((started.call_args.args[0], ended.exception.code), ([sys.executable, str(self.new / scripts), "setup", "--from-link"], 3))
        self.client.go_on_in_own_folder()  # any other copy goes on by itself

    def test_files_of_somebody_else_stay(self) -> None:
        (self.old / "mine.txt").touch()
        with mock.patch.object(self.client, "scripts_running", return_value=[]):
            self.client.bring_over()
            self.client.clear_former()
        self.assertEqual([file.name for file in self.old.iterdir()], ["mine.txt"])

    def test_a_python_from_the_store_keeps_the_home_folder(self) -> None:
        with mock.patch.object(self.client.sys, "base_prefix", "C:\\Program Files\\WindowsApps\\PythonSoftwareFoundation.Python.3.13"):
            self.assertEqual(self.client.own_folder(), self.old)
            self.assertIsNone(self.client.former_folder())


class Paths(unittest.TestCase):
    def test_windows_is_asked_where_programs_are_now(self) -> None:
        client = loaded()
        with tempfile.TemporaryDirectory() as top:
            for name in ("machine", "user", "old", "Roaming/npm"):
                (Path(top) / name).mkdir(parents=True)
            asked = {"machine": f"{top}/machine{os.pathsep}{top}/old", "user": f"$TOP/user{os.pathsep}{top}/gone"}
            opened = lambda root, key: mock.MagicMock(__enter__=lambda _: root)  # noqa: E731
            winreg = mock.MagicMock(HKEY_LOCAL_MACHINE="machine", HKEY_CURRENT_USER="user", OpenKey=opened, QueryValueEx=lambda root, name: (asked[root], 2))
            windows = mock.MagicMock(wraps=os, environ=os.environ, path=os.path, pathsep=os.pathsep)
            windows.name = "nt"
            settings = {"PATH": f"{top}/old", "TOP": top, "HOME": top, "APPDATA": f"{top}/Roaming"}
            with mock.patch.dict(sys.modules, {"winreg": winreg}), mock.patch.dict(os.environ, settings, clear=True):
                with mock.patch.object(client, "os", windows), mock.patch.object(client.Path, "home", return_value=Path(top)):
                    client.widen_path()
                found = os.environ["PATH"].split(os.pathsep)
        self.assertEqual(found, [f"{top}/{name}" for name in ("old", "machine", "user", "Roaming/npm")])


if __name__ == "__main__":
    unittest.main()
