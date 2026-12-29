---
name: kiro-debug
description: Investigate implementation failures using root-cause-first debugging. Use when an implementer is blocked, verification fails, repeated remediation does not converge, or a task conflicts with the runtime or platform.
allowed-tools: Read, Bash, Grep, Glob, WebSearch, WebFetch
argument-hint: <failure-summary>
---

Paths: `rules/…`, `templates/…`, `scripts/…`, `skills/…`, and `agents/…` are in this plugin's folder, `${CLAUDE_PLUGIN_ROOT}` (where that still reads as a variable: the folder two levels above this file), also inside its rule and template files. `./…` is this skill's own folder. Skills and roles are written by name: `rules/products.md` says how the product you run in calls them, and what to tell the user to type.

# kiro-debug

Root cause investigation with fresh eyes: local evidence, the runtime and its configuration, and outside documentation or issues when they can be reached. Find the root cause first, then the smallest plausible fix for it. Several fixes to try are not a plan: they hide the cause.

## What you need

The exact failure or blocker, with its error text, stack trace, and command; the present `git diff`; what was being built; the reviewer's findings, if a review failed; the paths and section numbers of the spec; the `## Implementation Notes` and known limits of the environment that matter.

## Method

### 1. Read the error carefully
The exact text, where it fails, which command produced it, and whether it happens every time.

### 2. Inspect the repository and the runtime
Manifests and lock files, build and language configuration (`tsconfig` or its equivalent), runtime configuration, dependency versions and scripts, `README*`, and the changed files.

### 3. Search the web, if you can
The exact error message, the technology with the symptom, official documentation, and issues or migration notes for the version in use. Prefer official, version-specific, and runtime-specific sources. For runtime and dependency problems this is often the shortest path to the cause, so it is not optional there.

### 4. Classify the root cause
Exactly one: `MISSING_DEPENDENCY`, `RUNTIME_MISMATCH`, `MODULE_FORMAT`, `NATIVE_ABI`, `CONFIG_GAP`, `LOGIC_ERROR`, `TASK_ORDERING_PROBLEM`, `TASK_DECOMPOSITION_PROBLEM`, `SPEC_CONFLICT`, `EXTERNAL_DEPENDENCY`.

### 5. Choose the next action

- **`RETRY_TASK`**: changes in this repository (files, configuration, dependencies, structure) fix it inside the approved task plan. Do not escalate such a case.
- **`STOP_FOR_HUMAN`**: the plan or the blocker needs a person:
  - a task that has to come first is missing, or this one is in the wrong order
  - its boundary is wrong, and it should be split or merged
  - it is too large or unclear to fix safely now
  - it needs a decision about the product or the requirements, credentials, a service or hardware that cannot be reached, or a new scope because the spec conflicts with the platform
- **`BLOCK_TASK`**: only when this task has to stop and the rest of the queue can go on safely.

Say a conflict with the spec, an architecture problem, or a wrong plan directly. Do not adapt the spec in silence, and do not offer a brute-force code fix in place of revising `tasks.md` or the plan.

## Output

Exactly this block, in the language of `spec.json`, with the field names and values as they are:

```md
## Debug Report
- ROOT_CAUSE: <1-2 sentence root cause>
- CATEGORY: <one of the categories of step 4>
- FIX_PLAN:
  1. <specific repo-fixable action>
  2. <specific repo-fixable action>
- VERIFICATION: <command(s) to confirm the fix>
- NEXT_ACTION: RETRY_TASK | BLOCK_TASK | STOP_FOR_HUMAN
- CONFIDENCE: HIGH | MEDIUM | LOW
- NOTES: <context the next implementer should know>
```
