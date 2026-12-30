#!/usr/bin/env python3
"""Mutation testing for Python sources, the same every time. Standard library only.

    sdd_mutate.py --tests "<command>" [--base <commit>] [--timeout 120] [--load "<command>"] <source file>...

Run it at the top of the project. It copies the project to a temporary folder, makes one break at a time
in the copy (the breaks of rules/quality.md, in a fixed order), and runs the tests there. A break is
noticed when the tests fail or do not end in time. With `--base`, only the functions and module-level
statements that changed since that commit are broken, each as a whole; without it, every one in the files.

Prints one JSON object: the counts, and every break the tests did not notice (file, line, what changed).
Exit code: 0 when no break went unnoticed, 1 when some did, 2 when it could not measure.
Whether an unnoticed break is equivalent is for the reader to say, as rules/quality.md defines it.
"""

from __future__ import annotations

import argparse
import ast
import copy
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Callable, Iterator

SKIP = shutil.ignore_patterns(".git", "__pycache__", "node_modules", ".venv", "venv", ".lake", "*.pyc")
COMPARE = {ast.Lt: ast.LtE, ast.LtE: ast.Lt, ast.Gt: ast.GtE, ast.GtE: ast.Gt, ast.Eq: ast.NotEq, ast.NotEq: ast.Eq,
           ast.Is: ast.IsNot, ast.IsNot: ast.Is, ast.In: ast.NotIn, ast.NotIn: ast.In}  # fmt: skip
ARITHMETIC = {ast.Add: ast.Sub, ast.Sub: ast.Add, ast.Mult: ast.FloorDiv, ast.Div: ast.Mult, ast.FloorDiv: ast.Mult,
              ast.Mod: ast.Mult, ast.Pow: ast.Mult}  # fmt: skip
Break = tuple[int, str, Callable[[], None]]  # the line, what it does, and the change itself


def skip(folder: str, names: list[str]) -> set[str]:
    """What the copy leaves out: also the sign-ins and records of the agents, which are kept beside the specs."""
    return SKIP(folder, names) | ({"agents", "logins"} & set(names) if Path(folder).name == ".sdd" else set())


def is_docstring(parent: ast.AST, node: ast.AST) -> bool:
    body = getattr(parent, "body", None)
    return (
        isinstance(body, list) and body and body[0] is node and isinstance(node, ast.Expr)
        and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str)
        and isinstance(parent, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
    )  # fmt: skip


def moved(node: ast.expr, by: int) -> ast.expr:
    return ast.BinOp(left=node, op=ast.Add() if by > 0 else ast.Sub(), right=ast.Constant(value=1))


def text(node: ast.AST) -> str:
    return ast.unparse(node).splitlines()[0][:60]


def replace_in(parent: ast.AST, field: str, index: int | None, new: Any) -> None:
    if index is None:
        setattr(parent, field, new)
    else:
        getattr(parent, field)[index] = new


def breaks(unit: ast.AST) -> Iterator[Break]:
    """Every break of one function or one module-level statement, in the order of the source."""
    places: list[tuple[ast.AST, str, int | None, ast.AST]] = []

    def walk(parent: ast.AST) -> None:
        for field, value in ast.iter_fields(parent):
            for index, child in enumerate(value) if isinstance(value, list) else [(None, value)]:
                if isinstance(child, ast.AST) and not is_docstring(parent, child):
                    places.append((parent, field, index, child))
                    walk(child)

    places.append((ast.Module(body=[unit], type_ignores=[]), "body", 0, unit))
    walk(unit)
    for parent, field, index, node in places:
        line = getattr(node, "lineno", getattr(parent, "lineno", 0))

        def put(new: Any, parent: ast.AST = parent, field: str = field, index: int | None = index) -> Callable[[], None]:
            return lambda: replace_in(parent, field, index, new)

        def change(name: str, value: Any, node: ast.AST = node) -> Callable[[], None]:
            return lambda: setattr(node, name, value)

        if field == "test" and isinstance(parent, (ast.If, ast.While, ast.IfExp)):
            yield line, f"condition `{text(node)}` always true", put(ast.Constant(value=True))
            yield line, f"condition `{text(node)}` always false", put(ast.Constant(value=False))
        if isinstance(node, ast.Compare):
            for at, op in enumerate(node.ops):
                if type(op) in COMPARE:
                    new = [*node.ops[:at], COMPARE[type(op)](), *node.ops[at + 1 :]]
                    yield line, f"`{text(node)}`: comparison {at + 1} swapped", change("ops", new)
            for at, side in enumerate(node.comparators):
                if not isinstance(side, ast.Constant):
                    for by in (1, -1):
                        new = [*node.comparators[:at], moved(side, by), *node.comparators[at + 1 :]]
                        yield line, f"`{text(node)}`: limit `{text(side)}` moved by {by:+d}", change("comparators", new)
        if isinstance(node, ast.BoolOp):
            other = ast.Or() if isinstance(node.op, ast.And) else ast.And()
            yield line, f"`{text(node)}`: and/or swapped", change("op", other)
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
            yield line, f"`{text(node)}`: not removed", put(node.operand)
        if isinstance(node, (ast.BinOp, ast.AugAssign)) and type(node.op) in ARITHMETIC:
            yield line, f"`{text(node)}`: operator replaced", change("op", ARITHMETIC[type(node.op)]())
        if isinstance(node, ast.Constant) and not is_docstring(parent, node):
            if isinstance(node.value, bool):
                yield line, f"`{node.value}` flipped", put(ast.Constant(value=not node.value))
            elif isinstance(node.value, (int, float)):
                for by in (1, -1):
                    yield line, f"constant `{node.value}` moved by {by:+d}", put(ast.Constant(value=node.value + by))
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "range":
            for at, arg in enumerate(node.args):
                if not isinstance(arg, ast.Constant):
                    for by in (1, -1):
                        new = [*node.args[:at], moved(arg, by), *node.args[at + 1 :]]
                        yield line, f"`{text(node)}`: limit `{text(arg)}` moved by {by:+d}", change("args", new)
        if isinstance(node, ast.Return) and node.value is not None:
            if not (isinstance(node.value, ast.Constant) and node.value.value is None):
                yield line, f"`{text(node)}`: returns nothing", change("value", ast.Constant(value=None))
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node is unit:
            generator = any(isinstance(inner, (ast.Yield, ast.YieldFrom)) for inner in ast.walk(node))
            first = 1 if is_docstring(node, node.body[0]) else 0
            if not generator and len(node.body) > first:
                early = ast.Return(value=ast.Constant(value=None))
                yield line, f"`{node.name}` returns at once", change("body", [*node.body[:first], early])
                names = [arg.arg for arg in node.args.args if arg.arg not in ("self", "cls")]
                if names:
                    back = ast.Return(value=ast.Name(id=names[0], ctx=ast.Load()))
                    yield line, f"`{node.name}` returns its input `{names[0]}` unchanged", change("body", [*node.body[:first], back])
        if isinstance(index, int) and field in ("body", "orelse", "finalbody") and node is not unit:
            if isinstance(node, (ast.Expr, ast.Assign, ast.AugAssign, ast.AnnAssign, ast.Raise, ast.Delete)):
                yield line, f"statement `{text(node)}` deleted", put(ast.Pass())
        if isinstance(node, ast.If) and node.orelse:
            yield line, f"`if {text(node.test)}`: else branch removed", change("orelse", [])
        if isinstance(node, (ast.List, ast.Set, ast.Tuple)) and isinstance(getattr(node, "ctx", ast.Load()), ast.Load):
            for at in range(len(node.elts)):
                if len(node.elts) > 1 or not isinstance(node, ast.Tuple):
                    new = [*node.elts[:at], *node.elts[at + 1 :]]
                    yield line, f"entry {at + 1} of `{text(node)}` removed", change("elts", new)
        if isinstance(node, ast.Dict):
            for at in range(len(node.keys)):
                def drop(at: int = at, node: ast.Dict = node) -> None:
                    del node.keys[at], node.values[at]

                yield line, f"entry {at + 1} of `{text(node)}` removed", drop


def units(tree: ast.Module, changed: set[int] | None) -> list[ast.AST]:
    """Functions (each as a whole) and module-level statements; with `changed`, only those that hold a changed line."""
    found: list[ast.AST] = []

    def collect(body: list[ast.stmt], owner: ast.AST) -> None:
        for node in body:
            if is_docstring(owner, node) or isinstance(node, (ast.Import, ast.ImportFrom)):
                continue
            if isinstance(node, ast.ClassDef):
                collect(node.body, node)
            else:
                found.append(node)

    collect(tree.body, tree)
    if changed is None:
        return found
    return [node for node in found if changed & set(range(node.lineno, (node.end_lineno or node.lineno) + 1))]


def changed_lines(base: str, file: str) -> set[int]:
    diff = subprocess.run(["git", "diff", "-U0", base, "--", file], capture_output=True, text=True, check=True).stdout  # noqa: S603, S607
    lines: set[int] = set()
    for line in diff.splitlines():
        if line.startswith("@@"):
            start, _, count = line.split("+")[1].split(" ")[0].partition(",")
            lines |= set(range(int(start), int(start) + int(count or 1)))
    return lines


def passes(command: str, folder: Path, timeout: int) -> bool | None:
    """True when the command exits 0, False when it fails, None when it does not end in time."""
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
    try:
        done = subprocess.run(command, shell=True, cwd=folder, env=env, capture_output=True, timeout=timeout, check=False)  # noqa: S602
    except subprocess.TimeoutExpired:
        return None
    return done.returncode == 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("files", nargs="+", help="Python source files, from the top of the project")
    parser.add_argument("--tests", required=True, help="the command that runs the tests; exit 0 means passed")
    parser.add_argument("--base", help="break only what changed since this commit (the diff scope)")
    parser.add_argument("--timeout", type=int, default=120, help="seconds for one run of the tests")
    parser.add_argument("--load", help="a command that exits 0 when the code loads; a break that fails it does not count")
    args = parser.parse_args()

    with tempfile.TemporaryDirectory(prefix="sdd-mutate-") as scratch:
        work = Path(scratch) / "copy"
        shutil.copytree(".", work, ignore=skip, symlinks=True)
        if passes(args.tests, work, args.timeout) is not True:
            print(json.dumps({"error": "the tests do not pass on the unbroken code, or do not end in time"}))
            return 2
        result: dict[str, Any] = {"tool": "sdd_mutate.py", "scope": f"diff from {args.base}" if args.base else "all",
                                  "breaks": 0, "noticed": 0, "not_loading": 0, "unnoticed": []}  # fmt: skip
        for file in sorted(args.files):
            source = (work / file).read_text(encoding="utf-8")
            changed = changed_lines(args.base, file) if args.base else None
            count = len(units(ast.parse(source), changed))
            for at in range(count):
                total = sum(1 for _ in breaks(units(ast.parse(source), changed)[at]))
                for number in range(total):
                    tree = ast.parse(source)
                    unit = units(tree, changed)[at]
                    line, what, apply = list(breaks(unit))[number]
                    apply()
                    try:
                        broken = ast.unparse(ast.fix_missing_locations(copy.deepcopy(tree)))
                    except Exception:  # noqa: BLE001, S112  a break that cannot be written as code is no break
                        continue
                    if broken == ast.unparse(ast.parse(source)):
                        continue
                    (work / file).write_text(broken + "\n", encoding="utf-8")
                    try:
                        if args.load and passes(args.load, work, args.timeout) is False:
                            result["not_loading"] += 1
                            continue
                        result["breaks"] += 1
                        if passes(args.tests, work, args.timeout) is True:
                            name = getattr(unit, "name", "module level")
                            result["unnoticed"].append({"file": file, "line": line, "in": name, "break": what})
                        else:
                            result["noticed"] += 1
                    finally:
                        (work / file).write_text(source, encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 1 if result["unnoticed"] else 0


if __name__ == "__main__":
    sys.exit(main())
