---
name: kiro-spec-tasks
description: Turn a spec's requirements and design into an ordered list of tasks that can each be built, verified, and reviewed.
argument-hint: <feature-name> [-y] [--sequential]
---

Paths: `${CLAUDE_PLUGIN_ROOT}` is this plugin's folder. Inside its rule and template files, `rules/…`, `templates/…`, and `scripts/…` mean the folders of the same names in it.

# kiro-spec-tasks

Write `.kiro/specs/{feature}/tasks.md`.

## Rules that always hold

- `requirements.md` and `design.md` must exist, and the requirements must be approved (`-y` is the user's approval: record and commit it). Running this skill approves the design; step 5 records that.
- A `small` spec gets no tasks. Point to `/sdd:kiro-impl {feature}`.
- Judgment questions go into the QA record (`${CLAUDE_PLUGIN_ROOT}/rules/qa-record.md`). While one is unsettled, do not write `tasks.md`.
- A gap in the requirements or the design is fixed there, not hidden behind a filler task.
- No task removes existing behavior that `## Behavior Removals` does not list.
- Write in the language of the spec; `${CLAUDE_PLUGIN_ROOT}/rules/spec-language.md` says what stays in English.

## Steps

1. **Read** everything in the spec's folder, `.kiro/steering/`, `rules/tasks-generation.md` and `rules/tasks-parallel-analysis.md` in this skill's folder, and `${CLAUDE_PLUGIN_ROOT}/templates/specs/tasks.md`. For a Lean target, also "Tasks" in `${CLAUDE_PLUGIN_ROOT}/rules/lean.md`. If part of the change is already built, plan from there.
2. **Draft** in the conversation. An implementer sees one task and the spec, so look for unstated prerequisites and for tasks that quietly cross a boundary. With `--sequential`, use no `(P)`.
3. **Gate**: run the Task Plan Review Gate in `rules/tasks-generation.md` and repair the draft.
4. **Independent review**: launch a fresh subagent with the paths of the requirements, the design, and the two rules, and the draft. Ask it to look only for missing prerequisites, wrong order, overlapping or unclear boundaries, tasks that are too large or cannot be verified, and contradictions with the documents. It marks each finding `blocking` (the wrong thing would be built, a task could not be finished, or a requirement would be left out) or `non-blocking`, and returns `PASS`, `NEEDS_FIXES`, or `RETURN_TO_DESIGN`.
   - `NEEDS_FIXES`: repair, and review again with a fresh subagent and the list of earlier blocking findings. If two rounds in a row do not lower the count, stop and ask the user.
   - `RETURN_TO_DESIGN`: stop and name the gap.
   - If you cannot launch a subagent, write the draft to `tasks.md`, leave `spec.json` as it is, and follow "Helpers" in `${CLAUDE_PLUGIN_ROOT}/rules/roles.md`.
5. **Write** `tasks.md` and have it reviewed for wording (`${CLAUDE_PLUGIN_ROOT}/rules/wording-review.md`). Update `spec.json`: `phase: "tasks-generated"`, `approvals.design.approved: true`, `approvals.tasks` to `generated: true` and `approved: true`, `ready_for_implementation: true`, and `updated_at`. Commit both files.

## Output

The number of tasks, that every requirement is covered, the review's verdict and rounds, and the next command: `/sdd:kiro-impl {feature}`.
