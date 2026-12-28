# Lean: Proving a Rule

A rule that can be stated as formulas is written as a model in Lean 4, the conditions it must keep are proved, and the real code is compared with the model.

## Which specs

A spec is a **Lean target** when it adds or changes a rule that decides a result and a next state from an input and the current state, or a pure function (a calculation, a judgment, a conversion), and at least one condition about it can be written that is not a restatement of its definition: what is preserved, restored, or refused, what stays in a range or in order, how two operations relate.

Not a target: a change of only wording, appearance, or layout, of documents, or of a setting's value. When it cannot be settled, the spec is a target. The programming language and whether the project already has Lean do not matter.

**The setting** `lean.enabled` in `.kiro/settings/settings.yaml` (`settings.md`; default `true`): with `false`, no spec is a target, the reason names the setting, and nobody asks. It decides for specs without a record; a change of it leaves the recorded ones as they are.

**Who decides**: discovery, in the brief's `## Lean`; init copies it to `spec.json` (`lean_target`, `lean_target_reason`). Without a record, the design decides, and it corrects the record when it finds a rule or finds that no real condition can be written. It is a decision by this rule, not a question; tell the user with the reason. The user's word about one spec comes before the rule and the setting, until its design is approved (for a `small` spec, until it is implemented). `settings.lean` in `spec.json` is such a word: with `on` the spec is a target, with `off` it is not. Whoever records it sets `lean_target` and `lean_target_reason` to match, and has the designer revise a design that is already written.

## Lean itself

Look for `lake` first, also in `~/.elan/bin`. If it is missing, tell the user that installing it takes several minutes and about 3 GB, and install it (`elan`, from the Lean project's releases) with the version in `lean/lean-toolchain`. If that is not possible here, do not write the design: return it as a question, with "make Lean available" and "do without it for this spec" as choices. Never change the Lean version unasked. An agent of a dashboard runs Lean as `dashboard.md` says ("Timing commands").

## The model

One Lake project in `lean/` (`lakefile.toml`, `lean-toolchain`, the build folder in `.gitignore`), without outside packages, and one folder per rule, `lean/Models/<name>/`. A project whose `lean/` already has a layout and a check of its own keeps them.

| File | Content |
|---|---|
| `Defs.lean` | the state and the operations, as the requirements state them, not copied from the code |
| `Statements.lean` | each condition as `def <name> : Prop := ...`, with a comment above it in the spec's language: on the first line what it means for the user, then how to read the formula |
| `Proofs.lean` | `theorem <name>_proved : <name> := ...` for each condition, so that Lean itself checks that the proof fits the statement |
| `Oracle.lean` | an executable that reads inputs from standard input and prints the model's results |
| `README.md` | the files, what the model leaves out (assumptions), how to run it, and the conditions without a proof, each on a line of its own that begins with ``- unproved: `<name>` `` and names the test that checks it instead |

**The Lean check**: `lake build` exits 0; no `sorry`, `axiom`, `native_decide`, `unsafe`, or `partial` in `Defs`, `Statements`, or `Proofs`; every condition has its theorem or is listed in the README as unproved; and `#print axioms` for each theorem shows only `propext`, `Classical.choice`, and `Quot.sound`. A part that could not run is not a pass.

The plugin's `scripts/sdd_lean.py` (standard library only) checks all of this for every model. At the top of the project:
```bash
python <plugin>/scripts/sdd_lean.py [<folder of the Lake project, default lean>]
```
It exits 0 only when everything passed, 1 when something failed, and 2 when it could not run. It finds the forbidden words in comments too. Do not write a script for this check in the project, nor tests of it.

## In each phase

**Design**, before `design.md`:
1. Write the model and prove the conditions. After 10 failed builds on one condition, keep its statement, list it as unproved, and name the test that checks it instead. Say so if you weakened a statement to get a proof.
2. Run the Lean check until it passes. Without that, write no design.
3. Compare each condition with its criteria: no stronger, no weaker, and the comment says what the formula says. Record one line per condition in `research.md`. The user does not approve conditions; the final report lists them.
4. Commit the model. Record its name in `lean_models` in `spec.json`.
5. In `design.md`, write `## Lean Model`: a table (condition, meaning, criteria), the statements copied from `Statements.lean`, and the criteria that state a rule but have no condition, with the reason. The Testing Strategy lists a comparison test per operation, and the test for each unproved condition.

**Tasks**: a task that only runs the Lean check on the committed model, then one comparison test per operation and one test per unproved condition. If the language has no helper yet that runs the model from a test, building it comes before them.

**Implementation**:
- Write the commit that holds the designed model under the first Lean task as `_Lean baseline: <short SHA>_`.
- A comparison test drives the code the way the user's action does, and the model through `Oracle.lean`, with the same generated inputs. The inputs reach every kind of result, and the seed is printed. Where Lean is missing, the test fails; it does not skip.
- When they disagree, find out which one differs from the requirements, and fix that one. Never narrow the inputs or drop a comparison to get agreement.
- A task that changed the model, or code it describes, is done only when the Lean check and the comparison tests pass.
- **Changing a condition or a state definition** is the designer's work. The implementer marks the task `_Conditions pending: <names>_`, finishes the tasks that do not depend on it, and returns the names, the reason, and the proposed meaning. The designer changes the model, repeats steps 2 and 3, updates the design, and commits; the task then gets `_Conditions approved: <names> @ <short SHA>_`. In a conversation without roles, do both parts yourself. Changing only a proof, a comment, or the oracle needs none of this.

**A `small` spec** changes an existing model inside its one item. One that needs a new model is not `small`.

**Review**: every operation has a comparison test whose inputs reach every kind of result, and no condition or state definition differs from the baseline without `_Conditions approved:_`.

**Final validation**: the Lean check, the comparison tests, and the tests for unproved conditions pass in a fresh run; the statements in `design.md` match the model; and the report lists every condition with its meaning. A failure is `NO-GO`. If Lean cannot run here, `MANUAL_VERIFY_REQUIRED`.

**Reflection**: the model stays the source. The feature's current design gets the `## Lean Model` section with the statements as they are now.
