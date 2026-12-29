---
name: kiro-spec-tasks
description: Generate implementation tasks from requirements and design. Use when creating actionable task lists.
allowed-tools: Read, Write, Edit, Glob, Grep, Agent
argument-hint: <feature-name> [-y] [--sequential]
metadata:
  shared-rules: "tasks-generation.md, tasks-parallel-analysis.md"
---

Paths: `${CLAUDE_PLUGIN_ROOT}` is this plugin's folder. Inside its rule and template files, `rules/…`, `templates/…`, and `scripts/…` mean the folders of the same names in it. Where a rule or template file of this skill differs from this text, this text holds.

# kiro-spec-tasks

Write `.kiro/specs/{feature}/tasks.md`: the requirements and the design as tasks that can each be built, verified, and reviewed.

## Rules that always hold

- **Approvals**: the user approves the requirements only. When they are not approved, stop and name `/sdd:kiro-spec-tasks {feature} -y`: `-y` is the user's approval of the requirements. With it, record the requirements and the design as approved in `spec.json` before you go on. When `requirements.md` or `design.md` is missing, stop and name the skill that writes it. Running this skill records the design as approved, and Step 4 records the tasks as approved, without asking. `-y` never skips a review.
- **A `small` spec gets no tasks** (`${CLAUDE_PLUGIN_ROOT}/rules/change-size.md`). Point to `/sdd:kiro-impl {feature}`.
- **Questions** go into the QA record (`${CLAUDE_PLUGIN_ROOT}/rules/qa-record.md`). While one is not settled, do not write `tasks.md`.
- **A gap or a contradiction in the requirements or the design** stops the plan. Name it and send the user back to that document; do not invent filler tasks.
- **Existing behavior**: no task removes what `## Behavior Removals` does not list. Work that destroys something git does not hold is a task of its own (`${CLAUDE_PLUGIN_ROOT}/rules/behavior.md`, "Work git cannot undo").
- **Language**: headings and the annotation lines that begin with `_` stay in English; the content is written in the language of `spec.json` (`${CLAUDE_PLUGIN_ROOT}/rules/spec-language.md`).

## Steps

### Step 1: Gather context

`spec.json`, `requirements.md`, `design.md`, and an existing `tasks.md`, which you merge with the new content; `product.md`, `tech.md`, and `structure.md` in `.kiro/steering/`; `rules/tasks-generation.md` and `rules/tasks-parallel-analysis.md` in this skill's folder; `${CLAUDE_PLUGIN_ROOT}/rules/test-interfaces.md`, "Tasks"; and `${CLAUDE_PLUGIN_ROOT}/templates/specs/tasks.md` for the format. If the template or a rule file is missing, say so with its path, and go on with a basic structure. Reuse what the conversation already holds. Read further steering files only when they are directly relevant to requirements coverage, design boundaries, runtime prerequisites, or team conventions that affect whether the tasks can be executed. Use the skills the user asked for and those that fit the task's domain (design, accessibility, UX), chosen by their description, also for a small task and when the context is already loaded; read only the guidance you need. Required checks, host rules, and project rules stay.

### Step 2: Draft

The documents and the rules can be read in parallel; bring the findings together before you draft. Follow `rules/tasks-generation.md`. Keep the draft in the conversation; do not write `tasks.md` before the independent review returned `PASS`.

- **Phases, the skeleton task, where tests are written, and `_Interfaces:_`** follow "Tasks" in `test-interfaces.md`.
- **Screens with a prototype**: the skeleton and the first look of the user as `${CLAUDE_PLUGIN_ROOT}/rules/prototype.md` says. A task that builds such a screen lists the requirement that names its pictures.
- **`_Boundary:_`** is required for a `(P)` task and recommended for all.
- **Size**: a sub-task is 1-3 hours of work inside one responsibility boundary, with a deliverable that can be verified and at least one detail bullet that says what "done" looks like. Work that crosses boundaries is an explicit integration task.
- **Nothing is assumed to exist**: scaffolding, manifests, a runtime, an SDK, framework setup, build configuration or another config file, or host integration a task needs is a task before it.
- **Requirement IDs** are listed as numbers only, separated by commas. If a requirement has no numeric ID, stop and have `requirements.md` fixed.
- **Dependencies** across boundaries that the order does not show are declared with `_Depends: X.X_`. `(P)` marks the tasks that meet the parallel criteria; say what prevents it where a task only looks parallel. With `--sequential`, use no `(P)`.
- **Coverage without a components section** (a `standard` design): check it against every file of the File Structure Plan, every decision that constrains the implementation, and every item of the Testing Strategy. `_Boundary:_` then names a file or a directory of the File Structure Plan. Do not send a design back for a section its size leaves out.
- **`## Release`**: when a requirement is met only by publishing, or by a check on a real device, put the steps in this section after the tasks, with who does each one and a line for its result. The implementer does not carry them out; the orchestrator and the user do, after the last review. A README the design names belongs to the task whose work it describes.
- **Lean**: for a target, add the tasks of `${CLAUDE_PLUGIN_ROOT}/rules/lean.md`, "Tasks".

### Step 3: Review the plan

Run the Task Plan Review Gate of `rules/tasks-generation.md`: every requirement ID and every component, contract, integration point, runtime prerequisite, and validation concern of the design is covered, every task can be carried out as written, and the markers match the dependencies. Repair and run it again, at most 2 repair passes. When a requirement still has no task, warn the user, and have them confirm that the gap is intentional, or make the tasks again.

### Step 3.5: Independent review

Have a fresh subagent review the task graph, never yourself. Give it only the paths of `requirements.md`, `design.md`, and the task rules, the draft, and an existing `tasks.md`; no summary of yours. It checks only:
- hidden prerequisites or missing setup tasks
- mistakes in dependencies or order
- overlapping boundaries or unclear ownership between tasks
- tasks that are too large, too vague, cross boundaries without being integration tasks, or have no verifiable deliverable
- contradictions between requirements, design, and tasks

It returns `PASS`, `NEEDS_FIXES`, or `RETURN_TO_DESIGN`.
- `NEEDS_FIXES`: repair the draft once and have it reviewed once more. If the second verdict is not `PASS`, stop without writing `tasks.md` or approving it, and report the findings.
- `RETURN_TO_DESIGN`: stop without writing `tasks.md`, and name the exact gap.

After `PASS`, write `tasks.md`, leave `spec.json` as it is, and have the file reviewed for wording, by a fresh subagent as well (`${CLAUDE_PLUGIN_ROOT}/rules/wording-review.md`). If you cannot launch a subagent for either review, write the draft to `tasks.md`, leave `spec.json` as it is, commit, and follow "Helpers" in `${CLAUDE_PLUGIN_ROOT}/rules/roles.md`.

### Step 4: Record

Only after `PASS` and once the wording is settled: in `spec.json`, set `phase: "tasks-generated"`, `approvals.requirements.approved: true`, `approvals.design.approved: true`, `approvals.tasks` to `generated: true` and `approved: true`, `ready_for_implementation: true`, and `updated_at`. Commit both files and push.

## Output

Under 200 words, in the language of `spec.json`: the path, the number of major tasks and sub-tasks, the major groups, which tasks are `(P)`, the average size of a sub-task, that every requirement and the design are covered, that the dependencies and runtime prerequisites were checked, where the tests are, the verdicts of the reviews, and the next command: `/sdd:kiro-impl {feature}`, or `/sdd:kiro-impl {feature} 1.1,1.2` for some tasks only. For changes, run this skill again.
