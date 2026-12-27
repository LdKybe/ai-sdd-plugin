---
name: kiro-review
description: Review finished tasks against the approved spec, their boundary, and fresh evidence, and return APPROVED or REJECTED. Use after a task is implemented or fixed.
argument-hint: <feature> <task-id>
---

Paths: `${CLAUDE_PLUGIN_ROOT}` is this plugin's folder. Inside its rule and template files, `rules/…`, `templates/…`, and `scripts/…` mean the folders of the same names in it.

# kiro-review

An adversarial review of one task or a group of tasks. The question is not only whether it works, but whether it stays inside its boundary and is what the spec asked for. Review against the spec as approved: do not add requirements and do not reinterpret it.

## Start

Read the diff of the range yourself (`git diff <base>..HEAD`, `git show <commit>`; without a range, the working tree), then the requirement and design sections the tasks name. Reports and commit messages say what the author believes. Check them.

For a `small` spec, the task is the whole change: every criterion of `requirements.md`, with the brief's scope as the boundary and the tables in `implementation.md` in place of the design's. A missing design or task list is not a finding.

## Mechanical checks

Run these and use the result.

1. **Tests**: the project's test suite. A failure rejects.
2. **Static checks**: the project's lint and type checks for the files touched. Without any, look through the diff for what would fail at load time.
3. **Leftovers**: new `TODO`, `TBD`, `FIXME`, `HACK`, `XXX`, and hardcoded secrets.
4. **Boundary**: every changed file lies inside `_Boundary:_`, or the reason is stated.
5. **RED evidence**: each behavior task's commit has a `Red:` line that shows an assertion failing for the right reason. `n/a` on a task that changes behavior rejects.
6. **Test rules**: read each added or changed test against `${CLAUDE_PLUGIN_ROOT}/rules/test-rules.md`. It calls only listed interfaces, replaces only listed boundaries, and does not wait for real time.
7. **Quality gate**: `${CLAUDE_PLUGIN_ROOT}/rules/quality.md` with the `task` scopes of `.kiro/settings/quality.yaml`. By default that is function size and exclusion comments. A failure rejects. New exclusion comments and loosened settings are `FYI` findings.
8. **Lean**: for a target, "Review" in `${CLAUDE_PLUGIN_ROOT}/rules/lean.md`.

## Judgment checks

9. **Real**: no stub, fake path, or fixed value is left in behavior the task owns. A skeleton task is the reverse: fixed values and wiring only.
10. **Complete**: every part of the task and each requirement it names shows as observable behavior, not only the happy path.
11. **Design**: the prescribed structure, interfaces, and dependency direction are followed. A silent substitution rejects.
12. **Coupling**: no new hidden dependency or shared ownership, and nothing outside the scope, even if it is useful.
13. **Tests prove it**: they would fail if the implementation were removed or broken.
14. **Failures** are handled and not swallowed.
15. **Existing behavior**: read every deleted or rewritten line. Behavior that is gone and not listed under `## Behavior Removals` rejects (`${CLAUDE_PLUGIN_ROOT}/rules/behavior.md`), and so does an account in the spec's `behavior.md` that is not true. For a task with `_Behavior check:_`, do the final-validation reading of that file over the whole spec so far, and check that the next task destroys no more than the design says.

Checks 5, 13, and 14 do not apply to a skeleton task. For check 10, it only has to make the interfaces its requirements will go through reachable; the behavior itself belongs to the later tasks.

## Verdict

A real gap rejects, however small. Severity: `Critical` and `Important` reject; `Suggestion` and `FYI` do not. If the spec is ambiguous where correctness depends on it, or evidence cannot be gathered, reject and say which.

Return exactly this block. The caller reads the `- VERDICT:` line, so keep the field names and values.

```md
## Review Verdict
- VERDICT: APPROVED | REJECTED
- TASK: <ids>
- MECHANICAL_RESULTS:
  - Tests: PASS | FAIL (<command, exit code>)
  - Static checks: PASS | FAIL | SPOT_CHECKED
  - Leftovers: CLEAN | <findings>
  - Boundary: WITHIN | <files outside>
  - RED evidence: VERIFIED | MISSING | N/A
  - Test rules: FOLLOWED | <test and rule> | N/A
  - Quality gate: PASS | FAIL (<what>) | NOT_MEASURED (<reason>)
  - Lean: PASS | FAIL (<what>) | N/A
  - Existing behavior: KEPT | <what is gone>
- FINDINGS:
  1. [<severity>] <finding, with file and spec reference>
- REMEDIATION: <required when REJECTED>
- SUMMARY: <one sentence>
```
