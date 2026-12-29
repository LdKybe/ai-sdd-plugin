---
name: kiro-impl
description: Implement the approved tasks of a spec test-first, yourself or with a subagent per task, with independent review. Runs all pending tasks or the given ones.
allowed-tools: Read, Write, Edit, MultiEdit, Bash, Glob, Grep, Agent, WebSearch, WebFetch
argument-hint: <feature-name> [task-numbers] [-y] [--implementer main|subagent] [--review task|major|inline|none]
---

Paths: `rules/…`, `templates/…`, `scripts/…`, `skills/…`, and `agents/…` are in this plugin's folder, `${CLAUDE_PLUGIN_ROOT}` (where that still reads as a variable: the folder two levels above this file), also inside its rule and template files. `./…` is this skill's own folder. Skills and roles are written by name: `rules/products.md` says how the product you run in calls them, and what to tell the user to type.

Workspace: work in the spec's own git worktree, on its branch `spec/<name>` (`rules/workspace.md`). Set both up before writing the spec's first file.

# kiro-impl

Implement the tasks of an approved spec one at a time. A task is done when it was built as its kind demands (a behavior task: its tests were seen to fail first), all tests pass, and it is committed on its own.

## Rules that always hold

- **Existing behavior** (`rules/behavior.md`): remove it, or a test of it, only when an item of `## Behavior Removals` covers it, and write in the same commit where it went in `behavior.md` of the spec's folder. When an existing test fails, first ask whether the behavior it checks was asked to change; if not, fix the code, not the test.
- **Questions**: a decision only the user can make goes into the QA record (`rules/qa-record.md`). As the role `kiro-implementer`, return it as `QUESTION:` instead. Mark the tasks it affects `_Blocked: <question>_` and finish the others.
- **Never review your own work**, unless the user named `--review inline`.
- **Never use** `git checkout .`, `git reset --hard`, or anything similar that discards changes (`git restore`, `git stash`, `git clean`), nor `git add -A` or `git add .`. Stage files by path.
- **A cause in another spec** is not patched around here. Keep the task blocked, have it fixed in that spec, and validate the specs that depend on it again afterwards.

## Options

| Option | Value | Meaning |
|---|---|---|
| `--implementer` | `main` (default) | you write the code |
| | `subagent` | a fresh subagent per task writes it |
| `--review` | `major` (default) | one review per major task |
| | `task`, `required` | a review of each task, before its commit |
| | `inline` | as `task`, but you review it yourself; only when the user names it |
| | `none`, `off` | no review during the run; `kiro-validate-impl` is then mandatory before any claim that the feature works |

Without the option, `settings` in `spec.json` decides, then `implementation` in `.kiro/settings/settings.yaml`, then the default (`rules/settings.md`). Plain words that clearly mean one value count too, such as "skip review"; when words about the review are ambiguous, use `required`. An unknown value given with the command stops the run: show the valid ones. State the values and where each came from in one line before you start. Without the option, run `git pull --no-rebase` on the spec's branch and read both again before each major task: a value that changed counts from that task on; say so in one line.

## Before you start

1. **Read** `spec.json`, `tasks.md`, the sections of `requirements.md` and `design.md` the tasks name with the contracts they depend on, `product.md`, `tech.md`, and `structure.md` in `.kiro/steering/`, `rules/test-rules.md`, "Implementation" in `rules/test-interfaces.md`, `rules/behavior.md`, and for a Lean target "Implementation" in `rules/lean.md`. Reuse what the conversation already holds. Read further steering files only when they are directly relevant to the selected task's boundary, runtime prerequisites, integrations, domain rules, security or performance constraints, or team conventions that affect implementation or validation. Use the skills the user asked for and those that fit the task's domain (design, accessibility, UX), chosen by their description, also for a small task and when the context is already loaded; read only the guidance you need. Required checks, host rules, and project rules stay.
2. **Check the approval.** Stop when a spec file is missing or the tasks are not approved, and name the command of the phase to complete (the skill `kiro-spec-requirements`, `kiro-spec-design`, `kiro-spec-tasks`).
3. **Find the commands** for tests, build, and a smoke check (the lightest trustworthy way to see the real thing start: load the root URL, launch the app, run the CLI with `--help`, call the health endpoint, use a mobile simulator or e2e harness if one already exists). Look in the project's manifests, task runners, CI files, existing e2e configs, and README, in that order. Prefer what the repository's automation already runs.
4. **Note changes that are already uncommitted** (`git status --porcelain`), so that they stay out of your commits.
5. **Build the queue** from `tasks.md` and `git log`, not from memory: unfinished sub-tasks in order, or the given numbers (the number of a major task means its sub-tasks, one by one; it is a heading, not a unit of work). With given numbers you write the code yourself, unless the command names `--implementer subagent`. When something in a task's `_Depends:_` is not `[x]`, do that first or warn the user. Tasks run one at a time, also those marked `(P)`.
   - `_Blocked:_`: if the reason is settled now, remove the note, add the answer to `## Implementation Notes`, and put the task back. Otherwise skip it.
   - `[x]` without `_Reviewed:_` where a review was due: review first.
   - `## Release` is not yours: leave it to the orchestrator and the user.

**A `small` spec** (`rules/change-size.md`) has no design and no tasks. `-y` is the user's approval of its requirements: record it with `ready_for_implementation: true` and commit it first. Its one item is `small` in `implementation.md`, made from `templates/specs/implementation.md`. Fill in the two tables before any test or code. It is its own major task, reviewed as a whole against every acceptance criterion; with `none`, write `_Review skipped_`. Before each commit, count the changed files as `change-size.md` says, and follow "Raising the size" when it no longer fits.

## For each task

Read `tasks.md` again before each one. Never hand several sub-tasks to one subagent.

1. **Settle what done means**, from the sections the task names: the behavior that must be observable, the files, functions, and tests that must exist, the decisions to follow, and how to verify it. When a requirement or the design conflicts with reality, block the task with `_Blocked: <reason>_`; do not work around it in silence.
2. **Build it** by its kind, as "Implementation" in `test-interfaces.md` says, inside its `_Boundary:_`. With `subagent`, see below.
3. **Verify it.** All tests pass, new and existing, and so does the verification of step 1. An agent of a dashboard runs tests as "Timing commands" in `rules/dashboard.md` says, here and in step 2, and gives that line to a subagent. Fix a failing test and run it again before you go on. For a task that changes a screen, open it at the sizes the requirements name, take screenshots, look at them, and fix what looks wrong. When a requirement names pictures of a prototype, open them before you build and compare afterwards (`rules/prototype.md`); the result goes into the `Tests:` line of the commit.
4. **With `task` or `inline`, review now** ("Review"), and go on only after `APPROVED`.
5. **Finish.** Apply `kiro-verify-completion` with fresh evidence, mark the task `[x]`, add what later tasks need, if the task revealed anything, to `## Implementation Notes` in one line, commit the task's files and `tasks.md` by path, and push:

   ```
   feat(<feature-name>): <task description>

   Task: <task-id>
   Requirements: <ids>
   Red: <command and the failing assertion, or n/a with the kind of task>
   Tests: <commands and results>
   Concerns: <what a reviewer should look at, or none>
   ```

   A fix after a review is `fix(<feature-name>): ...` with the same lines. They are what a review of a range reads, so write only what really ran.
6. **With `major`, review at the end of the major task**, before the next one.

### A subagent as implementer

Give a fresh subagent `./templates/implementer-prompt.md` from this skill's folder with: the task and its boundary, its kind and `_Interfaces:_`, the paths of the spec's files, the exact section numbers in the documents' own numbering, the commands and steering it needs, the skills to follow with the guidance it cannot open itself, the outcome of earlier tasks it builds on with their commits and evidence, constraints still open, and the `## Implementation Notes` that concern it; never the transcript of earlier work. Tell it "Existing behavior" and "Never use" above, and the rules of `test-rules.md`, `test-interfaces.md`, `behavior.md`, and, for a target, `lean.md`. Repeat all of this in every later call for the task, with the new feedback added.

Read only the `- STATUS:` line of its `## Status Report`. If it cannot be read, ask once more for the block; never guess it. Without a readable status, do not go on to the review.
- `READY_FOR_REVIEW`: go on with step 3.
- `NEEDS_CONTEXT`: call it once more with what it asked for; if it still lacks context, go to "When stuck".
- `BLOCKED`: go to "When stuck".

## Review

Launch a fresh subagent with `./templates/reviewer-prompt.md` from this skill's folder, the absolute path of `../kiro-review/SKILL.md` as `REVIEW_PROTOCOL_PATH`, the task text, the section numbers and paths of the spec, the boundary, the commands and steering it needs, and the implementer's report; for a screen with a prototype, also the paths of its pictures. With `inline`, apply `kiro-review` yourself.

- **Range**: the uncommitted diff for one task. For a major task, once all its sub-tasks are done or blocked, `<parent of its first commit>..HEAD`; name the commits in it that belong to no task of it, so that the reviewer leaves them out. A major task that holds only the skeleton is reviewed with the next one.
- Read only the `- VERDICT:` line of `## Review Verdict`. If it cannot be read, ask once more. Without a readable verdict, nothing is approved.
- `APPROVED`: for a major task, add `_Reviewed: <short SHA>_` under it and commit `tasks.md`.
- `REJECTED`: have the findings fixed and review again. After the third rejection, go to "When stuck".
- A task with `_Behavior check:_` is reviewed at once with every setting, and the next task waits for `APPROVED`.

## When stuck

Launch a fresh subagent with `./templates/debugger-prompt.md` from this skill's folder, the absolute path of `../kiro-debug/SKILL.md` as `DEBUG_PROTOCOL_PATH`, the task, its boundary and sections, the failure output or findings, the present diff, the notes and limits that matter, and what was tried with its result, in short and without the transcript. Add its findings to `## Implementation Notes` and follow the `- NEXT_ACTION:` line of its `## Debug Report`. Without a valid report, stop the run and say what is missing.

- `RETRY_TASK`: keep the working tree. Carry out the plan (with `subagent`, by a new implementer that also gets `FIX_PLAN`, `NOTES`, and the diff, and is told to repair with edits only and to reset nothing), verify, and review. If that fails or is rejected, go back to a new debug round, at most two in all.
- `BLOCK_TASK`: write `_Blocked: <root cause>_` and take the next task.
- `STOP_FOR_HUMAN`: write the same, stop the run, and say what a person has to decide. When the order, boundary, or split of the tasks is wrong, that is the plan; do not force a workaround in the code.

After two such rounds for a task, write `_Blocked: debug attempted twice, still failing — <root cause>_` and take the next one.

## Subagents

- Use subagents, never a chat or session of their own per step. Every prompt also says: "The plugin's folder is <plugin>; `rules/…`, `templates/…`, `scripts/…`, `skills/…`, and `agents/…` in the files you read are in it.", with the absolute path of this plugin's folder for `<plugin>`.
- When you cannot launch one, write the code yourself. For a review or a debug pass, commit what you have and follow "Helpers" in `rules/roles.md`; give the reviewer the range of commits, and mark the task `[x]` after the review.

## At the end

- **As the role `kiro-implementer`**: stop here and return your result. The validator runs in a session of its own.
- **Only blocked tasks are left**: stop and report them with the reasons.
- **Task numbers were given**: suggest the skill `kiro-validate-impl {feature}`; do not run it.
- **All tasks done**: run the skill `kiro-validate-impl {feature}`. On `GO`, apply `kiro-verify-completion` to the claim before you report it. On `NO-GO`, fix only what it names and validate again, at most three rounds; if it is still `NO-GO`, stop and report the findings that are left. On `MANUAL_VERIFY_REQUIRED`, stop and report the missing step.

## Output

Short, in the language of `spec.json`: each task with its status, verdict (`review skipped` where there was none), changed files, commit, and test results, then the validation result or what remains.
