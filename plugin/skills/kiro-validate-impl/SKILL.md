---
name: kiro-validate-impl
description: Validate a finished feature as a whole (tests, smoke check, coverage of the requirements, integration, existing behavior) and decide GO or NO-GO.
argument-hint: <feature-name> [task-numbers]
---

Paths: `${CLAUDE_PLUGIN_ROOT}` is this plugin's folder. Inside its rule and template files, `rules/…`, `templates/…`, and `scripts/…` mean the folders of the same names in it.

# kiro-validate-impl

The last gate of a spec. Tasks were reviewed one by one; this looks for what shows only when they are seen together.

## Rules that always hold

- `GO` only when every check passed. A failure is `NO-GO`. A required check that could not run is `MANUAL_VERIFY_REQUIRED`, never `GO`.
- Evidence is fresh: run it now and read the output.
- Fix nothing here. Say exactly what has to change.
- Judgment questions go into the QA record; the agent `sdd:kiro-validator` returns them as `QUESTION:`.

## Steps

### 1. Read

The spec's folder, `.kiro/steering/`, and the feature's commits (`git log -E --grep '^(feat|fix)\(<feature>\): '`, including the `Task: small` ones of a spec that started small). Without a feature name, look for specs whose tasks are all done and that are not validated. Find the commands for tests, build, and a smoke check in the project's manifests, task runners, CI files, and README.

### 2. Check

The checks do not depend on each other. For a larger feature, give them to subagents in parallel, with the paths, the range, and what to return. For a small one, run them yourself. The existing-behavior reading goes to a fresh subagent; without an Agent tool, do it yourself if you wrote none of the work, and say so. The decision stays with you.

**Mechanical**
- **A. Tests**: the full suite. No known test command: `MANUAL_VERIFY_REQUIRED`.
- **B. Build and static checks**: the project's own.
- **C. Smoke**: start the real thing and reach its first usable state (open the page without console errors, run the CLI, call the health endpoint). A crash is `NO-GO`. No way to run it: `MANUAL_VERIFY_REQUIRED`.
- **D. Leftovers**: `TODO`, `FIXME`, and hardcoded secrets in the feature's files.
- **L. Quality gate**: `${CLAUDE_PLUGIN_ROOT}/rules/quality.md` with the `final` scopes of `.kiro/settings/quality.yaml`. A failure, also "not measured", is `NO-GO`.
- **M. Lean**: for a target, "Final validation" in `${CLAUDE_PLUGIN_ROOT}/rules/lean.md`.

**Judgment**
- **E. Requirements**: map every criterion to the code that implements it and to a test or check that shows it. One without either is a gap.
- **F. Integration**: data shapes, contracts, error codes, and shared state agree between tasks.
- **G. Design**: files, decisions, dependency direction, and each item of the Testing Strategy match `design.md`. A section the design does not have is not a finding. Not for a `small` spec.
- **H. Boundary**: nothing outside `Boundary Commitments` (for a `small` spec, the brief's scope), and no workaround placed in another feature.
- **I. Test rules**: the tests the feature added or changed follow `${CLAUDE_PLUGIN_ROOT}/rules/test-rules.md`.
- **J. Existing behavior**: the old tests and the reading of "At the final validation" in `${CLAUDE_PLUGIN_ROOT}/rules/behavior.md`, from `baseline_start` to `HEAD`. Commits in that range that belong to another spec, or to no spec, are not findings; list the latter in one line.
- **K. Open ends**: blocked tasks, tasks without `_Reviewed:_`, unsettled questions, and `## Implementation Notes` that still need action.

### 3. Decide

For each failure, say who owns it: this spec (`LOCAL`), another one (`UPSTREAM`, with its name), or `UNCLEAR`. Before `GO`, apply `kiro-verify-completion` to the claim that the feature is complete.

### 4. Record

Only on `GO`, with every task `[x]`: set `phase: "implementation-complete"` and `updated_at` in `spec.json`, and commit that file as `docs(<feature>): validated`.

## Output

```md
## Validation Report
- DECISION: GO | NO-GO | MANUAL_VERIFY_REQUIRED
- TESTS: <command, exit code, counts>
- BUILD_AND_STATIC: <result>
- SMOKE: <what was run and seen>
- LEFTOVERS: <findings or none>
- QUALITY: <per target: tool, scope, and numbers of coverage, mutation, and function size>
- QUALITY_EXCLUSIONS: <each new exclusion comment with its reason, or none>
- QUALITY_LOOSENED: <key: old -> new, or none>
- LEAN: <the Lean check, comparison tests, tests for unproved conditions; N/A>
- LEAN_CONDITIONS: <each condition with its meaning, and where to read it; N/A>
- REQUIREMENTS: <x of y criteria covered; gaps>
- INTEGRATION: <result>
- DESIGN: <result or N/A>
- BOUNDARY: <result>
- TEST_RULES: <result or N/A>
- EXISTING_BEHAVIOR: <old tests: run, failed, not run and why; kept, or what is gone; who read it>
- OPEN_ENDS: <list or none>
- OWNERSHIP: LOCAL | UPSTREAM <spec> | UNCLEAR
- REMEDIATION: <for NO-GO: what to fix, where; for MANUAL_VERIFY_REQUIRED: what a person has to do or check, step by step>
```

Next: on `GO`, `/sdd:kiro-reflect {feature}`. On `NO-GO`, `/sdd:kiro-impl {feature}`, then validate again.
