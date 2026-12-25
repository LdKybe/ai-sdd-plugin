---
name: kiro-spec-quick
description: Write a whole spec (requirements, design, tasks) from one description in this conversation, stopping only for the requirements approval and for questions.
argument-hint: <project description or feature-name> [--auto]
---

Paths: `${CLAUDE_PLUGIN_ROOT}` is this plugin's folder. Inside its rule and template files, `rules/…`, `templates/…`, and `scripts/…` mean the folders of the same names in it.

Workspace: a spec is written and built on its own branch `spec/<name>` in its own git worktree, as `${CLAUDE_PLUGIN_ROOT}/rules/workspace.md` says. Set it up before writing the spec's first file, and work there.

# kiro-spec-quick

Run the spec phases in order with the Skill tool. Each phase does its own checks and reviews; this skill only sequences them.

1. `kiro-spec-init` with the description. Take the feature's name from its result.
2. `kiro-spec-requirements <feature>`. Then:
   - by default, ask the user to approve the requirements, and stop until they do
   - with `--auto`, the user has approved in advance: record and commit the approval
3. `kiro-spec-design <feature>`. A `small` spec ends before this step.
4. `kiro-spec-tasks <feature>`.

- If a phase stops with a question or fails its review, the run ends there, also with `--auto`. Say which phase stopped, what is open, and the command to continue with.
- `--auto` does not approve a removal of existing behavior that has no ground (`${CLAUDE_PLUGIN_ROOT}/rules/behavior.md`).
- Between phases, write one line of progress and go on without asking.

**Output**: the files, the number of requirements and tasks, everything the user will no longer be able to do, the verdict of the task review, and the next command, `/sdd:kiro-impl <feature>`.
