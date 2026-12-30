"""`sdd_agent.py`: the pictures of comments. `python -m unittest discover tests`"""

import http.server
import json
import os
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path

CLIENT = Path(__file__).resolve().parent.parent / "plugin" / "scripts" / "sdd_agent.py"
HERE, GONE = "a" * 24 + ".png", "b" * 24 + ".jpg"
TEXT = f"@orchestrator See\n\n![画像](image:{HERE})\n\n![画像](image:{GONE})"


class Dashboard(http.server.BaseHTTPRequestHandler):
    fetched: list[dict[str, str]] = []

    def answer(self, status: int, data: bytes) -> None:
        self.send_response(status)
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self) -> None:  # noqa: N802
        self.rfile.read(int(self.headers["content-length"]))
        message = {"ticket": "SDD-1", "by": "dana", "text": TEXT}
        self.answer(200, json.dumps({"messages": [message], "answers": []}).encode())

    def do_GET(self) -> None:  # noqa: N802
        if self.path == f"/agent/tickets/SDD-1/images/{HERE}":
            self.answer(200, json.dumps({"url": f"http://localhost:{self.server.server_port}/file"}).encode())
        elif self.path == "/file":
            self.fetched.append(dict(self.headers))
            self.answer(200, b"picture")
        elif self.path == "/agent/tickets/SDD-1":
            comment = {"n": 1, "by": "dana", "author": "user", "text": TEXT}
            page = {"ticket": {"project": "SDD", "number": 1, "summary": "One", "status": "open"}, "comments": [comment], "total": 1}
            self.answer(200, json.dumps(page).encode())
        else:
            self.answer(404, b"{}")

    def log_message(self, *shown: object) -> None:
        pass


class Pictures(unittest.TestCase):
    def setUp(self) -> None:
        Dashboard.fetched = []
        server = http.server.ThreadingHTTPServer(("localhost", 0), Dashboard)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name).resolve() / ".sdd" / "agents" / "sdd-one"
        self.folder.mkdir(parents=True)
        agent = {"id": "sdd-one", "name": "one", "role": "orchestrator", "project": "SDD", "api": f"http://localhost:{server.server_port}"}
        (self.folder / "agent.json").write_text(json.dumps(agent), encoding="utf-8")

    def client(self, *args: str) -> str:
        env = {name: value for name, value in os.environ.items() if name != "SDD_HOME"} | {"PYTHONUTF8": "1"}
        env["HOME"] = env["USERPROFILE"] = str(self.folder)
        done = subprocess.run([sys.executable, str(CLIENT), *args], cwd=self.folder, env=env, capture_output=True, text=True, encoding="utf-8", timeout=60)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout

    def test_a_message_names_the_fetched_file_and_keeps_its_words_without_the_other(self) -> None:
        text = json.loads(self.client("beat"))["messages"][0]["text"]
        file = self.folder / "images" / HERE
        self.assertIn(f"![画像](<{file.as_posix()}>)", text)
        self.assertEqual(file.read_bytes(), b"picture")
        self.assertIn("@orchestrator See", text)
        self.assertIn(f"![画像](image:{GONE}) (the picture could not be fetched", text)
        self.assertEqual([one.name for one in file.parent.iterdir()], [HERE])

    def test_the_storage_gets_no_token(self) -> None:
        self.client("beat")
        self.assertNotIn("authorization", {name.lower() for name in Dashboard.fetched[0]})

    def test_the_issue_names_the_file_and_fetches_it_once(self) -> None:
        for _ in range(2):
            self.assertIn(f"![画像](<{(self.folder / 'images' / HERE).as_posix()}>)", self.client("ticket", "SDD-1"))
        self.assertEqual(len(Dashboard.fetched), 1)


class Permission(unittest.TestCase):
    def test_the_rule_is_an_absolute_path(self) -> None:
        sys.path.insert(0, str(CLIENT.parent))
        self.addCleanup(sys.path.remove, str(CLIENT.parent))
        import sdd_agent

        class Drive(type(Path())):
            def resolve(self, strict: bool = False) -> "Drive":
                return self

        self.assertEqual(sdd_agent.may_read(Path("/images")), "Read(//images/**)")
        self.assertEqual(sdd_agent.may_read(Drive("C:/a/images")), "Read(//c/a/images/**)")


PIXEL = b"\x89PNG\r\n\x1a\n" + b"x" * 20


class Sending(unittest.TestCase):
    """The pictures an agent puts into its own comment."""

    def setUp(self) -> None:
        test = self

        class Dashboard(http.server.BaseHTTPRequestHandler):
            def reply(self, status: int, data: object) -> None:
                out = json.dumps(data).encode()
                self.send_response(status)
                self.send_header("content-length", str(len(out)))
                self.end_headers()
                self.wfile.write(out)

            def do_POST(self) -> None:  # noqa: N802
                body = json.loads(self.rfile.read(int(self.headers["content-length"])))
                if self.path == "/agent/tickets/SDD-1/images":
                    test.asked.append(body)
                    self.reply(test.status, {"name": HERE, "url": f"http://localhost:{self.server.server_port}/put"})
                elif self.path == "/agent/tickets":
                    test.posted.append(body["comment"])
                    self.reply(200, {"ticket": {}})
                else:
                    messages = test.waiting.pop() if test.waiting else []
                    self.reply(200, {"messages": messages, "answers": []})

            def do_PUT(self) -> None:  # noqa: N802
                test.stored.append((self.rfile.read(int(self.headers["content-length"])), {k.lower(): v for k, v in self.headers.items()}))
                self.reply(200, {})

            def log_message(self, *shown: object) -> None:
                pass

        self.asked: list[dict[str, object]] = []
        self.posted: list[str] = []
        self.stored: list[tuple[bytes, dict[str, str]]] = []
        self.waiting: list[list[dict[str, str]]] = []
        self.status = 200
        server = http.server.ThreadingHTTPServer(("localhost", 0), Dashboard)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name).resolve()
        agent = self.folder / ".sdd" / "agents" / "sdd-one"
        agent.mkdir(parents=True)
        kept = {"id": "sdd-one", "name": "one", "role": "orchestrator", "project": "SDD", "api": f"http://localhost:{server.server_port}"}
        (agent / "agent.json").write_text(json.dumps(kept), encoding="utf-8")
        self.picture = self.folder / "a screen.png"
        self.picture.write_bytes(PIXEL)

    def client(self, *args: str, path: str = "") -> None:
        env = {name: value for name, value in os.environ.items() if name != "SDD_HOME"} | {"PYTHONUTF8": "1"}
        env |= {"HOME": str(self.folder), "USERPROFILE": str(self.folder), "PATH": path + os.pathsep + env["PATH"]}
        done = subprocess.run([sys.executable, str(CLIENT), *args], cwd=self.folder, env=env, capture_output=True, text=True, encoding="utf-8", timeout=60)
        self.assertEqual(done.returncode, 0, done.stderr)

    def comment(self, text: str) -> str:
        file = self.folder / "comment.md"
        file.write_text(text, encoding="utf-8")
        self.client("ticket", "SDD-1", "--comment-file", str(file))
        return self.posted[-1]

    def test_a_picture_is_sent_without_the_token_and_named_in_the_comment(self) -> None:
        paths = (f"<{self.picture.as_posix()}>", str(self.picture), "a%20screen.png", self.picture.as_uri())
        for path in paths:
            self.assertEqual(self.comment(f"Look:\n\n![画面]({path})\n\nDone."), f"Look:\n\n![画面](image:{HERE})\n\nDone.")
        self.assertEqual(self.asked[0], {"type": "image/png", "size": len(PIXEL)})
        self.assertEqual(self.stored[0][0], PIXEL)
        self.assertEqual(self.stored[0][1]["content-type"], "image/png")
        self.assertNotIn("authorization", self.stored[0][1])

    def test_code_and_addresses_stay_as_they_are(self) -> None:
        text = f"`![a]({self.picture})`\n\n```md\n![a]({self.picture})\n```\n\n![b](https://example.com/b.png) ![c](image:{HERE})"
        self.assertEqual(self.comment(text), text)
        self.assertEqual(self.asked, [])

    def test_a_file_that_is_no_picture_never_leaves(self) -> None:
        (self.folder / "secret.png").write_text("password", encoding="utf-8")
        self.assertIn("(the picture `secret.png` could not be sent: it is not", self.comment("![a](secret.png)"))
        self.assertEqual((self.asked, self.stored), ([], []))

    def test_the_words_are_posted_when_a_picture_cannot_be_sent(self) -> None:
        self.assertRegex(self.comment(f"Words ![a]({self.folder.as_posix()}/gone.png)"), r"^Words a \(the picture `gone.png` could not be sent: ")
        self.picture.write_bytes(PIXEL + b"x" * 5_000_000)
        self.assertIn("larger than 5 MB", self.comment(f"![a](<{self.picture}>)"))
        self.picture.write_bytes(PIXEL)
        self.status = 404
        self.assertIn("HTTP 404", self.comment(f"![a](<{self.picture}>)"))

    @unittest.skipIf(os.name == "nt", "the stand-in for the program is a shell script")
    def test_an_answer_of_listen_brings_its_picture_with_either_program(self) -> None:
        answer = f"Here: ![a](<{self.picture}>)"
        said = {"claude": answer, "codex": "\n".join(json.dumps(one) for one in (
            {"type": "thread.started", "thread_id": "t"}, {"type": "item.completed", "item": {"type": "agent_message", "text": answer}}))}
        for name, out in said.items():
            (self.folder / f"{name}.txt").write_text(out, encoding="utf-8")
            listed = json.dumps({"installed": [{"name": "sdd", "pluginId": "sdd@x", "installed": True, "enabled": True, "source": {"path": str(CLIENT.parent.parent)}}]})
            (self.folder / "list.txt").write_text(listed, encoding="utf-8")
            program = self.folder / name
            program.write_text(f'#!/bin/sh\ncase "$1" in plugin) cat "{self.folder}/list.txt";; login) echo ok;; *) cat >/dev/null; cat "{self.folder}/{name}.txt";; esac\n')
            program.chmod(0o755)
            self.waiting = [[], [{"ticket": "SDD-1", "by": "dana", "text": "Show me"}]]
            self.client("listen", "--until-done", *(["--codex"] if name == "codex" else []), path=str(self.folder))
            self.assertEqual(self.posted.pop(), f"Here: ![a](image:{HERE})", name)


if __name__ == "__main__":
    unittest.main()
