---
name: kiro-verify-completion
description: Verify completion and success claims with fresh evidence. Use before claiming a task is complete, a fix works, tests pass, or a feature is ready for GO.
allowed-tools: Read, Bash, Grep, Glob
argument-hint: <claim-type> <claim>
---

Paths: `rules/…`, `templates/…`, `scripts/…`, `skills/…`, and `agents/…` are in this plugin's folder, `${CLAUDE_PLUGIN_ROOT}` (where that still reads as a variable: the folder two levels above this file), also inside its rule and template files. `./…` is this skill's own folder. Skills and roles are written by name: `rules/products.md` says how the product you run in calls them, and what to tell the user to type.

# kiro-verify-completion

A gate against false completion claims. A task, a fix, or a feature is complete only when fresh evidence supports the claim: produced now, from the current code, and covering the whole scope of the claim. Use it before you say that something is done, fixed, or passing, before the next task, before `GO`, and before you trust another agent's report of success. It is not for plans or status updates.

## Gate

1. Name the exact claim with the task IDs, requirement IDs, and design sections that apply, and its type: `TASK`, `FIX`, `TEST_OR_BUILD`, or `FEATURE_GO`.
2. Name the command or checklist that proves it.
3. Run it now, or use fresh output you have from a run on the same code (another agent's report of success is not evidence), and read exit code, failure count, skipped scope, and missing coverage.
4. Compare the evidence with the claim. A claim that is broader than its evidence is not verified.
5. Only then make the claim.

## What each claim needs

- **`TASK`**: evidence from the task's own verification, inside its boundary, and no unresolved blocking finding of a review.
- **`FIX`**: evidence that the original symptom is gone, and no regression around it.
- **`TEST_OR_BUILD`**: the actual output and exit code of that command. Another check says nothing about it: a passing lint does not prove the build.
- **`FEATURE_GO`**: all of these. A passing test suite, or a list of finished tasks, is not enough.
  - the full test suite
  - a smoke check that shows the built artifact reaching its first usable state; tests and a build do not show that it starts
  - the coverage of the requirements, the integration across tasks, the alignment with the design, and the blocked tasks
  - the result of the quality gate (`rules/quality.md`), of the reading of existing behavior (`rules/behavior.md`), and, for a Lean target, of the Lean check (`rules/lean.md`)
  - for a `small` spec (`rules/change-size.md`), in place of tasks and design: every acceptance criterion mapped to its implementation and to a test or check, the changed files inside the brief's `## Scope`, and the item `small` of `implementation.md` checked and free of `_Blocked:_`

## Result

- `VERIFIED`: the evidence covers the claim.
- `NOT_VERIFIED`: the command failed, the evidence is old or partial, the claim goes further than it, or the feature has unresolved blocked tasks or uncovered requirements.
- `MANUAL_VERIFY_REQUIRED`: no command is known, the environment is not available, or a required manual step cannot be carried out.

In the language of `spec.json`:

```md
## Verification Result
- STATUS: VERIFIED | NOT_VERIFIED | MANUAL_VERIFY_REQUIRED
- CLAIM_TYPE: TASK | FIX | TEST_OR_BUILD | FEATURE_GO
- CLAIM: <exact claim>
- EVIDENCE: <command/checklist and result>
- GAPS: <scope/evidence mismatch or missing validation>
- NOTES: <next action if not verified>
```
