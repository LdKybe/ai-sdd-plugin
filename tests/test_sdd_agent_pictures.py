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

        self.assertEqual(sdd_agent.may_see(Path("/")), "Read(//images/**)")
        self.assertEqual(sdd_agent.may_see(Drive("C:/a")), "Read(//c/a/images/**)")


if __name__ == "__main__":
    unittest.main()
