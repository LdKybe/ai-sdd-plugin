#!/usr/bin/env python3
"""The specs of a project in the browser of this machine. Standard library only.

    sdd_view.py serve [<project folder>]    # prints the address, and serves until it is stopped
    sdd_view.py wait <spec folder> ...      # ends when nothing in these specs waits for the user any more

`serve` shows the spec folders of the main checkout and of each spec's own worktree (`rules/workspace.md`)
and writes what the user answers, approves, and sets straight into their files: the `answer` of
`qa/Q-<number>.yaml`, the approval of the requirements and the settings of one spec in `spec.json`, and
`.sdd/settings/settings.yaml` and the vocabulary checks in `.sdd/settings/wording.yaml` of the main checkout.
It commits nothing. Only this machine reaches it. The screens are in `view/`, built from the repository of the dashboard.

`wait` is for an agent that asked the user something: it reads the same files every two seconds.
"""

import json
import os
import re
import subprocess
import sys
import time
import zlib
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit

from sdd_qa import NUMBER, fields
from sdd_wording import WORDING, Problem, listed, write_checks

SPECS = Path(".sdd/specs")
SETTINGS = Path(".sdd/settings/settings.yaml")
SCREENS = Path(__file__).resolve().parent.parent / "view"
TYPES = {
    ".html": "text/html; charset=utf-8", ".js": "text/javascript", ".css": "text/css", ".svg": "image/svg+xml",
    ".woff2": "font/woff2", ".png": "image/png", ".json": "application/json", ".md": "text/plain; charset=utf-8",
    ".yaml": "text/plain; charset=utf-8", ".yml": "text/plain; charset=utf-8", ".txt": "text/plain; charset=utf-8",
}  # fmt: skip
DOCUMENTS = (".md", ".json", ".yaml", ".yml", ".txt", ".png")
ANSWER = re.compile(r"^answer:[^\n]*(?:\n(?:[ \t][^\n]*|\r?(?=\n)))*", re.MULTILINE)
# What an answer without content is made of: its two keys, and YAML's ways to write nothing.
NOTHING = re.compile(r"\b(?:answer|selected|text):|\[\s*\]|[{},]|''|\"\"|~|\bnull\b|[|>][+-]?|(?:^|\s)#[^\n]*")


class Refused(Exception):
    def __init__(self, status: int, message: str) -> None:
        super().__init__(message)
        self.status = status


# ---- the files ----


def read(file: Path) -> str:
    return file.read_bytes().decode("utf-8")


def write(file: Path, text: str) -> None:
    file.write_bytes(text.encode("utf-8"))


def version(file: Path) -> str:
    """Another one after each change; empty while there is no such file."""
    if not file.is_file():
        return ""
    stat = file.stat()
    return f"{stat.st_mtime_ns}-{stat.st_size}"


def state_of(spec: Path) -> dict:
    """`spec.json`; empty while there is none, or while it is being written."""
    try:
        state = json.loads(read(spec / "spec.json"))
    except (OSError, ValueError):
        return {}
    return state if isinstance(state, dict) else {}


def questions(spec: Path) -> list[Path]:
    return sorted(file for file in (spec / "qa").glob("Q-*.y*ml") if NUMBER.search(file.name))


def answered(text: str) -> bool:
    found = ANSWER.search(text)
    return bool(found and NOTHING.sub("", found.group()).strip())


def unanswered(spec: Path) -> list[str]:
    """The questions that wait for the user."""
    waiting = []
    for file in questions(spec):
        text = read(file)
        if (fields(text).get("status") or "open") == "open" and not answered(text):
            waiting.append(file.stem)
    return waiting


def waits_approval(state: dict) -> bool:
    """The requirements wait for the user. While a prototype is made or tried, they do not yet."""
    requirements = (state.get("approvals") or {}).get("requirements") or {}
    if not requirements.get("generated") or requirements.get("approved"):
        return False
    return state.get("prototype") not in ("requested", "shown", "accepted", "recorded")


def quoted(value: object) -> str:
    """JSON, which YAML reads as it is, except for a few characters YAML takes for the end of a line or refuses."""
    text = json.dumps(value, ensure_ascii=False)
    return re.sub("[\x7f-\x9f\u2028\u2029\ufeff]", lambda found: f"\\u{ord(found.group()):04x}", text)


def with_answer(text: str, selected: list[str], said: str) -> str:
    """The question file with this answer. Everything else in it stays as it is written."""
    end = "\r\n" if "\r\n" in text else "\n"
    block = f"answer:{end}  selected: {quoted(selected)}{end}  text: {quoted(said)}"
    if ANSWER.search(text):
        return ANSWER.sub(lambda found: block + found.group()[len(found.group().rstrip()) :], text, count=1)
    return text.rstrip("\r\n") + end + block + end


# ---- the project ----


def git(folder: Path, *words: str) -> str:
    done = subprocess.run(["git", "-C", str(folder), *words], capture_output=True, text=True, encoding="utf-8")
    return done.stdout if done.returncode == 0 else ""


class Project:
    def __init__(self, folder: Path) -> None:
        self.main = next(iter(self.checkouts(folder)), (folder, ""))[0]

    @staticmethod
    def checkouts(folder: Path) -> list[tuple[Path, str]]:
        """Every worktree with its branch; git lists the main checkout first."""
        found = []
        for block in git(folder, "worktree", "list", "--porcelain").split("\n\n"):
            lines = dict(line.partition(" ")[::2] for line in block.splitlines())
            if "worktree" in lines:
                found.append((Path(lines["worktree"]), lines.get("branch", "").removeprefix("refs/heads/")))
        return found

    def specs(self) -> dict[str, Path]:
        """Each spec's folder. A spec that is being worked on is read where that happens, in its own worktree."""
        found = {folder.name: folder for folder in (self.main / SPECS).glob("*") if folder.is_dir() and folder.name[:1] not in "_."}
        for checkout, branch in self.checkouts(self.main):
            name = branch.removeprefix("spec/")
            if name != branch and (checkout / SPECS / name).is_dir():
                found[name] = checkout / SPECS / name
        return dict(sorted(found.items()))

    def spec(self, name: str) -> Path:
        try:
            return self.specs()[name]
        except KeyError:
            raise Refused(404, "Not found") from None

    # ---- what the screens read ----

    def overview(self) -> dict:
        specs = [
            {"name": name, "state": state_of(folder), "tasks": self.tasks(folder), "open_questions": len(unanswered(folder))}
            for name, folder in self.specs().items()
        ]  # fmt: skip
        return {"project": self.main.name, "specs": specs}

    @staticmethod
    def tasks(spec: Path) -> str:
        file = spec / "tasks.md"
        return read(file) if file.is_file() else ""

    def page(self, name: str) -> dict:
        spec = self.spec(name)
        files = [f for f in spec.rglob("*") if f.suffix in DOCUMENTS and f.is_file()]
        return {
            "name": name, "state": state_of(spec), "tasks": self.tasks(spec), "open_questions": len(unanswered(spec)),
            "docs": [{"path": f.relative_to(spec).as_posix(), "version": version(f), "size": f.stat().st_size} for f in sorted(files)],
            "questions": [
                {"id": f.stem, "text": text, "answered": answered(text), "version": version(f)}
                for f in questions(spec) for text in [read(f)]
            ],
        }  # fmt: skip

    def document(self, name: str, path: str) -> Path:
        spec = self.spec(name)
        file = (spec / path).resolve()
        if not file.is_relative_to(spec.resolve()) or file.suffix not in DOCUMENTS or not file.is_file():
            raise Refused(404, "Not found")
        return file

    def settings(self) -> dict:
        file = self.main / SETTINGS
        there = file.is_file()
        return {"text": read(file) if there else "", "version": version(file), "changed_at": when(file.stat().st_mtime) if there else None}

    def checks(self) -> dict:
        """The vocabulary checks (rules/writing.md). Without a list in the file they are the plugin's, and nothing was changed yet."""
        file = self.main / WORDING
        try:
            found, own = listed(file)
        except Problem as problem:
            raise Refused(500, str(problem)) from None
        return {"checks": found, "version": version(file), "changed_at": when(file.stat().st_mtime) if own else None}

    # ---- what the screens write ----

    @staticmethod
    def unchanged(file: Path, seen: str) -> Path:
        """The file, when it still is what the user saw."""
        if version(file) != seen:
            raise Refused(409, "内容の更新あり")
        return file

    def set(self, text: str, seen: str) -> None:
        file = self.unchanged(self.main / SETTINGS, seen)
        file.parent.mkdir(parents=True, exist_ok=True)
        write(file, text)

    def set_checks(self, checks: list[dict], seen: str) -> None:
        file = self.unchanged(self.main / WORDING, seen)
        for one in checks:
            try:
                re.compile(one["pattern"])
            except (re.error, RecursionError, OverflowError):
                raise Refused(400, f"正規表現エラー: {one['pattern']}") from None
        try:
            write_checks(file, checks)
        except Problem as problem:
            raise Refused(400, str(problem)) from None

    def set_spec(self, name: str, settings: dict, seen: str) -> None:
        """The settings of one spec alone; what follows the project is not written."""
        file = self.unchanged(self.spec(name) / "spec.json", seen)
        self.save(file, state_of(file.parent) | {"settings": {key: value for key, value in settings.items() if value != "project"}})

    @staticmethod
    def save(file: Path, state: dict) -> None:
        state["updated_at"] = when(time.time())
        write(file, json.dumps(state, ensure_ascii=False, indent=2) + "\n")

    def answer(self, name: str, given: list[dict]) -> None:
        """An answer for each question."""
        files = {question.stem: question for question in questions(self.spec(name))}
        for one in given:
            if one["id"] not in files:
                raise Refused(404, "Not found")
            file = self.unchanged(files[one["id"]], one["version"])
            text = read(file)
            if (fields(text).get("status") or "open") != "open":
                raise Refused(409, "回答の受付終了")
            write(file, with_answer(text, [str(letter) for letter in one["selected"]], str(one["text"]).strip()))

    def approve(self, name: str, seen: str) -> None:
        spec = self.spec(name)
        self.unchanged(spec / "requirements.md", seen)
        state = state_of(spec)
        if not waits_approval(state):
            raise Refused(409, "承認の受付終了")
        state["approvals"]["requirements"]["approved"] = True
        if state.get("change_size") == "small":
            state["ready_for_implementation"] = True
        self.save(spec / "spec.json", state)


def when(seconds: float) -> str:
    return datetime.fromtimestamp(seconds, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# ---- the server ----


class Handler(BaseHTTPRequestHandler):
    project: Project

    def reply(self, status: int, body: bytes, kind: str = "application/json") -> None:
        self.send_response(status)
        self.send_header("content-type", kind)
        self.send_header("content-length", str(len(body)))
        self.send_header("cache-control", "no-cache")
        self.end_headers()
        self.wfile.write(body)

    def handle_call(self) -> None:
        try:
            self.only_from_here()
            found = self.call([unquote(part) for part in urlsplit(self.path).path.strip("/").split("/")])
            if isinstance(found, Path):
                self.reply(200, found.read_bytes(), TYPES.get(found.suffix, "application/octet-stream"))
            else:
                self.reply(200, json.dumps(found, ensure_ascii=False).encode())
        except Refused as refused:
            self.reply(refused.status, json.dumps({"message": str(refused)}, ensure_ascii=False).encode())
        except (KeyError, TypeError, ValueError):
            self.reply(400, b'{"message": "Bad request"}')
        except OSError as error:  # a file that went away or cannot be written
            self.reply(500, json.dumps({"message": str(error)}, ensure_ascii=False).encode())

    def only_from_here(self) -> None:
        """Another web page the user has open must not read or answer in the user's name."""
        here = [f"{name}:{self.server.server_port}" for name in ("localhost", "127.0.0.1")]
        origin = self.headers.get("origin")
        if self.headers.get("host") not in here or (origin and origin.removeprefix("http://") not in here):
            raise Refused(403, "Forbidden")

    def call(self, path: list[str]) -> object:
        body = json.loads(self.rfile.read(int(self.headers.get("content-length") or 0))) if self.command == "POST" else None
        if path == ["api", "settings"]:
            if self.command == "POST":
                self.project.set(body["text"], body["version"])
            return self.project.settings()
        if path == ["api", "checks"]:
            if self.command == "POST":
                self.project.set_checks(body["checks"], body["version"])
            return self.project.checks()
        if self.command == "GET" and path[:2] == ["api", "specs"]:
            if len(path) == 2:
                return self.project.overview()
            if len(path) == 3:
                return self.project.page(path[2])
            if path[3] == "files":
                return self.project.document(path[2], "/".join(path[4:]))
        elif self.command == "POST" and path[:2] == ["api", "specs"] and len(path) == 4:
            if path[3] == "answers":
                self.project.answer(path[2], body["answers"])
                return {}
            if path[3] == "approve":
                self.project.approve(path[2], body["version"])
                return {}
            if path[3] == "settings":
                self.project.set_spec(path[2], body["settings"], body["version"])
                return {}
        elif self.command == "GET" and path[0] == "assets":
            file = SCREENS / "assets" / Path(path[-1]).name
            if file.is_file():
                return file
        elif self.command == "GET" and path[0] != "api":
            return SCREENS / "view.html"
        raise Refused(404, "Not found")

    do_GET = do_POST = handle_call  # noqa: N815

    def log_message(self, *args: object) -> None:
        return


class Server(ThreadingHTTPServer):
    # Windows would let two servers share one port.
    allow_reuse_address = os.name != "nt"


def serve(folder: Path) -> None:
    project = Project(folder.resolve())
    handler = type("ProjectHandler", (Handler,), {"project": project})
    # The same address each time for the same project: the browser keeps unsent answers under it.
    port = 20000 + zlib.crc32(str(project.main).encode()) % 10000
    try:
        server = Server(("127.0.0.1", port), handler)
    except OSError:
        server = Server(("127.0.0.1", 0), handler)
    print(f"http://localhost:{server.server_port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


def wait(specs: list[Path], every: float = 2) -> None:
    """Until no question of these specs is without an answer and no requirements wait."""
    if missing := [str(spec) for spec in specs if not (spec / "spec.json").is_file() and not questions(spec)]:
        sys.exit(f"No such spec folder: {', '.join(missing)}")
    while any(waiting(spec) for spec in specs):
        time.sleep(every)
    print("Nothing waits for the user any more: " + ", ".join(spec.name for spec in specs))


def waiting(spec: Path) -> bool:
    if not spec.is_dir():
        return False
    try:
        state = json.loads(read(spec / "spec.json")) if (spec / "spec.json").exists() else {}
        return waits_approval(state) or bool(unanswered(spec))
    except (OSError, ValueError):
        return True  # a file is being written: look again


def main() -> None:
    command, given = "".join(sys.argv[1:2]), [Path(folder) for folder in sys.argv[2:]]
    if command == "serve" and len(given) < 2:
        serve(given[0] if given else Path.cwd())
    elif command == "wait" and given:
        wait(given)
    else:
        sys.exit("usage: sdd_view.py serve [<project folder>] | wait <spec folder> ...")


if __name__ == "__main__":
    main()
