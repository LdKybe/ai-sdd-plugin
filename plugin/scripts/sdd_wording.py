#!/usr/bin/env python3
"""The vocabulary check of rules/writing.md. Standard library only.

    sdd_wording.py <spec folder>                   # its documents, as the user reads them, and its questions that are not settled
    sdd_wording.py <file> [...]                    # these documents (.md) and question files (Q-<number>.yaml)
    sdd_wording.py set <project folder> <file>     # write the list: a JSON list of {"pattern": ..., "message": ...}

It prints each place where a `pattern` of `checks` in `.sdd/settings/wording.yaml` matches, with its line, the
`message` of the check, and the text around it. A pattern is a regular expression as Python's `re` reads it.
What stands inside quotation marks or code is not searched. Of a question, the title, the background, the
choices, and the recommendation are searched. Of a document written in English, the copy in the user's language
is searched (`<language>/design.md`, by `language` in `spec.json`). The search changes no file.

The settings are read where rules/settings.md says ("Where to read"): the file of the main checkout while it
holds a change that is not on `origin`, else the default branch's on `origin` as last fetched, else the main
checkout's. Without a file, or without `checks` in it, the plugin's template counts.

`set` replaces `checks` in the wording.yaml of the given folder and leaves the rest of the file as it is.

Exit code: 0 when everything was searched or written; 2 when it could not be.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any, NamedTuple

TEMPLATE = Path(__file__).resolve().parent.parent / "templates" / "settings" / "wording.yaml"
WORDING = ".sdd/settings/wording.yaml"
QUESTION = re.compile(r"Q-\d+\.ya?ml")
ASKED = ("title", "background", "choices", "recommendation")


class Problem(Exception):
    """The search cannot be done."""


# --- YAML: the part that settings and question files use, as Python brings no reader ---


class Text(str):
    """A scalar that knows the line of the file each of its own lines stands on."""

    lines: list[int]

    def __new__(cls, value: str, lines: list[int]) -> Text:
        made = super().__new__(cls, value)
        made.lines = lines
        return made


KEY = re.compile(r"""("(?:[^"\\]|\\.)*"|'(?:[^']|'')*'|[^\s#&*!|>%@`"'\[\]{},](?:(?!\s\#).)*?)\s*:(?=\s|$)""")
BLOCK = re.compile(r"([|>])(?:([1-9])[+-]?|[+-]([1-9])?)?\s*(?:#.*)?$")
ESCAPES = {"n": "\n", "t": "\t", "r": "\r", "0": "\0", "e": "\x1b", "\n": ""}


def folded(text: str) -> str:
    """Line breaks inside a quoted or plain scalar: one is a space, more are one less."""
    return re.sub(r"[ \t]*\n\s*", lambda m: "\n" * (m.group().count("\n") - 1) or " ", text)


def unescaped(text: str) -> str:
    def one(found: re.Match[str]) -> str:
        code = found.group(1)
        return chr(int(code[1:], 16)) if len(code) > 1 else ESCAPES.get(code, code)

    return re.sub(r"\\(x[0-9a-fA-F]{2}|u[0-9a-fA-F]{4}|U[0-9a-fA-F]{8}|.)", one, text, flags=re.DOTALL)


class Yaml:
    """Block and flow lists and mappings, and every kind of scalar; no anchors, tags, or several documents.
    What it does not know is a Problem: nothing is passed over in silence."""

    def __init__(self, text: str):
        self.rows = text.split("\n")
        self.at = 0

    def fail(self, said: str, row: int | None = None) -> Problem:
        return Problem(f"line {(self.at if row is None else row) + 1}: {said}")

    def read(self) -> Any:
        if self.peek() is not None and self.rows[self.at].rstrip() == "---":
            self.at += 1
        value = self.block(0)
        if self.peek() is not None:
            raise self.fail("cannot read this as YAML")
        return value

    def peek(self) -> int | None:
        """Goes to the next line with content; its indentation, or None at the end."""
        while self.at < len(self.rows):
            row = self.rows[self.at]
            content = row.lstrip(" ")
            if content.strip() and not content.lstrip().startswith("#"):
                if content[0] == "\t":
                    raise self.fail("a tab in the indentation")
                return len(row) - len(content)
            self.at += 1
        return None

    def block(self, least: int) -> Any:
        indent = self.peek()
        if indent is None or indent < least:
            return None
        content = self.rows[self.at][indent:]
        if re.match(r"-(\s|$)", content):
            return self.sequence(indent)
        return self.mapping(indent) if KEY.match(content) else self.value(content, indent - 1, False)

    def sequence(self, indent: int) -> list[Any]:
        out = []
        while self.peek() == indent and re.match(r"-(\s|$)", self.rows[self.at][indent:]):
            rest = self.rows[self.at][indent + 1 :]
            if re.match(r"\s*-(\s|$)", rest) or KEY.match(rest.lstrip()):
                self.rows[self.at] = " " * (indent + 1) + rest  # the item starts on the line of the dash
                out.append(self.block(indent + 1))
            else:
                out.append(self.value(rest, indent, False))
        return out

    def mapping(self, indent: int) -> dict[str, Any]:
        out: dict[str, Any] = {}
        while self.peek() == indent:
            content = self.rows[self.at][indent:]
            key = KEY.match(content)
            if not key:
                raise self.fail("cannot read this as YAML")
            name = key.group(1)
            if name[0] in "\"'":
                name = unescaped(name[1:-1]) if name[0] == '"' else name[1:-1].replace("''", "'")
            if name in out:
                raise self.fail(f"`{name}` stands here twice")
            out[name] = self.value(content[key.end() :], indent, True)
        return out

    def value(self, rest: str, parent: int, of_key: bool) -> Any:
        """What stands behind a key or a dash, on its line or on the following ones."""
        rest, row = rest.strip(), self.at
        if not rest or rest.startswith("#"):
            self.at += 1
            indent = self.peek()
            same = of_key and indent == parent and re.match(r"-(\s|$)", self.rows[self.at][parent:])
            return self.block(parent if same else parent + 1)
        if rest[0] in "|>":
            return self.literal(rest, parent)
        if rest[0] in "&*!%@`":
            raise self.fail(f"a value cannot start with {rest[0]} here; put it in quotation marks")
        if rest[0] in "\"'[{":
            source = "\n".join([rest, *self.rows[self.at + 1 :]])
            value, end = self.flow(source, 0, row)
            tail = source[end:].split("\n", 1)[0]
            if tail.strip() and not re.match(r"\s+#", tail):
                raise self.fail("text behind the end of the value", row + source.count("\n", 0, end))
            self.at = row + source.count("\n", 0, end) + 1
            return value
        parts = [rest]
        self.at += 1
        while not re.search(r"\s#", parts[-1]) and self.at < len(self.rows):
            line = self.rows[self.at]
            if line.strip() and (len(line) - len(line.lstrip(" ")) <= parent or line.lstrip().startswith("#")):
                break
            parts.append(line.strip())
            self.at += 1
        text = folded(re.sub(r"\s#.*$", "", "\n".join(parts)).strip())
        if re.search(r":(\s|$)", text):
            raise self.fail("`: ` inside a value; put the value in quotation marks", row)
        return None if text in ("~", "null") else Text(text, [row + 1])

    def literal(self, head: str, parent: int) -> Text:
        style = BLOCK.match(head)
        if not style:
            raise self.fail("cannot read this as YAML")
        self.at += 1
        given = style.group(2) or style.group(3)
        indent = max(parent, 0) + int(given) if given else 0
        rows: list[tuple[int, str]] = []
        while self.at < len(self.rows):
            line = self.rows[self.at]
            own = len(line) - len(line.lstrip(" "))
            if line.strip():
                indent = indent or own
                if own <= parent or own < indent:
                    break
            rows.append((self.at + 1, line[indent:] if indent else ""))
            self.at += 1
        while rows and not rows[-1][1].strip():
            rows.pop()
        if style.group(1) == ">":
            joined: list[tuple[int, str]] = []
            for number, line in rows:
                if joined and line.strip() and joined[-1][1].strip() and line[0] != " ":
                    joined[-1] = (joined[-1][0], f"{joined[-1][1]} {line}")
                else:
                    joined.append((number, line))
            rows = joined
        return Text("\n".join(line for _, line in rows), [number for number, _ in rows])

    def flow(self, source: str, at: int, row: int) -> tuple[Any, int]:
        """The value in `source` from `at` on, inside brackets or quotation marks, and where it ends."""

        def here(place: int) -> int:
            return row + source.count("\n", 0, place)

        def gap(place: int) -> int:
            return re.compile(r"(?:\s|(?<=\s)#[^\n]*)*").match(source, place).end()  # type: ignore[union-attr]

        def scalar(place: int) -> tuple[Any, int]:
            found = re.compile(r"""'((?:[^']|'')*)'|"((?:[^"\\]|\\.)*)"|((?:(?![,\[\]{}]|:[\s,\[\]{}]|\s\#).)+)""", re.DOTALL).match(source, place)
            if not found or found.group(3) and found.group(3)[0] in "\"'&*!|>%@`":
                raise self.fail("cannot read this as YAML", here(place))
            single, double, plain = found.groups()
            if plain is not None:
                text = folded(plain.strip())
                return (None if text in ("", "~", "null") else Text(text, [here(place) + 1])), found.end()
            text = folded(single).replace("''", "'") if single is not None else unescaped(re.sub(r"(?<!\\)[ \t]*\n\s*", lambda m: folded(m.group()), double))
            return Text(text, [here(place) + 1]), found.end()

        opened = source[at]
        if opened not in "[{":
            return scalar(at)
        close = "]" if opened == "[" else "}"
        items: list[Any] = []
        pairs: dict[str, Any] = {}
        at = gap(at + 1)
        while source[at : at + 1] != close:
            if at >= len(source):
                raise self.fail(f"no {close} for the {opened}", row)
            value, at = self.flow(source, at, row) if source[at] in "[{" else scalar(at)
            at = gap(at)
            if opened == "{":
                if source[at : at + 1] != ":":
                    raise self.fail("a key without a value", here(at))
                at = gap(at + 1)
                name, value = str(value), None
                if source[at : at + 1] not in (",", close):
                    value, at = self.flow(source, at, row) if source[at : at + 1] in ("[", "{") else scalar(at)
                    at = gap(at)
                pairs[name] = value
            else:
                items.append(value)
            if source[at : at + 1] == ",":
                at = gap(at + 1)
            elif source[at : at + 1] != close:
                raise self.fail(f"no comma and no {close}", here(at))
        return (items if opened == "[" else pairs), at + 1


def mapping_in(text: str, name: str) -> dict[str, Any]:
    try:
        value = Yaml(text).read()
    except Problem as problem:
        raise Problem(f"{name}, {problem}") from None
    if value is not None and not isinstance(value, dict):
        raise Problem(f"{name}: not a mapping of keys to values")
    return value or {}


def read_file(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as error:
        raise Problem(f"{path}: cannot be read ({error})") from None


# --- The settings ---


class Check(NamedTuple):
    pattern: re.Pattern[str]
    message: str


class Settings(NamedTuple):
    documents: list[str]
    checks: list[Check]


def list_in(data: dict[str, Any], key: str, name: str) -> list[Any]:
    value = data.get(key)
    if value is not None and not isinstance(value, list):
        raise Problem(f"{name}: `{key}` is not a list")
    return value or []


def checks_in(data: dict[str, Any], name: str) -> list[Check]:
    out = []
    for number, entry in enumerate(list_in(data, "checks", name), 1):
        where = f"{name}: entry {number} of `checks`"
        if not isinstance(entry, dict) or not isinstance(entry.get("pattern"), str) or not entry["pattern"]:
            raise Problem(f"{where} has no `pattern`")
        message = entry.get("message") or ""
        if not isinstance(message, str) or "\n" in entry["pattern"] + message:
            raise Problem(f"{where}: more than one line, or a `message` that is no text")
        try:
            out.append(Check(re.compile(entry["pattern"]), message))
        except (re.error, RecursionError, OverflowError) as error:
            raise Problem(f"{where}: `{entry['pattern']}` is no regular expression ({error})") from None
    return out


def git(folder: Path, *asked: str) -> str:
    try:
        return subprocess.run(["git", "-C", str(folder), *asked], capture_output=True, text=True, encoding="utf-8", check=True).stdout  # noqa: S603, S607
    except (OSError, UnicodeDecodeError, subprocess.CalledProcessError):
        return ""


def wording_of(root: Path) -> tuple[str, str]:
    """The project's wording.yaml, read where rules/settings.md says, and what to call it; no text when there is none."""
    common, inside = (git(root, "rev-parse", *asked).strip() for asked in (("--path-format=absolute", "--git-common-dir"), ("--show-prefix",)))
    main = Path(common).parent / inside if common else root
    branch = git(root, "rev-parse", "--abbrev-ref", "origin/HEAD").strip() or "origin/main"
    theirs = git(root, "show", f"{branch}:./{WORDING}")
    changed = git(main, "status", "--porcelain", "--", WORDING) + git(main, "log", "--format=%h", f"{branch}..HEAD", "--", WORDING)
    if theirs and not changed.strip():
        return theirs, f"{WORDING} on origin"
    return (read_file(main / WORDING) if (main / WORDING).is_file() else ""), WORDING


def settings_of(root: Path) -> Settings:
    template = mapping_in(read_file(TEMPLATE), "the template wording.yaml")
    text, name = wording_of(root)
    data = mapping_in(text, name)
    if data.get("words"):
        raise Problem(f"{name}: `words` is no longer read. Write each word as an entry of `checks`, with `pattern` and `message` (rules/writing.md).")
    review = data.get("review")
    if review is not None and not isinstance(review, dict):
        raise Problem(f"{name}: `review` is not a mapping of keys to values")
    documents = list_in({**template["review"], **{key: value for key, value in (review or {}).items() if value is not None}}, "documents", name)
    checks = checks_in(template, "the template wording.yaml") if data.get("checks") is None else checks_in(data, name)
    return Settings([str(one) for one in documents], checks)


def listed(path: Path) -> tuple[list[dict[str, str]], bool]:
    """The checks of the wording.yaml at `path` as a screen shows them, and whether the file holds them itself: without, they are the template's."""
    data = mapping_in(read_file(path), str(path)) if path.is_file() else {}
    own = data.get("checks") is not None
    found = checks_in(data, str(path)) if own else checks_in(mapping_in(read_file(TEMPLATE), "the template wording.yaml"), "the template wording.yaml")
    return [{"pattern": check.pattern.pattern, "message": check.message} for check in found], own


# --- Writing the list ---


def quoted(text: str) -> str:
    return "'" + text.replace("'", "''") + "'"


def with_checks(text: str, checks: list[dict[str, str]]) -> str:
    """The text of a wording.yaml with `checks` replaced, or added at the end; everything else as it was."""
    block = ["checks:" + ("" if checks else " []")]
    for entry in checks:
        block += [f"- pattern: {quoted(entry['pattern'])}", f"  message: {quoted(entry.get('message') or '')}"]
    rows = text.rstrip("\n").split("\n") if text.strip() else ["version: 1"]
    start = next((number for number, row in enumerate(rows) if re.match(r"checks\s*:", row)), None)
    if start is None:
        return "\n".join([*rows, "", *block]) + "\n"
    end = start + 1
    while end < len(rows) and (re.match(r"-(\s|$)", rows[end]) or not KEY.match(rows[end])):
        end += 1  # up to the next key of the file
    while end < len(rows) and end > start + 1 and (not rows[end - 1].strip() or rows[end - 1].startswith("#")):
        end -= 1  # a comment above the next key belongs to that key
    return "\n".join(rows[:start] + block + rows[end:]) + "\n"


def write_checks(path: Path, checks: Any) -> None:
    """Replaces `checks` in the wording.yaml at `path`. A list the search could not read is a Problem, and nothing is written."""
    checks_in({"checks": checks}, "the list")
    text = with_checks(read_file(path) if path.is_file() else "", checks)
    written = mapping_in(text, str(path)).get("checks")
    if [(str(entry["pattern"]), str(entry["message"] or "")) for entry in written or []] != [(entry["pattern"], entry.get("message") or "") for entry in checks]:
        raise Problem(f"{path}: the list cannot be written into this file; write `checks` as a list of `- pattern:` and `message:` lines")
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
    except OSError as error:
        raise Problem(f"{path}: cannot be written ({error})") from None


# --- The places ---

FENCE = re.compile(r"^[ \t>]*(`{3,}|~{3,})[^\n]*\n(?:.*?^[ \t>]*\1[`~]*[ \t]*$|.*\Z)", re.MULTILINE | re.DOTALL)
CODE = re.compile(r"(?<!`)(`+)(?!`)[^\n]+?(?<!`)\1(?!`)")
QUOTES = re.compile(r"“(?:(?!\n[ \t]*\n)[^”])*”|(?<![\w\"])\"[^\"\n]+\"|『(?:(?!\n[ \t]*\n)[^』])*』")


def blank(found: re.Match[str]) -> str:
    return re.sub(r"[^\n]", "\0", found.group())


def without_corner_quotes(text: str) -> str:
    """「…」 blanked, with those inside it. One that is not closed within its paragraph is no quotation."""
    out, opened = list(text), []
    for at, char in enumerate(text):
        if char == "\n" and re.match(r"\n[ \t]*\n", text[at : at + 200]):
            opened = []
        elif char == "「":
            opened.append(at)
        elif char == "」" and opened:
            start = opened.pop()
            out[start : at + 1] = ["\n" if c == "\n" else "\0" for c in text[start : at + 1]]
    return "".join(out)


def places(text: str, checks: list[Check]) -> list[tuple[int, str]]:
    """The line in `text`, from 0 on, and what to say, for each place where a pattern matches."""
    fenced = FENCE.sub(blank, text)
    plain = QUOTES.sub(blank, without_corner_quotes(CODE.sub(blank, fenced)))
    found = []
    for check in checks:
        # A pattern that itself holds code or a quotation can only match where these are left in.
        source = fenced if re.search(r"[`「『“\"]", check.pattern.pattern) else plain
        for hit in check.pattern.finditer(source):
            if not hit.group().strip("\0"):
                continue
            start, end = text.rfind("\n", 0, hit.start()) + 1, text.find("\n", hit.end())
            around = text[max(start, hit.start() - 15) : min(end if end >= 0 else len(text), hit.end() + 15)].strip()
            found.append((text.count("\n", 0, hit.start()), f"{text[hit.start() : hit.end()]} -> {check.message or 'say it in other words'} | {around}"))
    return found


def check_question(path: Path, settings: Settings) -> list[str]:
    data = mapping_in(read_file(path), str(path))
    asked: list[tuple[str, Text]] = []
    for name in ASKED:
        value = data.get(name)
        if name != "choices":
            asked += [(name, value)] if isinstance(value, Text) else []
            continue
        for number, choice in enumerate(value if isinstance(value, list) else [], 1):
            said = choice.get("text") if isinstance(choice, dict) else choice
            if isinstance(said, Text):
                asked.append((f"choice {choice.get('id') or number}" if isinstance(choice, dict) else f"choice {number}", said))
    out = [(value.lines[min(number, len(value.lines) - 1)] if value.lines else 1, field, said) for field, value in asked for number, said in places(value, settings.checks)]
    return [f"{path}:{line}: {field}: {said}" for line, field, said in sorted(out, key=lambda one: one[0])]


def check_document(path: Path, settings: Settings) -> list[str]:
    found = sorted(places(read_file(path), settings.checks), key=lambda one: one[0])
    return [f"{path}:{number + 1}: {said}" for number, said in found]


# --- The command ---


def project_of(path: Path) -> Path:
    for folder in (path.resolve(), *path.resolve().parents):
        if folder.name == ".sdd":
            return folder.parent
    raise Problem(f"{path}: not inside the .sdd folder of a project")


def language_of(spec: Path) -> str:
    try:
        return str(json.loads(read_file(spec / "spec.json"))["language"])
    except (Problem, ValueError, KeyError, TypeError):
        return ""


def files_of(spec: Path, settings: Settings) -> list[Path]:
    """What the user reads of a spec: each document, as its copy in the user's language where it has one, and the questions that are not settled."""
    copies = spec / language_of(spec)
    files = [file for name in settings.documents for file in [copies / name if (copies / name).is_file() else spec / name] if file.is_file()]
    questions = [path for path in (spec / "qa").glob("Q-*") if QUESTION.fullmatch(path.name)]
    for path in sorted(questions, key=lambda one: int(re.findall(r"\d+", one.name)[0])):
        if mapping_in(read_file(path), str(path)).get("status") not in ("settled", "withdrawn"):
            files.append(path)
    return files


def search(asked: list[str]) -> int:
    known: dict[Path, Settings] = {}
    checked, found = 0, 0
    for path in map(Path, asked):
        if not path.exists():
            raise Problem(f"{path}: no such file or folder")
        root = project_of(path)
        settings = known.setdefault(root, known.get(root) or settings_of(root))
        for file in files_of(path, settings) if path.is_dir() else [path]:
            if file.suffix == ".md":
                lines = check_document(file, settings)
            elif QUESTION.fullmatch(file.name):
                lines = check_question(file, settings)
            else:
                raise Problem(f"{file}: neither a document (.md) nor a question file (Q-<number>.yaml)")
            checked, found = checked + 1, found + len(lines)
            for number, line in enumerate(lines, found - len(lines) + 1):
                print(f"[{number}] {line}")
    if not checked:
        raise Problem("there is no document and no unsettled question to search.")
    print(f"{found} place{'s' * (found != 1)} in {checked} file{'s' * (checked != 1)}.")
    return 0


def main(asked: list[str]) -> int:
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[union-attr]
    if not asked or asked[0].startswith("-"):
        print(__doc__, file=sys.stderr if not asked else sys.stdout)
        return 0 if asked and asked[0] in ("-h", "--help") else 2
    try:
        if asked[0] != "set":
            return search(asked)
        if len(asked) != 3:
            raise Problem("`set` takes the project folder and the file with the list")
        try:
            checks = json.loads(read_file(Path(asked[2])))
        except ValueError as error:
            raise Problem(f"{asked[2]}: not JSON ({error})") from None
        write_checks(Path(asked[1]) / WORDING, checks)
        print(f"{len(checks)} check{'s' * (len(checks) != 1)} written to {Path(asked[1]) / WORDING}.")
        return 0
    except Problem as problem:
        print(f"sdd_wording: it could not be done. {problem}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
