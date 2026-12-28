#!/usr/bin/env python3
"""The mechanical part of the wording review (rules/wording-review.md). Standard library only.

    sdd_wording.py <spec folder>       # its documents and its questions that are not settled
    sdd_wording.py <file> [...]        # these documents (.md) and question files (Q-<number>.yaml)

It lists candidates, each with its line, the text around it, and what to write instead:
- in documents and questions: each place with a word of `words` in `.kiro/settings/wording.yaml`;
- in questions also: each word, heading, and length of `.kiro/settings/rules/qa-style.yaml`.

It finds words by their letters and cannot tell in which sense one is used. So a candidate is no error:
whoever wrote the text reads each one and decides. It changes no file.

A word inside quotation marks or code, or inside a phrase of its `allow`, is not listed. An `allow` in
wording.yaml also holds for the same word in qa-style.yaml. Of a question, only what the user is asked is
read, not the answer, the conclusion, or the history.

The settings are those of the project the file is in; without one, the plugin's template counts. Words that
only the default branch on `origin` has, as last fetched, count too.

Exit code: 0 when everything was searched, with or without candidates; 2 when it could not be.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any, NamedTuple

TEMPLATES = Path(__file__).resolve().parent.parent / "templates" / "settings"
WORDING, STYLE = "wording.yaml", "rules/qa-style.yaml"
QUESTION = re.compile(r"Q-\d+\.ya?ml")
ASKED = ("title", "background", "question", "why", "choices", "recommendation")
HEADINGS = ("decide", "now", "open")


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


class Word(NamedTuple):
    word: str
    instead: str
    why: str
    allow: list[str]


class Settings(NamedTuple):
    documents: list[str]
    words: list[Word]  # for documents and questions
    style_words: list[Word]  # for questions
    headings: dict[str, dict[str, str]]
    limits: dict[str, int]


def list_in(data: dict[str, Any], key: str, name: str) -> list[Any]:
    value = data.get(key)
    if value is not None and not isinstance(value, list):
        raise Problem(f"{name}: `{key}` is not a list")
    return value or []


def words_in(data: dict[str, Any], name: str) -> list[Word]:
    out = []
    for number, entry in enumerate(list_in(data, "words", name), 1):
        if not isinstance(entry, dict) or not isinstance(entry.get("word"), str) or not entry["word"]:
            raise Problem(f"{name}: entry {number} of `words` has no `word`")
        allow = [phrase for phrase in list_in(entry, "allow", f"{name}, `{entry['word']}`") if isinstance(phrase, str) and phrase]
        out.append(Word(entry["word"], str(entry.get("instead") or ""), str(entry.get("why") or ""), allow))
    return out


def on_origin(root: Path, name: str) -> str:
    """A settings file as the default branch on `origin` has it, or nothing."""

    def git(*asked: str) -> str:
        try:
            return subprocess.run(["git", "-C", str(root), *asked], capture_output=True, text=True, encoding="utf-8", check=True).stdout  # noqa: S603, S607
        except (OSError, UnicodeDecodeError, subprocess.CalledProcessError):
            return ""

    branch = git("rev-parse", "--abbrev-ref", "origin/HEAD").strip() or "origin/main"
    return git("show", f"{branch}:./.kiro/settings/{name}")


def settings_file(root: Path, name: str) -> tuple[dict[str, Any], list[Word]]:
    """The project's file, or the one on origin, or the template; and the words of the first two together."""
    path, shown = root / ".kiro" / "settings" / name, f".kiro/settings/{name}"
    data = mapping_in(read_file(path), shown) if path.exists() else None
    words = words_in(data, shown) if data is not None else []
    try:
        text = on_origin(root, name)
        theirs = mapping_in(text, f"{shown} on origin") if text else None
        known = {entry.word for entry in words}
        words += [entry for entry in words_in(theirs or {}, f"{shown} on origin") if entry.word not in known]
    except Problem as problem:
        theirs = None
        print(f"note: left out {problem}", file=sys.stderr)
    if data is None and theirs is None:
        data = mapping_in(read_file(TEMPLATES / name), f"template {name}")
        words = words_in(data, f"template {name}")
    return (data if data is not None else theirs or {}), words


def settings_of(root: Path) -> Settings:
    wording, words = settings_file(root, WORDING)
    style, style_words = settings_file(root, STYLE)
    wording_template, style_template = (mapping_in(read_file(TEMPLATES / name), name) for name in (WORDING, STYLE))

    def section(data: dict[str, Any], template: dict[str, Any], key: str) -> dict[str, Any]:
        value = data.get(key)
        if value is not None and not isinstance(value, dict):
            raise Problem(f"`{key}` in the settings is not a mapping of keys to values")
        return {**template[key], **{k: v for k, v in (value or {}).items() if v is not None}}

    documents = list_in(section(wording, wording_template, "review"), "documents", WORDING)
    limits = {}
    for key, value in section(style, style_template, "limits").items():
        if not isinstance(value, str) or not value.isdecimal():
            raise Problem(f".kiro/settings/{STYLE}: `limits.{key}` is not a number")
        limits[key] = int(value)
    headings = section(style, style_template, "headings")
    for language, named in headings.items():
        if not isinstance(named, dict) or not all(isinstance(named.get(key), str) for key in HEADINGS):
            raise Problem(f".kiro/settings/{STYLE}: `headings.{language}` needs {', '.join(HEADINGS)}")
    allowed = {entry.word: entry.allow for entry in words}
    listed = {entry.word for entry in words}
    style_words = [entry._replace(allow=entry.allow + allowed.get(entry.word, [])) for entry in style_words if entry.word not in listed]
    return Settings([str(name) for name in documents], words, style_words, headings, limits)


# --- The candidates ---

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


def pattern(word: str) -> re.Pattern[str]:
    before = after = ""
    if re.match(r"[A-Za-z0-9]", word):
        before = r"(?<![A-Za-z0-9])"
    if re.search(r"[A-Za-z0-9]$", word):
        after = r"(?![A-Za-z0-9])"
    return re.compile(before + re.escape(word) + after, re.IGNORECASE)


def words_found(text: str, words: list[Word]) -> list[tuple[int, str]]:
    """The line in `text`, from 0 on, and what to say, for each place where a word stands."""
    fenced = FENCE.sub(blank, text)
    plain = QUOTES.sub(blank, without_corner_quotes(CODE.sub(blank, fenced)))
    found = []
    for entry in words:
        # A word that itself holds code or a quotation can only be found where these are left in.
        source = fenced if re.search(r"[`「『“\"]", entry.word) else plain
        for phrase in entry.allow:
            source = re.sub(re.escape(phrase), blank, source, flags=re.IGNORECASE)
        for hit in pattern(entry.word).finditer(source):
            start, end = text.rfind("\n", 0, hit.start()) + 1, text.find("\n", hit.end())
            around = text[max(start, hit.start() - 15) : min(end if end >= 0 else len(text), hit.end() + 15)].strip()
            why = f" ({entry.why})" if entry.why else ""
            found.append((text.count("\n", 0, hit.start()), f"word: {entry.word} -> {entry.instead or 'say it in other words'}{why} | {around}"))
    return found


def size(text: str) -> int:
    return len("".join(text.split()))


def sentences(line: str) -> list[str]:
    return [part for part in re.split(r"(?<=[。．！？])|(?<=[.!?])(?=\s)", line) if part.strip()]


def heading_problems(text: str, headings: dict[str, str]) -> list[tuple[int, str]]:
    rows = [(number, line.strip()) for number, line in enumerate(text.split("\n")) if line.strip()]
    found = [(place, number, key) for place, (number, line) in enumerate(rows) for key in HEADINGS if line.startswith(headings[key])]
    out = []
    if not rows or not rows[0][1].startswith(headings["decide"]) or rows[0][1] == headings["decide"]:
        out.append((0, f"heading: the first line is `{headings['decide']}` with what to decide, in one sentence"))
    keys = [key for _, _, key in found]
    if "now" not in keys:
        out.append((0, f"heading: `{headings['now']}` is missing"))
    if keys != [key for key in HEADINGS if key in keys]:
        out.append((found[0][1], "heading: each heading once, in the order " + ", ".join(f"`{headings[key]}`" for key in HEADINGS)))
    for place, number, key in found:
        if key == "now" and (rows[place][1] != headings["now"] or not re.match(r"[-*・]", rows[place + 1][1] if place + 1 < len(rows) else "")):
            out.append((number, f"heading: `{headings['now']}` stands on a line of its own, with bullets below it"))
    return out


def language_of(path: Path, text: str) -> str:
    """The spec's language; before there is a spec.json, what the question looks like."""
    try:
        said = json.loads((path.resolve().parent.parent / "spec.json").read_text(encoding="utf-8-sig")).get("language")
    except (OSError, ValueError, AttributeError):
        said = None
    return said if isinstance(said, str) and said else "ja" if re.search(r"[ぁ-ヿ]", text) else "en"


def check_question(path: Path, settings: Settings) -> list[str]:
    text = read_file(path)
    data = mapping_in(text, str(path))
    language = language_of(path, text)
    wider = 1 if language.startswith("ja") else 2  # the limits fit Japanese
    asked: list[tuple[str, str, Text]] = []  # the field, its limit, its text
    for name in ASKED:
        value = data.get(name)
        if name != "choices":
            asked += [(name, name, value)] if isinstance(value, Text) else []
            continue
        for number, choice in enumerate(value if isinstance(value, list) else [], 1):
            said = choice.get("text") if isinstance(choice, dict) else choice
            if isinstance(said, Text):
                asked.append((f"choice {choice.get('id') or number}" if isinstance(choice, dict) else f"choice {number}", "choice", said))
    if not isinstance(data.get("question"), Text):
        raise Problem(f"{path}: no `question`")
    out: list[tuple[int, str, str]] = []
    for field, limit, value in asked:
        found = words_found(value, settings.words + settings.style_words)
        most = settings.limits.get(limit, 0) * wider
        if most and size(value) > most:
            found.append((0, f"length: {size(value)} characters, at most {most}"))
        longest = settings.limits["sentence"] * wider
        for number, line in enumerate(value.split("\n")):
            if field != "title":
                found += [(number, f"length: a sentence of {size(s)} characters, at most {longest} | {s.strip()[:20]}…") for s in sentences(line) if size(s) > longest]
        if field == "background" and language in settings.headings:
            found += heading_problems(value, settings.headings[language])
        out += [(value.lines[min(number, len(value.lines) - 1)] if value.lines else 1, field, said) for number, said in found]
    if not isinstance(data.get("background"), Text):
        out.append((1, "background", "heading: there is no background"))
    return [f"{path}:{line}: {field}: {said}" for line, field, said in sorted(out, key=lambda one: one[0])]


def check_document(path: Path, settings: Settings) -> list[str]:
    found = sorted(words_found(read_file(path), settings.words), key=lambda one: one[0])
    return [f"{path}:{number + 1}: {said}" for number, said in found]


# --- The command ---


def project_of(path: Path) -> Path:
    for folder in (path.resolve(), *path.resolve().parents):
        if folder.name == ".kiro":
            return folder.parent
    raise Problem(f"{path}: not inside the .kiro folder of a project")


def files_of(spec: Path, settings: Settings) -> list[Path]:
    files = [spec / name for name in settings.documents if (spec / name).is_file()]
    questions = [path for path in (spec / "qa").glob("Q-*") if QUESTION.fullmatch(path.name)]
    for path in sorted(questions, key=lambda one: int(re.findall(r"\d+", one.name)[0])):
        if mapping_in(read_file(path), str(path)).get("status") not in ("settled", "withdrawn"):
            files.append(path)
    return files


def main(asked: list[str]) -> int:
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[union-attr]
    if not asked or asked[0].startswith("-"):
        print(__doc__, file=sys.stderr if not asked else sys.stdout)
        return 0 if asked and asked[0] in ("-h", "--help") else 2
    known: dict[Path, Settings] = {}
    checked, found = 0, 0
    try:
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
    except Problem as problem:
        print(f"sdd_wording: the search could not be done. {problem}", file=sys.stderr)
        return 2
    if not checked:
        print("sdd_wording: there is no document and no unsettled question to search.", file=sys.stderr)
        return 2
    print(f"{found} candidate{'s' * (found != 1)} in {checked} file{'s' * (checked != 1)}.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
