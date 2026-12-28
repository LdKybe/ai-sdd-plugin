#!/usr/bin/env python3
"""The Lean check of rules/lean.md, in one command. Standard library only.

    sdd_lean.py [<folder of the Lake project>]     # default: lean

Checks every model in `<folder>/Models/`:
- `lake build` succeeds, and builds the model's statements and proofs;
- `Defs.lean`, `Statements.lean`, and `Proofs.lean` hold no forbidden word (comments count too);
- every condition (`def <name> : Prop` in `Statements.lean`) has in `Proofs.lean` a theorem
  `<name>_proved` that states exactly that condition, or the model's `README.md` lists it on a line
  of its own as ``- unproved: `<name>` ``;
- the theorems rest on no axiom but the permitted ones.
Lean itself is asked for the conditions, the theorems, and the axioms; they are not guessed from the text.

Exit code: 0 when everything passed, 1 when something failed, 2 when the check could not run.
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

FILES = ("Defs.lean", "Statements.lean", "Proofs.lean")
FORBIDDEN = re.compile(r"\b(sorry|axiom|native_decide|unsafe|partial)\b")
PERMITTED = {"propext", "Classical.choice", "Quot.sound"}
UNPROVED = re.compile(r"^\s*[-*]\s*unproved:\s*`([^`]+)`", re.IGNORECASE | re.MULTILINE)
SHOWN = 60  # lines of Lean's output shown for a failure

# Prints one line per definition in Statements.lean that is a proposition: CONDITION, its name, the
# theorem that proves it (or nothing), and the axioms that theorem rests on; or HELPER and its name when it
# takes arguments, and so is not a condition.
ASK = """import Lean
import Models.«MODEL».Statements
import Models.«MODEL».Proofs
open Lean Elab Command

def sddNames (env : Environment) (module : Name) : Array Name :=
  match env.getModuleIdx? module with
  | some i => env.header.moduleData[i.toNat]!.constNames
  | none => #[]

partial def sddIsPropFamily : Expr → Bool
  | .forallE _ _ body _ => sddIsPropFamily body
  | type => type.isProp

#eval show CommandElabM Unit from do
  let env ← getEnv
  let shown (n : Name) : String := (privateToUserName n).toString (escape := false)
  let theorems := (sddNames env `Models.«MODEL».Proofs).filterMap fun n =>
    match env.find? n with
    | some (.thmInfo t) => some t
    | _ => none
  for name in sddNames env `Models.«MODEL».Statements do
    let some (.defnInfo d) := env.find? name | continue
    if d.type.isProp then
      let last := (privateToUserName name).getString!
      let proof := theorems.find? fun t =>
        t.type.isConstOf name && (privateToUserName t.name).getString! == last ++ "_proved"
      match proof with
      | some t =>
        let axioms ← collectAxioms t.name
        let listed := ",".intercalate (axioms.toList.map toString)
        IO.println s!"SDD|CONDITION|{shown name}|{shown t.name}|{listed}|"
      | none => IO.println s!"SDD|CONDITION|{shown name}|||"
    else if sddIsPropFamily d.type && !name.isInternal then
      IO.println s!"SDD|HELPER|{shown name}|||"
  IO.println "SDD|END||||"
"""


def find_lake() -> str | None:
    return shutil.which("lake") or shutil.which("lake", path=str(Path.home() / ".elan" / "bin"))


def run(command: list[str], folder: Path, stdin: str = "") -> tuple[int, str]:
    done = subprocess.run(command, cwd=folder, input=stdin, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                          text=True, encoding="utf-8", errors="replace")  # fmt: skip
    return done.returncode, done.stdout


def excerpt(output: str) -> str:
    """The output from its first error on."""
    lines = output.rstrip().splitlines()
    start = next((at for at, line in enumerate(lines) if re.search(r"(^|: )error\b", line)), 0)
    return "\n".join("    " + line for line in lines[start : start + SHOWN])


def forbidden_words(model: Path) -> list[str]:
    problems = []
    for file in FILES:
        if not (model / file).is_file():
            problems.append(f"{file} is missing")
            continue
        for number, line in enumerate((model / file).read_text(encoding="utf-8").splitlines(), 1):
            problems += [f"{file}:{number}: forbidden word `{word}`" for word in FORBIDDEN.findall(line)]
    return problems


def listed_unproved(model: Path) -> set[str]:
    readme = model / "README.md"
    return set(UNPROVED.findall(readme.read_text(encoding="utf-8"))) if readme.is_file() else set()


def check_conditions(lake: str, folder: Path, model: Path) -> list[str]:
    """Asks Lean for the conditions of one built model, prints them, and returns what is wrong."""
    code, output = run([lake, "env", "lean", "--stdin"], folder, ASK.replace("MODEL", model.name))
    rows = [line.split("|")[1:5] for line in re.findall(r"SDD\|.*\|", output)]
    if code != 0 or ["END", "", "", ""] not in rows:
        return [f"Lean could not read the conditions:\n{excerpt(output)}"]
    conditions = sorted(row[1:] for row in rows if row[0] == "CONDITION")
    unproved, problems, known = listed_unproved(model), [], set()
    for name, proof, axioms in conditions:
        names = {name, name.rsplit(".", 1)[-1]}
        known |= names
        used = {axiom for axiom in axioms.split(",") if axiom}
        if proof:
            print(f"  proved    {name} (axioms: {', '.join(sorted(used)) or 'none'})")
            if used - PERMITTED:
                problems.append(f"{proof} rests on an axiom that is not permitted: {', '.join(sorted(used - PERMITTED))}")
            if names & unproved:
                print(f"            README.md still lists {name} as unproved")
        elif names & unproved:
            print(f"  unproved  {name} (listed in README.md)")
        else:
            print(f"  no proof  {name}")
            last = name.rsplit(".", 1)[-1]
            problems.append(f"{name} has no theorem `{last}_proved : {last}` in Proofs.lean, "
                            f"and README.md has no line \"- unproved: `{last}`\"")  # fmt: skip
    helpers = sorted(row[1] for row in rows if row[0] == "HELPER")
    if helpers:
        print(f"  not conditions, because they take arguments: {', '.join(helpers)}")
    if unproved - known:
        print(f"  README.md lists as unproved, but there is no such condition: {', '.join(sorted(unproved - known))}")
    if not conditions:
        problems.append("Statements.lean has no condition (`def <name> : Prop := ...`)")
    return problems


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder", nargs="?", default="lean", type=Path, help="the folder of the Lake project")
    folder = parser.parse_args().folder

    models = sorted(path for path in (folder / "Models").glob("*") if path.is_dir())
    if not models:
        print(f"NOT RUN: there is no model in {folder / 'Models'}")
        return 2
    lake = find_lake()
    if lake is None:
        print("NOT RUN: `lake` is neither on the PATH nor in ~/.elan/bin (rules/lean.md, \"Lean itself\")")
        return 2

    problems = [f"{model.name}: {problem}" for model in models for problem in forbidden_words(model)]
    # The default targets may leave a model out, and its old build would then be read: build each by name too.
    modules = [f"Models.{model.name}.{part}" for model in models for part in ("Statements", "Proofs")]
    for command in ([lake, "build"], [lake, "build", *modules]):
        code, output = run(command, folder)
        if code != 0:
            problems.append(f"`{' '.join(['lake', *command[1:]])}` failed:\n{excerpt(output)}")
            break
    else:
        for model in models:
            print(f"{model.name}:")
            problems += [f"{model.name}: {problem}" for problem in check_conditions(lake, folder, model)]

    for problem in problems:
        print(f"FAILED: {problem}")
    if problems:
        return 1
    print(f"PASSED: the Lean check of {len(models)} model(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
