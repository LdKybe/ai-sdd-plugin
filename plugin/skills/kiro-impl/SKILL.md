---
name: kiro-impl
description: Implement an approved spec test-first, one committed task at a time, with an independent reviewer at each boundary.
argument-hint: <feature> [task-numbers] [-y] [--implementer main|subagent] [--review task|major|none]
---

Paths: `${CLAUDE_PLUGIN_ROOT}` is this plugin's folder. Inside its rule and template files, `rules/…`, `templates/…`, and `scripts/…` mean the folders of the same names in it.

Workspace: a spec is written and built on its own branch `spec/<name>` in its own git worktree, as `${CLAUDE_PLUGIN_ROOT}/rules/workspace.md` says. Set it up before writing the spec's first file, and work there.

# kiro-impl

Implement the tasks of an approved spec one at a time. A task is done when its tests were seen to fail, now pass, nothing else broke, and it is committed on its own.

## Options

| Option | Values | Default | Meaning |
|---|---|---|---|
| `--implementer` | `main`, `subagent` | `main` | you write the code, or a fresh subagent per task |
| `--review` | `task`, `major`, `none` | `major` | an independent review after each task, after each major task, or not during the run |

Without the option, `.kiro/settings/impl-flow.yaml` decides, then the default (`${CLAUDE_PLUGIN_ROOT}/rules/settings.md`). Plain words that clearly mean one value count too. An unknown value given with the command stops the run; show the valid ones. State both values, and where each came from, in one line before you start.

## Before you start

1. **Read** the spec's folder, `.kiro/steering/` if it exists, `${CLAUDE_PLUGIN_ROOT}/rules/test-rules.md`, `${CLAUDE_PLUGIN_ROOT}/rules/behavior.md`, and for a Lean target `${CLAUDE_PLUGIN_ROOT}/rules/lean.md` ("Implementation").
2. **Check the approval.** The requirements must be approved, and `tasks.md` must exist (not for a `small` spec). `-y` is the user's approval of a `small` spec's requirements: record it, set `ready_for_implementation: true`, and commit it first.
3. **Find the commands** for tests, build, lint, and a smoke check (the lightest way to see the real thing start). Look in the project's manifests, task runners, CI files, and README, in that order.
4. **Note changes that are already uncommitted** (`git status --porcelain`), so that they stay out of your commits.
5. **Build the queue** from `tasks.md` and `git log`, not from memory: unfinished sub-tasks, in order, limited to the given numbers. A task runs only when everything in its `_Depends:_` is `[x]`. Tasks run one at a time, also those marked `(P)`.
   - `_Blocked:_`: if the reason is settled now, remove the note, add the answer to `## Implementation Notes`, and put the task back. Otherwise skip it.
   - `[x]` without `_Reviewed:_` where a review was due: review first.

**A `small` spec** has no tasks. Its one item is `small` in `implementation.md`, created now from `${CLAUDE_PLUGIN_ROOT}/templates/specs/implementation.md`. Fill in its two tables before you write any test or code. It is its own major task.

## For each task

### 1. Settle what done means

From the requirements and design sections the task names: the behavior that must be observable, the files involved, the decisions to follow, the interfaces its tests go through, and how to verify it. If the documents do not settle one of these, or conflict with reality, do not guess: see "Questions".

### 2. Build it by kind

- **Skeleton**: build the listed interfaces so that they return their fixed values, and wire them end to end. Implement nothing behind them, and write no tests. Run the outermost one and see the fixed value.
- **Behavior**: RED, GREEN, REFACTOR.
  - RED: write the tests first and run them. RED counts only when a test fails at an assertion, on the difference between what it expects and what the interface returns now. A failed import or a missing name does not count. A test that passes at once does not test the new behavior; rewrite it. The exception is a check of something an earlier task already wired: keep it and say so in `Red:`. Keep the output.
  - GREEN: the simplest code that passes and follows the design.
  - REFACTOR: improve the structure. The tests pass unchanged.
- **Tests only**: write them through the listed interfaces. They may pass at once.
- **No behavior** (configuration, refactoring, documents): make the change. All tests pass.

A `small` spec goes through skeleton and then behavior inside its one item.

Tests call only the interfaces in the design's Test Interfaces table and replace only the boundaries in its Test Boundaries table. If a behavior cannot be reached that way, the design lacks an interface; do not test an inner function.

With `--implementer subagent`, give a fresh subagent `templates/implementer-prompt.md` from this skill's folder, with its inputs filled in. It does not commit. On `NEEDS_CONTEXT` or `BLOCKED`, supply what is missing and try once more, then go to "When stuck". A decision for the user goes to "Questions".

### 3. Verify it yourself

For a task that changes a screen, open it at the sizes the requirements name, take screenshots, look at them, and fix what looks wrong. Passing tests do not show that.

Run the task's tests, the related suite, and lint now, and read the output. Apply `kiro-verify-completion`. With a subagent implementer, run its commands again and check that the tests it names are in the diff.

### 4. Commit

Mark the task `[x]` (and its major task with its last sub-task), note anything later tasks need under `## Implementation Notes`, and commit by path:

```
feat(<feature>): <task-id> <summary>

Task: <task-id>
Requirements: <ids>
Red: <command and the failing assertion, or n/a (skeleton | tests only | non-behavioral)>
Tests: <commands and results>
Concerns: <what a reviewer should look at, or none>
```

A fix after a review is a commit of its own: `fix(<feature>): <task-id> <summary>`, with `Task:` and `Tests:`. The id of a `small` spec is `small`. These lines are the reviewer's evidence, so write only what really ran.

### 5. Review at the boundary

See "Review". Do it before the next task. A major task that holds only the skeleton has no boundary of its own: it is reviewed together with the next major task.

## Existing behavior

- Remove existing behavior, or a test of it, only when an item of `## Behavior Removals` covers it. A task that replaces a file does not cover the other things that file does. Read what it does and who calls it before you change it.
- When an existing test fails, first ask whether the behavior it checks was asked to change. If not, fix the code, not the test.
- When something you remove or move is a current criterion, a test, or code a user could notice, write where it went in `behavior.md` of the spec's folder, in the same commit.
- If you cannot go on without removing something, leave the task `_Blocked:_` and treat it as a question.
- A task with `_Behavior check:_` is reviewed at once with any `--review` value, and the next task waits for `APPROVED`.

## Review

With `task`, the range is that task. With `major`, it is every unreviewed `[x]` task under the major task, once all of them are done or blocked. The first review of a spec that started as `small` includes those commits. With `none`, write `_Review skipped_` for a `small` item, and say in the report that nothing was reviewed on the way.

1. Find the commits: `git log --format=%H -E --all-match --grep '^Task: <id>$' --grep '^(feat|fix)\(<feature>\): '`. The base is the parent of the oldest one. Name commits in the range that belong to no task, so that the reviewer leaves them out.
2. Launch a fresh subagent with `templates/reviewer-prompt.md` from this skill's folder. Never review your own work.
3. Read only the `- VERDICT:` line. If it cannot be read, ask once more, then stop. An unreadable verdict is not an approval.
   - `APPROVED`: add `_Reviewed: <short SHA>_` under each reviewed task and commit the task list as `docs(<feature>): <id> reviewed`.
   - `REJECTED`: fix the findings, verify, commit, and have the same range reviewed again. After a third rejection, go to "When stuck".

If you cannot launch a subagent, follow "Helpers" in `${CLAUDE_PLUGIN_ROOT}/rules/roles.md`.

## When stuck

After two fix attempts with the same failure, a blocker that stays, or a third rejection, launch a fresh subagent with `templates/debugger-prompt.md` from this skill's folder. Follow its `- NEXT_ACTION:` line:

- `RETRY_TASK`: carry out its plan, verify, and go on.
- `BLOCK_TASK`: set the task to `[ ]` with `_Blocked: <root cause>_`, and take the next one.
- `STOP_FOR_HUMAN`: the same, and treat it as a question.

After two such rounds, block the task.

## Questions

A decision only the user can make goes into the QA record (`${CLAUDE_PLUGIN_ROOT}/rules/qa-record.md`). As the agent `sdd:kiro-implementer`, return it as `QUESTION:` instead. Hold only the tasks it affects, mark them `_Blocked: <question>_`, and finish the others.

## Leaving `small`

Before each commit, count the files changed since the first `Task: small` commit, without tests and the spec's folder. If there are more than 5, or a `large` criterion appears, follow "Raising the size" in `${CLAUDE_PLUGIN_ROOT}/rules/change-size.md`.

## At the end

- **As the agent `sdd:kiro-implementer`**: return your result. The validator takes over.
- **All tasks done**: run `kiro-validate-impl`. On `NO-GO`, fix what it names and validate again, at most three times.
- **Otherwise**: report what is left or blocked, and why.

## Limits

- Never use `git checkout .`, `git reset --hard`, `git add -A`, or `git add .`. The folder may hold someone else's work.
- If the root cause belongs to another spec, keep the task blocked and say which spec has to fix it.

## Output

In the user's language: the options in use, each task with its commit, each review's verdict, and the validation result or what remains.
