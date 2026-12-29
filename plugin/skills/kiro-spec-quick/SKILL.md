---
name: kiro-spec-quick
description: Quick spec generation with interactive or automatic mode
allowed-tools: Read, Skill, Bash, Write, Glob, Agent
argument-hint: <project-description> [--auto]
---

Paths: `rules/…`, `templates/…`, `scripts/…`, `skills/…`, and `agents/…` are in this plugin's folder, `${CLAUDE_PLUGIN_ROOT}` (where that still reads as a variable: the folder two levels above this file), also inside its rule and template files. `./…` is this skill's own folder. Skills and roles are written by name: `rules/products.md` says how the product you run in calls them, and what to tell the user to type.

Workspace: work in the spec's own git worktree, on its branch `spec/<name>` (`rules/workspace.md`). Set both up before writing the spec's first file.

# kiro-spec-quick

Write a whole spec from one description. Begin by saying which mode runs (interactive or `--auto`), and that gap analysis and design validation are skipped, with `--auto` also the approval, while the reviews still run. Then run the phases in order, the first one yourself and the others by calling their skills; each phase follows its own skill, with its reviews. Ignore the "next step" a phase names, and after each phase write one line of progress ("Phase 1/4 complete: spec initialized at .kiro/specs/{feature}/") and go on without asking.

Without `--auto`, the only stop is the user's approval of the requirements. `--auto` is that approval in advance. It does not approve a removal of existing behavior that has no ground (`rules/behavior.md`).

1. **Initialize**, directly: read `skills/kiro-spec-init/SKILL.md` and carry it out here, without calling the skill, with the description without the flag. A brief, if there is one, takes the place of the description. Use the name it gives the feature from here on.
2. **Requirements**: the skill `kiro-spec-requirements {feature}`. Then ask the user to approve them, and stop until they do; with `--auto`, record and commit the approval. A `small` spec (`rules/change-size.md`) ends here; the next command is the skill `kiro-impl {feature}`.
3. **Design**: the skill `kiro-spec-design {feature} -y`.
4. **Tasks**: the skill `kiro-spec-tasks {feature} -y`.
5. **Final sanity review**, also with `--auto`, by a fresh subagent; without one, "Helpers" in `rules/roles.md`. Give it only the paths of `requirements.md`, `design.md`, `tasks.md`, and `brief.md` as context, and these questions: do the three tell one coherent story? Are there contradictions, missing prerequisites, or design work without a task? Are `_Depends:_`, `_Boundary:_`, and `(P)` plausible?
   - Only the task plan is affected: repair `tasks.md` once, commit it, and have it reviewed again.
   - A real gap in the requirements or the design, or a finding left after the repair: stop, name the exact finding and what fixes it (the skill `kiro-spec-design {feature}`, `kiro-spec-tasks {feature}`, or an edit by hand). Do not call the spec ready for implementation.

**When a phase stops**, with an open question in the QA record (`rules/qa-record.md`), a failed review, an error, or the user's cancellation, the run ends there, also with `--auto`. Say which phase stopped and why, with the error, what is done, what is open, and the command to continue with.

## Output

In the language of `spec.json`: the files with the number of requirements, components, endpoints, and tasks; every item of `## Behavior Removals`, or that nothing is removed; the sanity review (`PASSED` or `FOLLOW-UP REQUIRED`); that gap analysis and design validation were skipped, with their commands (the skill `kiro-validate-gap {feature}`, `kiro-validate-design {feature}`); and what comes next: review the specs, especially `design.md`, then the skill `kiro-impl {feature}`.
