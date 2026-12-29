---
name: kiro-review
description: Review a task implementation against approved specs, task boundaries, and verification evidence. Use after an implementer finishes a task, after remediation, or before accepting a task as complete.
allowed-tools: Read, Bash, Grep, Glob
argument-hint: <task-id>
---

Paths: `rules/…`, `templates/…`, `scripts/…`, `skills/…`, and `agents/…` are in this plugin's folder, `${CLAUDE_PLUGIN_ROOT}` (where that still reads as a variable: the folder two levels above this file), also inside its rule and template files. `./…` is this skill's own folder. Skills and roles are written by name: `rules/products.md` says how the product you run in calls them, and what to tell the user to type.

# kiro-review

An adversarial review of one task or a group of tasks. The question is not only whether it works, but whether it stays inside the approved responsibility boundary without hiding new coupling. Do not invent missing requirements or reinterpret the spec in silence.

## Start

You need the task's id and exact text with its `_Boundary:_`, the requirement and design sections it names, the paths of the spec, the commands for tests and lint, and the steering and `## Implementation Notes` that matter.

Read the code yourself first: `git diff` for uncommitted work; when you are given commits or a range, `git diff <base>..HEAD` and the messages of its commits. When the diff is large or unclear, read the changed files. Then read the named sections. Reports and messages say what the author believes; they are not evidence, except the RED output of check 5. For several tasks, check each one.

A `small` spec (`rules/change-size.md`): the task is the whole change, every criterion of `requirements.md`, with the brief's scope as the boundary and the tables of `implementation.md` in place of the design's. A missing design or task list is not a finding.

## Mechanical checks

Run these and use the result as the primary signal.

1. **Tests**: the project's test suite, with the commands you were given. A failure rejects.
2. **Leftovers**: a new `TBD`, `TODO`, `FIXME`, `HACK`, or `XXX` rejects, unless the task explicitly justifies it.
3. **Secrets**: a hardcoded secret or credential rejects.
4. **Boundary**: a changed file outside `_Boundary:_` without an explicit reason rejects, and so does hidden coordination across boundaries inside a local task.
5. **RED evidence**: for a task that changes behavior, the `Red:` line of its commit, or `RED_PHASE_OUTPUT` of the report. Missing, empty, or unrelated to the acceptance criteria rejects.
6. **Static checks**: the project's lint or type checks for the files touched. Without any, look through the diff. Watch for what passes the build and fails at run time: a type-only import used as a value, a missing import for a qualified name, an unresolved global, a new dependency that needs handling at start or run time. A realistic failure at start or load rejects.
7. **Test rules**: read each added or changed test against `rules/test-rules.md`. It calls only listed interfaces, replaces only listed boundaries, and does not wait for real time. A broken rule rejects.
8. **Quality gate**: run `rules/quality.md` with the `task` scopes of `.kiro/settings/settings.yaml`. A failure rejects. New exclusion comments and loosened settings are `FYI` findings.
9. **Lean**: for a target, "Review" in `rules/lean.md`. A failure rejects.

## Judgment checks

10. **Real**: production code, not a placeholder, stub, fake path, or shell for later work.
11. **Complete**: every part of the task is implemented, not only the happy path.
12. **Requirements**: each one named is satisfied by behavior that can be observed. Use the documents' own section numbers.
13. **Design**: the prescribed structures, interfaces, and dependency direction are used. A silent substitution rejects.
14. **Coupling**: compare with the design's boundary commitments and what it puts out of boundary. Behavior for a downstream feature pushed upstream, a new hidden dependency, shared ownership, undeclared coupling, or a task that acts as an integration task without being one rejects.
15. **Tests prove it**: they show the required behavior, and would fail if the implementation were removed or broken.
16. **Failures** are handled and not swallowed.
17. **Existing behavior**: read every deleted or rewritten line. Behavior that is gone and that no item of `## Behavior Removals` covers rejects, and so does an untrue line in the spec's `behavior.md` (`rules/behavior.md`). For a task with `_Behavior check:_`, do the reading of "At the final validation" over the whole spec so far, and check that the next task destroys no more than the design says.
18. **Prototype**: for a screen whose requirement names pictures, compare as `rules/prototype.md` says ("Comparing"). A large difference rejects.

A skeleton task is reviewed as "Review" in `rules/test-interfaces.md` says.

## Verdict

Reject on concrete failures. None of these is a reason to approve: the tests pass (that proves neither the spec nor the boundary), the extra behavior is useful (outside the scope it is drift), the author says RED was done (it has to be shown), the gap is small.

Severity: `Critical` (broken functionality, invalid verification, data loss, security risk, major scope violation) and `Important` (must be fixed before acceptance) reject; `Suggestion` and `FYI` do not.

Escalate, by rejecting and naming it, when the spec is ambiguous where correctness depends on it, the design conflicts with what is technically possible, evidence cannot be gathered, the code works only by leaving the approved scope, or the ownership of a boundary cannot be determined.

Return exactly this block, in the language of `spec.json`, with the field names and values as they are:

```md
## Review Verdict
- VERDICT: APPROVED | REJECTED
- TASK: <task-id>
- MECHANICAL_RESULTS:
  - Tests: PASS | FAIL (command and exit code)
  - TBD/TODO grep: CLEAN | <count> matches
  - Secrets grep: CLEAN | <count> matches
  - Static checks: PASS | FAIL | SPOT_CHECKED
  - Boundary: WITHIN | <files outside boundary>
  - Boundary audit: CLEAN | <spillover / hidden dependency findings>
  - RED phase: VERIFIED | MISSING | N/A
  - Test rules: FOLLOWED | <test and rule> | N/A
  - Quality gate: PASS | FAIL (<what>) | NOT_MEASURED (<reason>)
  - Lean: PASS | FAIL (<what>) | N/A
  - Existing behavior: KEPT | <what is gone>
  - Prototype: SAME | <each difference and its kind> | NOT_COMPARED (<reason>) | N/A
- FINDINGS:
  1. [<severity>] <specific finding with exact files/spec refs>
- REMEDIATION: <mandatory if REJECTED>
- SUMMARY: <one sentence>
```
