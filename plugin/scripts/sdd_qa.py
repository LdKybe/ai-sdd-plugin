#!/usr/bin/env python3
"""The index of a spec's QA record. Standard library only.

    sdd_qa.py index <spec folder>     # write <spec folder>/qa/index.md from the question files
    sdd_qa.py check <spec folder>     # exit 1 when index.md is not what the question files give

`qa/index.md` lists every question of the spec in one line each: its number, its status, what was
decided (while it is undecided: what is being decided), and what the decision changed. It is what an
agent reads to know the decisions; a question's file is opened only when its reasons are needed.

The index is never written by hand: it is made from `Q-<number>.yaml` (`id`, `title`, `status`,
`conclusion`, `affects`, `changed_by`), so it cannot say something else than the files.
"""

import re
import sys
from pathlib import Path

FIELDS = ("id", "title", "status", "conclusion", "affects", "changed_by")
NUMBER = re.compile(r"Q-(\d+)\.ya?ml$")
TOP = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*):(?:[ \t]+(.*))?$")
NOTE = "<!-- Made by sdd_qa.py from the question files. Do not edit: change the question's file and run it again. -->"


def scalar(text: str) -> str:
    """The value of a one-line YAML scalar: quotes taken off, a trailing comment dropped."""
    text = text.strip()
    if text[:1] == "'":
        end = re.match(r"'((?:[^']|'')*)'", text)
        return end.group(1).replace("''", "'") if end else text.strip("'")
    if text[:1] == '"':
        end = re.match(r'"((?:[^"\\]|\\.)*)"', text)
        return re.sub(r"\\(.)", r"\1", end.group(1)) if end else text.strip('"')
    return re.sub(r"\s+#.*$", "", text).strip()


def fields(text: str) -> dict[str, str]:
    """The top-level text fields of a question file: one-line values and block scalars (`|`, `>`)."""
    found: dict[str, str] = {}
    lines = text.splitlines()
    at = 0
    while at < len(lines):
        top = TOP.match(lines[at])
        at += 1
        if not top or top.group(1) not in FIELDS:
            continue
        name, value = top.group(1), (top.group(2) or "").strip()
        if value[:1] in ("|", ">"):
            block = []
            while at < len(lines) and (not lines[at].strip() or lines[at][:1] in (" ", "\t")):
                block.append(lines[at].strip())
                at += 1
            value = " ".join(part for part in block if part)
        else:
            value = scalar(value)
        found[name] = "" if value in ("~", "null", "[]") else value
    return found


def cell(text: str) -> str:
    return " ".join(text.split()).replace("|", "\\|")


def index(spec: Path) -> str:
    """The text of `qa/index.md` for the spec in `spec`."""
    files = sorted((f for f in (spec / "qa").glob("Q-*.y*ml") if NUMBER.search(f.name)), key=lambda f: int(NUMBER.search(f.name).group(1)))  # type: ignore[union-attr]
    rows = []
    for file in files:
        data = fields(file.read_text(encoding="utf-8"))
        status = data.get("status") or "open"
        decided = data.get("conclusion") if status in ("settled", "withdrawn") else ""
        said = decided or data.get("title") or ""
        if data.get("changed_by"):
            said = f"{said} (changed by {data['changed_by']})"
        rows.append(f"| {cell(data.get('id') or file.stem)} | {status} | {cell(said)} | {cell(data.get('affects') or '')} |")
    head = [f"# QA index: {spec.name}", "", NOTE, "", "| Question | Status | Decision, or what is being decided | Affects |", "|---|---|---|---|"]
    return "\n".join(head + rows) + "\n"


def main() -> None:
    if len(sys.argv) != 3 or sys.argv[1] not in ("index", "check"):
        sys.exit("usage: sdd_qa.py index|check <spec folder>")
    spec = Path(sys.argv[2])
    if not spec.is_dir():
        sys.exit(f"No such spec folder: {spec}")
    target, text = spec / "qa" / "index.md", index(spec)
    if sys.argv[1] == "index":
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8", newline="\n")
        return print(f"Wrote {target} ({text.count(chr(10)) - 6} questions).")
    try:
        same = target.read_text(encoding="utf-8").replace("\r\n", "\n") == text
    except OSError:
        same = False
    if not same:
        sys.exit(f"{target} is not what the question files give. Run: sdd_qa.py index {spec}")
    print(f"{target} matches the question files.")


if __name__ == "__main__":
    main()
