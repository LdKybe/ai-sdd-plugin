# Quality Gate: Coverage, Mutation Testing, Function Size

`.kiro/settings/settings.yaml` sets the scopes and limits, and `targets` in the commands of `tech.md` how to measure (`settings.md`). `kiro-review` measures with the `task` scopes, `kiro-validate-impl` with the `final` ones. Function size and exclusion comments are checked at both.

The result comes from a command that ran, not from an impression. Whoever measures does not decide that a failure is acceptable. What could not be measured is never a pass: it fails, with the reason and what would make it measurable.

## Range

- **Task**: the review's range. **Final**: from `baseline_start` in `spec.json` to `HEAD`; when the default branch was merged in after that, from the merge base with it.
- `diff`: for coverage the added and changed lines, for mutation every function the change touched, as a whole. `all`: every source file of the target. `none`: not measured now.
- Tests and documents are not source files.

Work in a copy outside the repository (`git worktree add --detach` or a plain copy) and remove it afterwards.

## Which tool

In this order: the target's command (`targets`); the project's own tool; what the language brings along (for example `node --test --experimental-test-coverage`, `go test -cover`, Python's `trace`); for coverage and function size only, a throwaway script. Mutation testing has its own order below. Say which was used. An agent of a dashboard runs it, and the mutation testing, as `dashboard.md` says ("Timing commands"). Add a dependency to the project only with the user's word.

## Coverage

Lines the tests ran out of lines that can run. Below `threshold` fails; name the missed lines. Code that only a browser or a device runs is measured there if the browser tests can report it. Otherwise list it as not measured, with the check that exercises it. A file missing from the report counts as not measured, not as covered.

## Mutation testing

Shows whether the tests would notice a mistake. The breaks are made by a tool, never by a script written for the occasion: two people who measure the same code must get the same list.

- The target's `mutation` command, or the project's own mutation tool: use it.
- Python with neither: the plugin's `scripts/sdd_mutate.py` (standard library only). At the top of the project:
  ```bash
  python <plugin>/scripts/sdd_mutate.py --tests "<the project's test command>" [--base <start of the range>] <source files>
  ```
  `--base` is the `diff` scope: it breaks every function and module-level statement the change touched, as a whole. It works in a copy of its own, prints the breaks no test noticed as JSON, and exits 0 only when there is none. `python sdd_mutate.py -h` says the rest.
- Another language with neither: mutation is **not measured**, which fails, with the tool that would measure it (for example StrykerJS). Have the user add it or turn the measurement off.

What the tool breaks, one at a time: a condition always true and always false; `<` and `<=`, equal and not equal, "and" and "or" swapped; an arithmetic operator replaced; a constant moved by one, and a limit (the other side of a comparison, an argument of `range`) moved by one; a function that returns at once, returns its input, or returns nothing; a statement with an effect deleted; an `else` branch or one entry of a list or a table removed. For a screen, the project's tool has to cover event handlers, guards such as `preventDefault`, and the style rules a criterion depends on.

A break that keeps the code from loading does not count. A run that hangs counts as noticed. Do not add breaks of your own to the count, and do not leave any of the tool's out. Look at each break no test noticed:

- **equivalent**: no input through a test interface can show a difference, in any setting the requirements or the design name (an environment variable or an interpreter setting the design gives as the reason for the code is such a setting). Say why in one sentence. What only an import nobody is promised shows (`__all__`, a `__main__` guard that is true on import) is equivalent.
- **survivor**: everything else, and every case of doubt. One survivor fails the gate.

## Function size

Cyclomatic complexity, statements, arguments, and nesting depth of each function the change touched. Over a limit fails. With `rules.function_size_tool: true`, a linter or a script that parses the code measures it. With `false`, reading is enough.

## Exclusion comments and loosened settings

- A comment the change adds that takes code out of a measurement (`pragma: no cover`, `noqa`, `Stryker disable`, `eslint-disable`, ...) needs a reason a reader can check, in the same comment or on the line above (`reason: ...`). Without one it fails. With `rules.lint_suppression: true`, comments that silence the size rules count too.
- With `rules.loosened_settings: true`, compare the settings and targets that count now (`settings.md`) with those at the start of the range and list what became weaker: a scope, a threshold, a limit, a rule, a target. A key that only moved to its new file is not weaker.

## When it fails

Fix the change, not the gate:

- coverage: tests that run the missed lines, through the listed test interfaces
- a survivor: a test that fails for that break, or simpler code without the part nobody can observe
- function size: split by responsibility, not to get under the number
- not measured: make the tool run, or have the user decide to turn the measurement off

## Report

Per target: the tool, the scope, and the numbers (coverage; breaks, noticed, equivalent with reasons, survivors with file, line, and break; functions over a limit). Then every new exclusion comment with its reason, and every loosened setting as `<key>: <old> -> <new>`.
