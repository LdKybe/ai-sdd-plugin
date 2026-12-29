---
name: kiro-reflect
description: Apply a completed spec to the current requirements and design of the features it changed (.kiro/baseline/), archive it, and propose updates of .kiro/steering/ and improvements of the process from the spec's records. Use after the final validation returned GO.
argument-hint: <feature-name>
---

Paths: `rules/…`, `templates/…`, `scripts/…`, `skills/…`, and `agents/…` are in this plugin's folder, `${CLAUDE_PLUGIN_ROOT}` (where that still reads as a variable: the folder two levels above this file), also inside its rule and template files. `./…` is this skill's own folder. Skills and roles are written by name: `rules/products.md` says how the product you run in calls them, and what to tell the user to type.

# kiro-reflect

Bring `.kiro/baseline/` up to date with the spec `$ARGUMENTS`. Read `rules/baseline.md` first; it defines the files, the marks, and the overlap rule.

## Before you start

- `phase` in `spec.json` must be `implementation-complete`. Otherwise write nothing and point to the skill `kiro-validate-impl`.
- If `baseline_reflected` and `archived_at` are both there, the reflection is done: go to step 7, or to step 9 when your prompt carries the user's reply to proposed steering updates. If only the first is there, continue from step 4.
- Do not change the spec's documents or any code. Change `.kiro/steering/` only in step 9.

## Steps

1. **Collect the changes.** From `requirements.md`, list per feature what is added (`new`), replaced (`R-<n>`), and removed (`## Baseline Removals`). Every requirement has exactly one mark, every `R-<n>` exists, and none is touched twice. If not, stop and report it.
2. **Check for overlap** as the rule says, and stop when the user has to decide.
3. **Update `requirements.md` of each feature.** Create it first if the feature has no baseline.
   - Replaced: overwrite the block and keep its number.
   - Added: append with `Next number`, in the spec's order, and raise `Next number`.
   - Removed: delete the block.
   - Write `_From: <spec> requirement <n>_` under each block you wrote. Raise `Revision` by one and add a row to `## Change History`.
4. **Update `design.md` of each feature** (template: `templates/baseline/design.md`). Change only what this spec changed in the boundary, the structure, and the decisions, and mark each decision `_From: <spec>_`. For a `small` spec, take this from the requirements, `implementation.md`, and the code. For a feature with a Lean model, copy the present statements into its `## Lean Model` section.
5. **Check the difference.** Read `git diff -- .kiro/baseline/`. Every changed line must come from this spec; undo the rest. Compare each written block with the spec's requirement word for word.
6. **Record and commit.** Set `baseline_reflected`, `archived_at`, and `updated_at` in `spec.json`, and commit it with the baselines, by path, as `docs(baseline): reflect <spec>`.

7. **Check the steering.** Follow "The check" in `rules/steering-check.md`: compare what this spec changed in the code with `.kiro/steering/`, and write nothing there.
8. **Review the process log.** Follow `rules/process-review.md`: from what did not go straight in this spec, propose steering updates and improvements of this plugin. Without lines in the log, skip this step.
9. **Write approved steering updates.** Only when your prompt carries the user's reply to proposals from steps 7 and 8: follow "Writing what was approved" in the same rule.

## Output

The features with their new revisions, the commit, and whether the spec was archived. Then the result of step 7 in the form `rules/steering-check.md` gives and the result of step 8 in the form `rules/process-review.md` gives, or after step 9 the steering files changed and the commit. If you stopped, the feature and the reason.
